"""Subprocess-isolated Python execution sandbox with cross-platform resource limits."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from rsi_skills.config import SandboxConfig
from rsi_skills.sandbox.policy import PolicyViolation, check_code_safety
from rsi_skills.skills.schema import PermissionSet, ResourceLimits


_HARNESS_CODE = r'''
import json
import sys

try:
    import resource as _resource
except ImportError:
    _resource = None


def _apply_limits(max_cpu_sec: int, max_memory_mb: int) -> None:
    if _resource is None:
        return
    try:
        _resource.setrlimit(_resource.RLIMIT_CPU, (max_cpu_sec, max_cpu_sec))
    except (ValueError, OSError, AttributeError):
        pass
    try:
        mem_bytes = max_memory_mb * 1024 * 1024
        _resource.setrlimit(_resource.RLIMIT_AS, (mem_bytes, mem_bytes))
    except (ValueError, OSError, AttributeError):
        pass
    try:
        _resource.setrlimit(_resource.RLIMIT_FSIZE, (0, 0))
    except (ValueError, OSError, AttributeError):
        pass


def main() -> None:
    payload = json.loads(sys.stdin.read())
    _apply_limits(int(payload["max_cpu_sec"]), int(payload["max_memory_mb"]))
    code = payload["code"]
    inputs = payload["inputs"]
    allowed_imports = set(payload["allowed_imports"])

    real_import = __import__

    def guarded_import(name, globals=None, locals=None, fromlist=(), level=0):
        root = name.split(".")[0]
        if root not in allowed_imports:
            raise ImportError(f"Blocked import in sandbox: {name}")
        return real_import(name, globals, locals, fromlist, level)

    safe_builtins = {
        "abs": abs, "all": all, "any": any, "bool": bool, "dict": dict,
        "enumerate": enumerate, "filter": filter, "float": float, "frozenset": frozenset,
        "int": int, "isinstance": isinstance, "iter": iter, "len": len, "next": next, "list": list, "map": map,
        "max": max, "min": min, "pow": pow, "range": range, "reversed": reversed,
        "round": round, "set": set, "slice": slice, "sorted": sorted, "str": str,
        "sum": sum, "tuple": tuple, "zip": zip, "Exception": Exception,
        "ValueError": ValueError, "TypeError": TypeError, "KeyError": KeyError,
        "IndexError": IndexError, "ZeroDivisionError": ZeroDivisionError,
        "__import__": guarded_import,
    }
    ns = {"__builtins__": safe_builtins}
    exec(compile(code, "<skill>", "exec"), ns, ns)
    run_fn = ns.get("run")
    if not callable(run_fn):
        raise RuntimeError("Skill does not define callable run(inputs).")
    if payload.get("batch_mode"):
        import time as _t
        batch_results = []
        for item in inputs:
            t_item = _t.perf_counter()
            try:
                out = run_fn(item)
                if not isinstance(out, dict):
                    raise TypeError(f"Skill run(inputs) must return dict, got {type(out).__name__}")
                batch_results.append({"ok": True, "output": out, "latency_ms": round((_t.perf_counter() - t_item) * 1000.0, 3)})
            except Exception as item_exc:
                batch_results.append({"ok": False, "error": f"{type(item_exc).__name__}: {item_exc}", "latency_ms": round((_t.perf_counter() - t_item) * 1000.0, 3)})
        sys.stdout.write(json.dumps({"ok": True, "batch_results": batch_results}))
        return
    out = run_fn(inputs)
    if not isinstance(out, dict):
        raise TypeError(f"Skill run(inputs) must return dict, got {type(out).__name__}")
    sys.stdout.write(json.dumps({"ok": True, "output": out}))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        sys.stdout.write(json.dumps({"ok": False, "error": f"{type(exc).__name__}: {exc}"}))
        sys.exit(1)
'''


@dataclass
class SandboxResult:
    ok: bool
    output: dict[str, Any] = field(default_factory=dict)
    error: str | None = None
    violations: list[PolicyViolation] = field(default_factory=list)
    latency_ms: float = 0.0
    timed_out: bool = False


def _build_clean_env(tmpdir: str) -> dict[str, str]:
    """Construct a minimal, secret-free environment compatible with POSIX and Windows."""
    if os.name == "nt":
        env = {
            "SYSTEMROOT": os.environ.get("SYSTEMROOT", r"C:\Windows"),
            "COMSPEC": os.environ.get("COMSPEC", r"C:\Windows\System32\cmd.exe"),
            "PATH": os.environ.get("SYSTEMROOT", r"C:\Windows") + r"\System32",
            "TEMP": tmpdir,
            "TMP": tmpdir,
            "USERPROFILE": tmpdir,
            "PYTHONNOUSERSITE": "1",
            "PYTHONDONTWRITEBYTECODE": "1",
        }
        return env
    return {
        "PATH": "/usr/bin:/bin",
        "PYTHONNOUSERSITE": "1",
        "PYTHONDONTWRITEBYTECODE": "1",
        "HOME": tmpdir,
        "TMPDIR": tmpdir,
    }


class SandboxExecutor:
    """Executes code-backed skills in a clean, secret-free, resource-limited subprocess."""

    def __init__(self, config: SandboxConfig | None = None) -> None:
        self.config = config or SandboxConfig()

    def validate_only(self, code: str, permissions: PermissionSet) -> list[PolicyViolation]:
        return check_code_safety(code, permissions)

    def execute_code(
        self,
        code: str,
        inputs: dict[str, Any],
        permissions: PermissionSet | None = None,
        limits: ResourceLimits | None = None,
    ) -> SandboxResult:
        perms = permissions or PermissionSet()
        lim = limits or ResourceLimits()

        violations = check_code_safety(code, perms)
        if violations:
            return SandboxResult(
                ok=False,
                error="; ".join(v.detail for v in violations),
                violations=violations,
            )

        timeout_sec = min(lim.timeout_sec, self.config.timeout_sec)
        max_cpu_sec = min(lim.max_cpu_sec, self.config.max_cpu_sec)
        max_memory_mb = min(lim.max_memory_mb, self.config.max_memory_mb)

        payload = json.dumps(
            {
                "code": code,
                "inputs": inputs,
                "allowed_imports": perms.allowed_imports,
                "max_cpu_sec": max_cpu_sec,
                "max_memory_mb": max_memory_mb,
            }
        )

        t0 = time.perf_counter()
        with tempfile.TemporaryDirectory(prefix="rsi_sandbox_") as tmpdir:
            harness_path = Path(tmpdir) / "harness.py"
            harness_path.write_text(_HARNESS_CODE, encoding="utf-8")
            clean_env = _build_clean_env(tmpdir)

            try:
                proc = subprocess.run(
                    [sys.executable, "-I", str(harness_path)],
                    input=payload,
                    text=True,
                    capture_output=True,
                    cwd=tmpdir,
                    env=clean_env,
                    timeout=timeout_sec,
                    check=False,
                )
            except subprocess.TimeoutExpired:
                elapsed = (time.perf_counter() - t0) * 1000.0
                return SandboxResult(
                    ok=False,
                    error=f"Sandbox timeout exceeded ({timeout_sec:.2f}s).",
                    latency_ms=round(elapsed, 3),
                    timed_out=True,
                )

        elapsed = (time.perf_counter() - t0) * 1000.0
        raw_stdout = proc.stdout[: self.config.max_output_bytes].strip()
        if not raw_stdout:
            err = proc.stderr.strip() or f"Process exited with code {proc.returncode}"
            return SandboxResult(ok=False, error=err, latency_ms=round(elapsed, 3))

        try:
            parsed = json.loads(raw_stdout)
        except json.JSONDecodeError:
            return SandboxResult(
                ok=False,
                error=f"Malformed sandbox output: {raw_stdout[:200]}",
                latency_ms=round(elapsed, 3),
            )

        if parsed.get("ok"):
            return SandboxResult(
                ok=True,
                output=parsed.get("output", {}),
                latency_ms=round(elapsed, 3),
            )
        return SandboxResult(
            ok=False,
            error=str(parsed.get("error", "Unknown sandbox execution error")),
            latency_ms=round(elapsed, 3),
        )


    def execute_code_batch(
        self,
        code: str,
        inputs_list: list[dict[str, Any]],
        permissions: PermissionSet | None = None,
        limits: ResourceLimits | None = None,
    ) -> list[SandboxResult]:
        """Execute a batch of inputs for the same code skill inside one isolated subprocess.

        Preserves identical AST checking, secret-free env, OS resource limits, and per-item
        error isolation while avoiding O(N) Python interpreter spawns during evaluation.
        """
        if not inputs_list:
            return []
        perms = permissions or PermissionSet()
        lim = limits or ResourceLimits()

        violations = check_code_safety(code, perms)
        if violations:
            err = "; ".join(v.detail for v in violations)
            return [SandboxResult(ok=False, error=err, violations=violations) for _ in inputs_list]

        timeout_sec = min(lim.timeout_sec * max(1, len(inputs_list)), self.config.timeout_sec * 2.0)
        max_cpu_sec = min(lim.max_cpu_sec * 2, self.config.max_cpu_sec * 2)
        max_memory_mb = min(lim.max_memory_mb, self.config.max_memory_mb)

        payload = json.dumps(
            {
                "code": code,
                "inputs": inputs_list,
                "batch_mode": True,
                "allowed_imports": perms.allowed_imports,
                "max_cpu_sec": max_cpu_sec,
                "max_memory_mb": max_memory_mb,
            }
        )

        t0 = time.perf_counter()
        with tempfile.TemporaryDirectory(prefix="rsi_sandbox_") as tmpdir:
            harness_path = Path(tmpdir) / "harness.py"
            harness_path.write_text(_HARNESS_CODE, encoding="utf-8")
            clean_env = _build_clean_env(tmpdir)
            try:
                proc = subprocess.run(
                    [sys.executable, "-I", str(harness_path)],
                    input=payload,
                    text=True,
                    capture_output=True,
                    cwd=tmpdir,
                    env=clean_env,
                    timeout=timeout_sec,
                    check=False,
                )
            except subprocess.TimeoutExpired:
                elapsed = (time.perf_counter() - t0) * 1000.0
                return [
                    SandboxResult(
                        ok=False,
                        error=f"Sandbox batch timeout exceeded ({timeout_sec:.2f}s).",
                        latency_ms=round(elapsed, 3),
                        timed_out=True,
                    )
                    for _ in inputs_list
                ]

        elapsed = (time.perf_counter() - t0) * 1000.0
        raw_stdout = proc.stdout[: max(self.config.max_output_bytes * 4, 262144)].strip()
        if not raw_stdout:
            err = proc.stderr.strip() or f"Process exited with code {proc.returncode}"
            return [SandboxResult(ok=False, error=err, latency_ms=round(elapsed, 3)) for _ in inputs_list]

        try:
            parsed = json.loads(raw_stdout)
        except json.JSONDecodeError:
            err = f"Malformed sandbox batch output: {raw_stdout[:200]}"
            return [SandboxResult(ok=False, error=err, latency_ms=round(elapsed, 3)) for _ in inputs_list]

        if not parsed.get("ok") or "batch_results" not in parsed:
            err = str(parsed.get("error", "Unknown sandbox batch error"))
            return [SandboxResult(ok=False, error=err, latency_ms=round(elapsed, 3)) for _ in inputs_list]

        results: list[SandboxResult] = []
        for item in parsed["batch_results"]:
            if item.get("ok"):
                results.append(
                    SandboxResult(
                        ok=True,
                        output=item.get("output", {}),
                        latency_ms=float(item.get("latency_ms", 0.0)),
                    )
                )
            else:
                results.append(
                    SandboxResult(
                        ok=False,
                        error=str(item.get("error", "Unknown error")),
                        latency_ms=float(item.get("latency_ms", 0.0)),
                    )
                )
        return results
