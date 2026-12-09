"""End-to-end verification of all 47 dual-format (SKILL.md + skill.json) skills in skills_library/."""

from __future__ import annotations

import json
import re
import tempfile
import unittest
from pathlib import Path

from click.testing import CliRunner

from rsi_skills._compat import from_dict
from rsi_skills.cli import main as cli_main
from rsi_skills.engine.evaluation import EvaluationEngine
from rsi_skills.engine.execution import ExecutionEngine
from rsi_skills.sandbox.executor import SandboxExecutor
from rsi_skills.skills.library_ops import SkillLibraryManager
from rsi_skills.skills.registry import SkillRegistry
from rsi_skills.skills.schema import SkillKind, SkillLevel, SkillSpec


AGENTSKILLS_NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


class TestBundledSkillsLibrary(unittest.TestCase):
    def test_all_47_skills_valid_safe_and_pass_unit_tests(self) -> None:
        repo_root = Path(__file__).resolve().parent.parent
        lib_dir = repo_root / "skills_library"
        self.assertTrue(lib_dir.exists(), "skills_library/ directory missing")

        skill_folders = sorted(p for p in lib_dir.iterdir() if p.is_dir())
        self.assertEqual(len(skill_folders), 47)

        sandbox = SandboxExecutor()
        specs: list[SkillSpec] = []
        levels_seen: set[SkillLevel] = set()
        kinds_seen: set[SkillKind] = set()

        for folder in skill_folders:
            # 1) Verify agentskills.io SKILL.md format
            md_path = folder / "SKILL.md"
            self.assertTrue(md_path.exists(), f"Missing SKILL.md in {folder.name}")
            md_txt = md_path.read_text(encoding="utf-8")
            self.assertTrue(md_txt.startswith("---\n"), f"Missing YAML frontmatter in {folder.name}/SKILL.md")
            self.assertIn(f"name: {folder.name}\n", md_txt)
            self.assertRegex(folder.name, AGENTSKILLS_NAME_RE)
            self.assertLessEqual(len(folder.name), 64)

            # 2) Verify formal SkillSpec JSON + AST safety
            json_path = folder / "skill.json"
            self.assertTrue(json_path.exists(), f"Missing skill.json in {folder.name}")
            spec = from_dict(SkillSpec, json.loads(json_path.read_text(encoding="utf-8")))
            self.assertEqual(spec.skill_id, folder.name)
            if spec.kind == SkillKind.CODE:
                viols = sandbox.validate_only(spec.code or "", spec.permissions)
                self.assertEqual(viols, [], f"AST violations in {spec.skill_id}: {viols}")
            specs.append(spec)
            levels_seen.add(spec.level)
            kinds_seen.add(spec.kind)

        # Ensure full coverage of all 4 recursive levels (L0-L3) and all 4 skill kinds
        self.assertEqual(levels_seen, {SkillLevel.L0_TASK, SkillLevel.L1_IMPROVEMENT, SkillLevel.L2_META, SkillLevel.L3_RECURSIVE})
        self.assertEqual(kinds_seen, {SkillKind.CODE, SkillKind.DECLARATIVE, SkillKind.MODEL_INVOCATION, SkillKind.COMPOSITE})

        # 3) Load into SkillRegistry, verify zero dependency conflicts, and execute all embedded unit tests
        with tempfile.TemporaryDirectory() as tmp:
            reg = SkillRegistry(Path(tmp))
            for spec in specs:
                reg.register(spec)
            mgr = SkillLibraryManager(reg)
            ee = ExecutionEngine(reg, sandbox)
            ev = EvaluationEngine(ee)

            for spec in specs:
                dep_issues = mgr.check_dependency_conflicts(spec)
                self.assertEqual(dep_issues, [], f"Dependency conflict in {spec.skill_id}: {dep_issues}")
                if spec.test_suite:
                    ok, errs = ev.verify_skill_unit_tests(spec)
                    self.assertTrue(ok, f"Embedded unit tests failed for {spec.skill_id}: {errs}")

    def test_cli_load_library_command(self) -> None:
        repo_root = Path(__file__).resolve().parent.parent
        runner = CliRunner()
        with tempfile.TemporaryDirectory() as tmp:
            res = runner.invoke(
                cli_main,
                ["load-library", "--library-dir", str(repo_root / "skills_library"), "--storage-dir", tmp],
            )
            self.assertEqual(res.exit_code, 0, res.output)
            self.assertIn("Loaded 47 skill(s)", res.output)
            reg = SkillRegistry(Path(tmp))
            self.assertEqual(len(reg.list_skills()), 47)


if __name__ == "__main__":
    unittest.main()
