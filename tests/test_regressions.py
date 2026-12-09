#!/usr/bin/env python3
"""Regression tests for the external-audit fixes (rounds 2, 4, and 5).

Run with: python3 -m unittest discover -s tests -v
Standard library only, with one exception: tests that assert how the
validator types YAML scalars (e.g. an unquoted number) require PyYAML
and are skipped when it is not installed. The no-PyYAML fallback parser
has its own dedicated tests (TestValidateSkillsFallbackParser).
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

    @unittest.skipIf(validate_skills.yaml is None, "requires PyYAML")
    def test_name_number_reports_single_root_error(self):
        # Only PyYAML types the unquoted scalar 123 as an int; the
        # stdlib fallback parser reads it as the string "123", so this
        # assertion cannot hold without PyYAML.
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


class TestValidateSkillsCompatibilityKey(unittest.TestCase):
    def test_compatibility_key_is_accepted(self):
        # Round-4 minor: `compatibility` is an official optional field in
        # the Agent Skills spec but was missing from the allowlist, so any
        # skill using it was rejected with "unknown frontmatter key".
        with tempfile.TemporaryDirectory() as tmp:
            skill_dir = write_skill(
                Path(tmp),
                "test-skill",
                f"name: test-skill\ndescription: {VALID_DESC}\n"
                "license: Commercial (see LICENSE)\n"
                "compatibility: Requires Python 3.11+ and network access",
            )
            errors = validate_skills.validate_skill_dir(skill_dir)
        self.assertEqual(errors, [])

    def test_compatibility_at_max_length_is_accepted(self):
        # Round-5 minor: the Agent Skills spec caps `compatibility` at
        # 500 chars; exactly 500 must still pass.
        with tempfile.TemporaryDirectory() as tmp:
            skill_dir = write_skill(
                Path(tmp),
                "test-skill",
                f"name: test-skill\ndescription: {VALID_DESC}\n"
                "license: Commercial (see LICENSE)\n"
                f"compatibility: {'x' * 500}",
            )
            errors = validate_skills.validate_skill_dir(skill_dir)
        self.assertEqual(errors, [])

    def test_compatibility_null_is_rejected(self):
        # A null value parses to None under both PyYAML and the fallback
        # parser, so this runs in every environment.
        with tempfile.TemporaryDirectory() as tmp:
            skill_dir = write_skill(
                Path(tmp),
                "test-skill",
                f"name: test-skill\ndescription: {VALID_DESC}\n"
                "license: Commercial (see LICENSE)\n"
                "compatibility: null",
            )
            errors = validate_skills.validate_skill_dir(skill_dir)
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("'compatibility' must be a string", errors[0])

    def test_compatibility_over_max_length_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            skill_dir = write_skill(
                Path(tmp),
                "test-skill",
                f"name: test-skill\ndescription: {VALID_DESC}\n"
                "license: Commercial (see LICENSE)\n"
                f"compatibility: {'x' * 501}",
            )
            errors = validate_skills.validate_skill_dir(skill_dir)
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("'compatibility' exceeds 500 chars", errors[0])

    @unittest.skipIf(validate_skills.yaml is None, "requires PyYAML")
    def test_compatibility_number_is_rejected(self):
        # Only PyYAML types the unquoted scalar 123 as an int; the
        # fallback parser reads it as a string.
        with tempfile.TemporaryDirectory() as tmp:
            skill_dir = write_skill(
                Path(tmp),
                "test-skill",
                f"name: test-skill\ndescription: {VALID_DESC}\n"
                "license: Commercial (see LICENSE)\n"
                "compatibility: 123",
            )
            errors = validate_skills.validate_skill_dir(skill_dir)
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("'compatibility' must be a string", errors[0])


def run_script(script: Path, *argv: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(script), *argv],
        capture_output=True,
        text=True,
        timeout=30,
    )


VRAM_SCRIPT = ROOT / "skills" / "local-llm-deployment" / "scripts" / "estimate_vram.py"
COST_SCRIPT = (
    ROOT / "skills" / "llm-cost-latency-optimizer" / "scripts" / "estimate_llm_cost.py"
)
JSONL_SCRIPT = (
    ROOT
    / "skills"
    / "fine-tuning-dataset-curator"
    / "scripts"
    / "validate_jsonl_dataset.py"
)


class TestEstimatorFiniteInputs(unittest.TestCase):
    def test_vram_nan_params_rejected(self):
        # Round-4 minor: NaN passed every range check (comparisons are
        # False) and printed "nan GB" totals with exit 0.
        proc = run_script(VRAM_SCRIPT, "--params-b", "nan")
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("finite", proc.stderr)

    def test_vram_infinite_context_rejected(self):
        proc = run_script(VRAM_SCRIPT, "--params-b", "8", "--context-k", "inf")
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("finite", proc.stderr)

    def test_vram_valid_input_still_works(self):
        proc = run_script(VRAM_SCRIPT, "--params-b", "8")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Estimated total VRAM", proc.stdout)

    def test_cost_infinite_requests_rejected(self):
        proc = run_script(
            COST_SCRIPT,
            "--requests-per-day", "inf",
            "--avg-input-tokens", "100",
            "--avg-output-tokens", "50",
            "--input-price-per-1m", "1",
            "--output-price-per-1m", "2",
        )
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("finite", proc.stderr)

    def test_cost_nan_tokens_rejected(self):
        proc = run_script(
            COST_SCRIPT,
            "--requests-per-day", "100",
            "--avg-input-tokens", "nan",
            "--avg-output-tokens", "50",
            "--input-price-per-1m", "1",
            "--output-price-per-1m", "2",
        )
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("finite", proc.stderr)

    def test_cost_valid_input_still_works(self):
        proc = run_script(
            COST_SCRIPT,
            "--requests-per-day", "100",
            "--avg-input-tokens", "100",
            "--avg-output-tokens", "50",
            "--input-price-per-1m", "1",
            "--output-price-per-1m", "2",
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Total monthly cost", proc.stdout)


class TestValidateJsonlDatasetHardening(unittest.TestCase):
    def test_empty_file_is_an_error(self):
        # Round-4 minor: a 0-byte dataset scanned as 0 rows and exited 0
        # with "Dataset schema check passed."
        with tempfile.TemporaryDirectory() as tmp:
            empty = Path(tmp) / "empty.jsonl"
            empty.write_bytes(b"")
            proc = run_script(JSONL_SCRIPT, str(empty))
        self.assertEqual(proc.returncode, 1)
        self.assertIn("empty", proc.stderr.lower())

    def test_non_utf8_file_is_a_clean_error(self):
        # Round-4 minor: only OSError was caught, so a non-UTF-8 file
        # crashed with an uncaught UnicodeDecodeError traceback.
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad.jsonl"
            bad.write_bytes(b"\xff\xfe not utf-8\n")
            proc = run_script(JSONL_SCRIPT, str(bad))
        self.assertEqual(proc.returncode, 1)
        self.assertIn("could not read", proc.stderr.lower())
        self.assertNotIn("Traceback", proc.stderr)

    def test_valid_file_still_passes(self):
        row = (
            '{"messages": [{"role": "user", "content": "Hi"}, '
            '{"role": "assistant", "content": "Hello"}]}'
        )
        with tempfile.TemporaryDirectory() as tmp:
            good = Path(tmp) / "good.jsonl"
            good.write_text(row + "\n", encoding="utf-8")
            proc = run_script(JSONL_SCRIPT, str(good))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("passed", proc.stdout)


if __name__ == "__main__":
    unittest.main()
