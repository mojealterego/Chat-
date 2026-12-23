import unittest

from tools.apkm_release_gate import release_exit_code


class ReleaseExitCodeTests(unittest.TestCase):
    def report(self, *, files_error=0, files_warn=0, group_levels=()):
        return {
            "summary": {"files_error": files_error, "files_warn": files_warn},
            "group_findings": [
                {"level": level, "code": "fixture", "message": "fixture"}
                for level in group_levels
            ],
        }

    def test_complete_clean_batch_returns_success(self):
        self.assertEqual(release_exit_code(self.report()), 0)

    def test_file_error_has_highest_priority(self):
        self.assertEqual(
            release_exit_code(self.report(files_error=1, group_levels=("ERROR",))), 2
        )

    def test_missing_base_or_mixed_batch_fails_release_gate(self):
        self.assertEqual(release_exit_code(self.report(group_levels=("ERROR",))), 3)

    def test_warning_requires_review_but_is_not_hard_failure(self):
        self.assertEqual(release_exit_code(self.report(files_warn=1)), 1)
        self.assertEqual(release_exit_code(self.report(group_levels=("WARN",))), 1)

    def test_unknown_optional_fields_default_safely(self):
        self.assertEqual(release_exit_code({}), 0)


if __name__ == "__main__":
    unittest.main()
