from pathlib import Path
import unittest

from scripts.validate import validate_skill


ROOT = Path(__file__).resolve().parents[1]


class ValidateSkillTests(unittest.TestCase):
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
