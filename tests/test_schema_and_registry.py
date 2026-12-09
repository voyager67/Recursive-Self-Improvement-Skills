"""Unit tests for formal SkillSpec schema, lifecycle state machine, and SkillRegistry."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from rsi_skills.skills.lifecycle import LifecycleTransitionError, SkillLifecycleManager
from rsi_skills.skills.registry import SkillRegistry
from rsi_skills.skills.schema import (
    CompositeStep,
    PermissionSet,
    SkillKind,
    SkillSpec,
    SkillStatus,
)


class TestSchemaAndRegistry(unittest.TestCase):
    def test_four_skill_kinds_validate(self) -> None:
        code_s = SkillSpec(
            skill_id="s_code",
            name="Code Skill",
            kind=SkillKind.CODE,
            domain="test",
            purpose="Test code",
            description="desc",
            code="def run(inputs):\n    return {'ok': True}\n",
        )
        decl_s = SkillSpec(
            skill_id="s_decl",
            name="Decl Skill",
            kind=SkillKind.DECLARATIVE,
            domain="test",
            purpose="Test decl",
            description="desc",
            declarative_rules={"field_transforms": {"x": {"ops": ["lower"]}}},
        )
        model_s = SkillSpec(
            skill_id="s_model",
            name="Model Skill",
            kind=SkillKind.MODEL_INVOCATION,
            domain="test",
            purpose="Test model",
            description="desc",
            prompt_template="Summarize {text}",
        )
        comp_s = SkillSpec(
            skill_id="s_comp",
            name="Composite Skill",
            kind=SkillKind.COMPOSITE,
            domain="test",
            purpose="Test composite",
            description="desc",
            composite_steps=[
                CompositeStep(step_id="a", skill_id="s_code", input_mapping={}),
                CompositeStep(step_id="b", skill_id="s_decl", input_mapping={}),
            ],
        )
        self.assertEqual(code_s.kind, SkillKind.CODE)
        self.assertEqual(decl_s.kind, SkillKind.DECLARATIVE)
        self.assertEqual(model_s.kind, SkillKind.MODEL_INVOCATION)
        self.assertEqual(comp_s.kind, SkillKind.COMPOSITE)
        self.assertIn("properties", SkillSpec.export_json_schema())

    def test_invalid_semver_and_missing_payload_rejected(self) -> None:
        with self.assertRaises(ValueError):
            SkillSpec(
                skill_id="bad_ver",
                name="Bad",
                version="v1",
                kind=SkillKind.CODE,
                domain="test",
                purpose="p",
                description="d",
                code="def run(inputs): return {}",
            )
        with self.assertRaises(ValueError):
            SkillSpec(
                skill_id="no_code",
                name="No Code",
                kind=SkillKind.CODE,
                domain="test",
                purpose="p",
                description="d",
            )

    def test_lifecycle_guards_and_human_approval(self) -> None:
        s = SkillSpec(
            skill_id="s_guard",
            name="Guarded",
            kind=SkillKind.CODE,
            status=SkillStatus.CANDIDATE,
            domain="test",
            purpose="p",
            description="d",
            code="def run(inputs): return {}",
        )
        with self.assertRaises(LifecycleTransitionError):
            SkillLifecycleManager.transition(s, SkillStatus.ACTIVE, verified_sandbox=False, verified_regression=True)

        s_approval = SkillSpec(
            skill_id="s_hr",
            name="High Risk",
            kind=SkillKind.CODE,
            status=SkillStatus.CANDIDATE,
            domain="test",
            purpose="p",
            description="d",
            code="def run(inputs): return {}",
            permissions=PermissionSet(requires_human_approval=True),
        )
        with self.assertRaises(LifecycleTransitionError):
            SkillLifecycleManager.transition(s_approval, SkillStatus.ACTIVE, verified_sandbox=True, verified_regression=True)

    def test_registry_versioning_activation_rollback_retire_and_dedup(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            reg = SkillRegistry(Path(tmp))
            v1 = SkillSpec(
                skill_id="s_reg",
                name="Parser",
                version="0.1.0",
                kind=SkillKind.CODE,
                status=SkillStatus.ACTIVE,
                domain="parsing",
                purpose="Parse key value text",
                description="v1",
                tags=["parse", "kv"],
                code="def run(inputs): return {'v': 1}",
            )
            reg.register(v1)
            # Duplicate detection
            dup = SkillSpec(
                skill_id="s_reg_clone",
                name="Parser Clone",
                version="0.1.0",
                kind=SkillKind.CODE,
                status=SkillStatus.DRAFT,
                domain="parsing",
                purpose="Parse key value text",
                description="clone",
                tags=["parse", "kv"],
                code="def run(inputs): return {'v': 1}",
            )
            found_dup = reg.find_duplicate(dup)
            self.assertIsNotNone(found_dup)
            self.assertEqual(found_dup.skill_id, "s_reg")

            # Register v2 candidate, activate, verify v1 deprecated, then rollback
            v2 = SkillSpec(
                skill_id="s_reg",
                name="Parser",
                version="0.1.1",
                kind=SkillKind.CODE,
                status=SkillStatus.CANDIDATE,
                domain="parsing",
                purpose="Parse key value text",
                description="v2",
                code="def run(inputs): return {'v': 2}",
            )
            reg.register(v2)
            active_v2 = reg.activate("s_reg", "0.1.1", verified_sandbox=True, verified_regression=True)
            self.assertEqual(active_v2.status, SkillStatus.ACTIVE)
            self.assertEqual(active_v2.rollback_version, "0.1.0")
            self.assertEqual(reg.get("s_reg", "0.1.0").status, SkillStatus.DEPRECATED)

            restored = reg.rollback("s_reg", reason="test rollback")
            self.assertEqual(restored.version, "0.1.0")
            self.assertEqual(restored.status, SkillStatus.ACTIVE)
            self.assertEqual(reg.get("s_reg", "0.1.1").status, SkillStatus.ROLLED_BACK)

            retired = reg.retire("s_reg", "0.1.0")
            self.assertEqual(retired.status, SkillStatus.RETIRED)

            # Persistence reload check
            reg2 = SkillRegistry(Path(tmp))
            self.assertEqual(len(reg2.list_versions("s_reg")), 2)


    def test_path_traversal_skill_id_rejected(self) -> None:
        for bad_id in ["../evil", "a/b", "a\\b", "..hidden"]:
            with self.assertRaises(ValueError):
                SkillSpec(
                    skill_id=bad_id,
                    name="Bad ID",
                    kind=SkillKind.CODE,
                    domain="test",
                    purpose="p",
                    description="d",
                    code="def run(inputs): return {}",
                )


if __name__ == "__main__":
    unittest.main()
