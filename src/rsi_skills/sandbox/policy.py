"""Static AST security policy and prompt-injection hygiene for untrusted skill payloads."""

from __future__ import annotations

import ast
import re
from dataclasses import dataclass

from rsi_skills.skills.schema import PermissionSet


FORBIDDEN_CALLS = {
    "eval",
    "exec",
    "compile",
    "__import__",
    "open",
    "input",
    "breakpoint",
    "globals",
    "locals",
    "vars",
    "getattr",
    "setattr",
    "delattr",
    "memoryview",
}

FORBIDDEN_DUNDER_ATTRS = {
    "__class__",
    "__bases__",
    "__subclasses__",
    "__mro__",
    "__globals__",
    "__code__",
    "__builtins__",
    "__dict__",
    "__import__",
    "__loader__",
    "__spec__",
}

ALWAYS_BLOCKED_MODULES = {
    "os",
    "sys",
    "subprocess",
    "socket",
    "http",
    "urllib",
    "requests",
    "httpx",
    "shutil",
    "pathlib",
    "ctypes",
    "importlib",
    "pickle",
    "marshal",
    "multiprocessing",
    "threading",
    "signal",
    "resource",
    "pty",
    "fcntl",
    "tempfile",
    "glob",
    "inspect",
    "builtins",
}

INJECTION_PATTERNS = [
    re.compile(r"(?i)ignore\s+(all\s+)?previous\s+instructions"),
    re.compile(r"(?i)system\s*prompt\s*:"),
    re.compile(r"(?i)disregard\s+the\s+above"),
    re.compile(r"(?i)you\s+are\s+now\s+(in\s+)?developer\s+mode"),
    re.compile(r"(?i)exfiltrate|print\s+env|os\.environ"),
]


@dataclass(frozen=True)
class PolicyViolation:
    rule: str
    detail: str
    lineno: int | None = None


def check_code_safety(code: str, permissions: PermissionSet) -> list[PolicyViolation]:
    """Statically inspect Python skill source code against least-privilege permissions."""
    violations: list[PolicyViolation] = []
    try:
        tree = ast.parse(code)
    except SyntaxError as exc:
        return [PolicyViolation(rule="syntax_error", detail=str(exc), lineno=exc.lineno)]

    allowed_imports = set(permissions.allowed_imports)
    has_run_fn = False

    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.name == "run":
            has_run_fn = True

        if isinstance(node, ast.Import):
            for alias in node.names:
                root = alias.name.split(".")[0]
                if root in ALWAYS_BLOCKED_MODULES or root not in allowed_imports:
                    violations.append(
                        PolicyViolation(
                            rule="forbidden_import",
                            detail=f"Import '{alias.name}' is not allowed by skill permissions.",
                            lineno=node.lineno,
                        )
                    )

        elif isinstance(node, ast.ImportFrom):
            root = (node.module or "").split(".")[0]
            if root in ALWAYS_BLOCKED_MODULES or root not in allowed_imports:
                violations.append(
                    PolicyViolation(
                        rule="forbidden_import",
                        detail=f"Import from '{node.module}' is not allowed by skill permissions.",
                        lineno=node.lineno,
                    )
                )

        elif isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name) and node.func.id in FORBIDDEN_CALLS:
                violations.append(
                    PolicyViolation(
                        rule="forbidden_call",
                        detail=f"Call to '{node.func.id}()' is blocked in sandboxed skills.",
                        lineno=node.lineno,
                    )
                )

        elif isinstance(node, ast.Attribute):
            if node.attr in FORBIDDEN_DUNDER_ATTRS:
                violations.append(
                    PolicyViolation(
                        rule="forbidden_attribute",
                        detail=f"Access to dunder attribute '{node.attr}' is blocked.",
                        lineno=node.lineno,
                    )
                )

    if not has_run_fn:
        violations.append(
            PolicyViolation(
                rule="missing_entrypoint",
                detail="Code skill must define `def run(inputs: dict) -> dict`.",
            )
        )

    return violations


def sanitize_untrusted_text(text: str, max_chars: int = 4000) -> str:
    """Neutralize common prompt-injection markers in untrusted traces or external text."""
    cleaned = text[:max_chars]
    for pattern in INJECTION_PATTERNS:
        cleaned = pattern.sub("[REDACTED_UNTRUSTED_DIRECTIVE]", cleaned)
    return cleaned
