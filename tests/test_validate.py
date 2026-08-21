from pathlib import Path
import re
import shutil
import tempfile
import unittest

from scripts.validate import (
    FORBIDDEN_SKILL_PATTERNS,
    validate_feature_template,
    validate_skill,
)


ROOT = Path(__file__).resolve().parents[1]
TEMPLATE_ROOT = ROOT / "assets" / "feature"

EXPECTED_FEATURE_ARTIFACTS = (
    "spec.md",
    "plan.md",
    "tests.md",
    "tasks.md",
    "evidence.md",
    "progress.md",
    "decisions.md",
    "reviews/spec-product.md",
    "reviews/spec-engineering-risk.md",
    "reviews/docs-traceability.md",
    "reviews/docs-engineering-risk.md",
    "reviews/post-conformance.md",
    "reviews/post-quality-risk.md",
    "reviews/approvals.md",
)


class ValidateSkillTests(unittest.TestCase):
    def test_default_feature_template_separates_reviewable_artifacts(self) -> None:
        missing = [
            relative
            for relative in EXPECTED_FEATURE_ARTIFACTS
            if not (TEMPLATE_ROOT / relative).is_file()
        ]

        self.assertEqual([], missing)

    def test_each_review_template_uses_the_gate_output_contract(self) -> None:
        required_fields = (
            "Verdict:",
            "Evidence:",
            "Checklist:",
            "Blocking findings:",
            "Open questions:",
        )

        for relative in EXPECTED_FEATURE_ARTIFACTS:
            if not relative.startswith("reviews/") or relative == "reviews/approvals.md":
                continue
            text = (TEMPLATE_ROOT / relative).read_text(encoding="utf-8")
            with self.subTest(path=relative):
                for field in required_fields:
                    self.assertIn(field, text)

    def test_default_feature_template_satisfies_revision_and_approval_contract(self) -> None:
        self.assertEqual([], validate_feature_template(TEMPLATE_ROOT))

    def test_execution_results_and_progress_are_separate_from_approved_design(self) -> None:
        tests_text = (TEMPLATE_ROOT / "tests.md").read_text(encoding="utf-8")
        tasks_text = (TEMPLATE_ROOT / "tasks.md").read_text(encoding="utf-8")
        evidence = (TEMPLATE_ROOT / "evidence.md").read_text(encoding="utf-8")
        progress = (TEMPLATE_ROOT / "progress.md").read_text(encoding="utf-8")

        self.assertNotIn("| Status | Evidence |", tests_text)
        self.assertNotIn("- [ ]", tasks_text)
        self.assertIn("| Status | Evidence |", evidence)
        self.assertIn("| Task ID | Status |", progress)

    def test_test_design_allows_domain_status_but_rejects_execution_status(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            copied = Path(directory) / "feature"
            shutil.copytree(TEMPLATE_ROOT, copied)
            tests_path = copied / "tests.md"
            original = tests_path.read_text(encoding="utf-8")

            tests_path.write_text(
                original
                + "\n- Expected HTTP status code: 404\n"
                + "\n### HTTP Status Expectations\n",
                encoding="utf-8",
            )
            self.assertFalse(
                any("mutable execution status" in error for error in validate_feature_template(copied))
            )

            for forbidden in (
                "Execution status: pass",
                "- Status: pass",
                "* Execution status: blocked",
                "### **Status**: not-run",
                "### Execution Status",
                "## **Status**",
                "| AC-1 | Status | Evidence |",
            ):
                with self.subTest(forbidden=forbidden):
                    tests_path.write_text(original + f"\n{forbidden}\n", encoding="utf-8")
                    self.assertTrue(
                        any(
                            "mutable execution status" in error
                            for error in validate_feature_template(copied)
                        )
                    )

    def test_approvals_record_each_core_artifact_without_self_reference(self) -> None:
        approvals = (TEMPLATE_ROOT / "reviews" / "approvals.md").read_text(
            encoding="utf-8"
        )

        for artifact in ("spec.md", "plan.md", "tests.md", "tasks.md"):
            with self.subTest(path=artifact):
                self.assertIn(f"| `{artifact}` |", approvals)

        for relative in ("spec.md", "plan.md", "tests.md", "tasks.md"):
            text = (TEMPLATE_ROOT / relative).read_text(encoding="utf-8")
            with self.subTest(path=relative):
                self.assertNotIn("Approved revision", text)

        self.assertIn("append-only approval event log", approvals)
        self.assertIn("latest event", approvals)

    def test_slash_command_guard_distinguishes_commands_from_markdown_paths(self) -> None:
        pattern = FORBIDDEN_SKILL_PATTERNS["project-only slash command"]

        self.assertIsNotNone(re.search(pattern, "Run /plan before implementation."))
        self.assertIsNotNone(re.search(pattern, "Run `/tasks` next."))
        self.assertIsNone(re.search(pattern, "Read assets/feature/plan.md."))

    def test_behavioral_scenarios_record_baseline_and_application_results(self) -> None:
        scenarios = (ROOT / "tests" / "scenarios.md").read_text(encoding="utf-8")
        expected_results = {
            "Baseline without split-artifact guidance": "EXPECTED-FAIL",
            "Split-artifact guidance": "PASS",
            "Execution-state separation": "PASS",
            "Legacy combined-record migration": "PASS",
        }

        self.assertNotIn("Pending", scenarios)
        for heading, result in expected_results.items():
            with self.subTest(heading=heading):
                start = scenarios.index(f"## {heading}")
                next_heading = scenarios.find("\n## ", start + 4)
                section = scenarios[start : next_heading if next_heading >= 0 else None]
                for field in (
                    "Run ID:",
                    "Run at:",
                    "Runner:",
                    "Skill revision:",
                    "Criterion:",
                    "Prompt:",
                    "Raw output excerpt:",
                    "Evaluation:",
                ):
                    self.assertIn(field, section)
                self.assertIn(f"Result: {result}", section)
                self.assertRegex(
                    section,
                    r"Run at: `\d{4}-\d{2}-\d{2}T[^`]+/\d{4}-\d{2}-\d{2}T[^`]+`",
                )

    def test_template_validator_rejects_missing_exact_revision_field(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            copied = Path(directory) / "feature"
            shutil.copytree(TEMPLATE_ROOT, copied)
            review = copied / "reviews" / "docs-traceability.md"
            text = review.read_text(encoding="utf-8")
            review.write_text(
                text.replace("plan.md SHA-256:", "plan.md revision:"),
                encoding="utf-8",
            )

            errors = validate_feature_template(copied)

        self.assertTrue(any("plan.md SHA-256" in error for error in errors))

    def test_invalid_fixture_reports_actionable_contract_failures(self) -> None:
        errors = validate_skill(ROOT / "tests" / "fixtures" / "invalid-skill")

        self.assertGreaterEqual(len(errors), 5)
        self.assertTrue(any("name" in error for error in errors))
        self.assertTrue(any("Gate Output Contract" in error for error in errors))
        self.assertTrue(any("workflow stage" in error for error in errors))

    def test_repository_root_is_a_valid_skill(self) -> None:
        self.assertEqual([], validate_skill(ROOT))


if __name__ == "__main__":
    unittest.main()
