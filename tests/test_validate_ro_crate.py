from __future__ import annotations

import unittest

from tools import validate_ro_crate


class RoCrateValidationPlanTests(unittest.TestCase):
    def test_candidate_skips_only_unreleased_distributions_and_unavailable_identifiers(self) -> None:
        plan = validate_ro_crate.validation_plan("candidate")
        self.assertIn("ro-crate-1.3_75.1", plan["explicit_skips"])
        self.assertIn("ro-crate-1.3_89.0", plan["explicit_skips"])
        self.assertIn("ro-crate-1.3_91.0", plan["explicit_skips"])
        self.assertEqual(len(plan["explicit_skips"]), 3)
        self.assertNotIn("--skip-availability-check", plan["command"])

    def test_candidate_reason_names_the_actual_release_tag(self) -> None:
        plan = validate_ro_crate.validation_plan("candidate", "v9.9.9")
        reason = plan["reasons"]["ro-crate-1.3_75.1"]
        self.assertIn("v9.9.9", reason)
        self.assertNotIn("v1.2.0", reason)

    def test_released_state_checks_distribution_availability(self) -> None:
        for state in ("released_observed", "released_evidence"):
            plan = validate_ro_crate.validation_plan(state)
            self.assertNotIn("ro-crate-1.3_75.1", plan["explicit_skips"])
            self.assertEqual(set(plan["explicit_skips"]), {"ro-crate-1.3_89.0", "ro-crate-1.3_91.0"})

    def test_unknown_state_is_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "unsupported release state"):
            validate_ro_crate.validation_plan("mystery")


if __name__ == "__main__":
    unittest.main()
