#!/usr/bin/env python3
"""Regression tests for the round-2 external-audit fixes (M2, M5, M6).

Run with: python3 -m unittest discover -s tests -v
Standard library only.
"""

import importlib.util
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


validate_skills = load_module("validate_skills", ROOT / "scripts" / "validate_skills.py")
score_evals = load_module(
    "score_evals",
    ROOT / "skills" / "llm-eval-benchmark-builder" / "scripts" / "score_evals.py",
)

VALID_DESC = (
    "A sufficiently long description that states what this test skill does "
    "and when an agent should use it in practice."
)
BODY = "\n" + ("Body text for the test skill. " * 10) + "\n"


def write_skill(base: Path, folder: str, frontmatter: str) -> Path:
    skill_dir = base / folder
    skill_dir.mkdir(parents=True)
    (skill_dir / "SKILL.md").write_text(
        f"---\n{frontmatter}\n---\n{BODY}", encoding="utf-8"
    )
    return skill_dir


class TestValidateSkillsNonString(unittest.TestCase):
    def test_name_null_reports_single_root_error(self):
        # M5a (PyYAML path): name: null must not cascade into length,
        # kebab-case, and folder-match errors.
        with tempfile.TemporaryDirectory() as tmp:
            skill_dir = write_skill(
                Path(tmp),
                "test-skill",
                f"name: null\ndescription: {VALID_DESC}\nlicense: Commercial (see LICENSE)",
            )
            errors = validate_skills.validate_skill_dir(skill_dir)
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("'name' must be a string", errors[0])

    def test_name_number_reports_single_root_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            skill_dir = write_skill(
                Path(tmp),
                "test-skill",
                f"name: 123\ndescription: {VALID_DESC}\nlicense: Commercial (see LICENSE)",
            )
            errors = validate_skills.validate_skill_dir(skill_dir)
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("'name' must be a string", errors[0])

    def test_description_null_reports_single_root_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            skill_dir = write_skill(
                Path(tmp),
                "test-skill",
                "name: test-skill\ndescription: null\nlicense: Commercial (see LICENSE)",
            )
            errors = validate_skills.validate_skill_dir(skill_dir)
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("'description' must be a string", errors[0])


class TestValidateSkillsFallbackParser(unittest.TestCase):
    def test_fallback_null_license_is_rejected(self):
        # M5b: without PyYAML, `license: null` was read as the literal
        # string "null" and passed the non-empty check silently.
        original_yaml = validate_skills.yaml
        validate_skills.yaml = None
        try:
            parsed, err = validate_skills.parse_frontmatter(
                "---\nname: test-skill\nlicense: null\n---\nbody"
            )
            self.assertIsNone(err)
            meta, _ = parsed
            self.assertIsNone(meta["license"])

            parsed, err = validate_skills.parse_frontmatter(
                "---\nname: test-skill\nlicense: ~\n---\nbody"
            )
            self.assertIsNone(err)
            meta, _ = parsed
            self.assertIsNone(meta["license"])

            with tempfile.TemporaryDirectory() as tmp:
                skill_dir = write_skill(
                    Path(tmp),
                    "test-skill",
                    f"name: test-skill\ndescription: {VALID_DESC}\nlicense: null",
                )
                errors = validate_skills.validate_skill_dir(skill_dir)
            self.assertTrue(
                any("license" in e for e in errors),
                f"null license must be rejected, got: {errors}",
            )
        finally:
            validate_skills.yaml = original_yaml


class TestScoreEvalsPassed(unittest.TestCase):
    def test_string_false_is_not_a_pass(self):
        # M6: "passed": "false" was truthy and counted as passed.
        with self.assertRaises(ValueError):
            score_evals.summarize([{"passed": "false", "category": "x"}])

    def test_string_zero_is_not_a_pass(self):
        with self.assertRaises(ValueError):
            score_evals.summarize([{"passed": "0", "category": "x"}])

    def test_real_booleans_still_count(self):
        result = score_evals.summarize(
            [
                {"passed": True, "category": "x", "score": 1.0},
                {"passed": False, "category": "x", "score": 0.0},
            ]
        )
        self.assertEqual(result["passed"], 1)
        self.assertEqual(result["pass_rate"], 50.0)


class TestScoreEvalsNumber(unittest.TestCase):
    def test_bool_score_rejected(self):
        with self.assertRaises(ValueError):
            score_evals._number({"score": True}, "score", 1)

    def test_nan_rejected(self):
        with self.assertRaises(ValueError):
            score_evals._number({"score": float("nan")}, "score", 1)

    def test_infinity_rejected(self):
        with self.assertRaises(ValueError):
            score_evals._number({"score": float("inf")}, "score", 1)
        with self.assertRaises(ValueError):
            score_evals.summarize(
                [{"passed": True, "score": float("inf")}]
            )


class TestPublishScriptPrivateOnly(unittest.TestCase):
    def test_public_visibility_is_rejected(self):
        # M2: the backup script must refuse --public before doing any work.
        proc = subprocess.run(
            [
                "bash",
                str(ROOT / "scripts" / "publish_to_github.sh"),
                "someuser",
                "ai-builder-skills",
                "public",
            ],
            capture_output=True,
            text=True,
            timeout=30,
        )
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("public", (proc.stdout + proc.stderr).lower())
        self.assertIn("not allowed", (proc.stdout + proc.stderr).lower())


if __name__ == "__main__":
    unittest.main()
