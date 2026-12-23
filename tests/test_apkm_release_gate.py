import unittest

from tools.apkm_release_gate import release_exit_code


class ReleaseExitCodeTests(unittest.TestCase):
    def report(self, *, files_error=0, files_warn=0, group_levels=(), status=None):
        file_pass = 4 - files_error - files_warn
        if status is None:
            status = "INCOMPLETE" if "ERROR" in group_levels else (
                "REVIEW" if files_warn or "WARN" in group_levels else "PASS"
            )
        return {
            "summary": {
                "file_count": 4,
                "files_pass": file_pass,
                "files_warn": files_warn,
                "files_error": files_error,
                "batch_status": status,
            },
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

    def test_unknown_or_missing_schema_fails_closed(self):
        self.assertEqual(release_exit_code({}), 2)
        self.assertEqual(release_exit_code({"summary": {}, "group_findings": []}), 2)
        self.assertEqual(release_exit_code(None), 2)

    def test_inconsistent_counts_fail_closed(self):
        report = self.report()
        report["summary"]["files_pass"] = 2
        self.assertEqual(release_exit_code(report), 2)

    def test_negative_or_boolean_counts_fail_closed(self):
        report = self.report()
        report["summary"]["files_warn"] = -1
        self.assertEqual(release_exit_code(report), 2)
        report = self.report()
        report["summary"]["files_pass"] = True
        self.assertEqual(release_exit_code(report), 2)

    def test_unknown_status_or_invalid_findings_fail_closed(self):
        report = self.report(status="UNKNOWN")
        self.assertEqual(release_exit_code(report), 2)
        report = self.report()
        report["group_findings"] = "not-a-list"
        self.assertEqual(release_exit_code(report), 2)
        report = self.report()
        report["group_findings"] = [{"level": "MAYBE"}]
        self.assertEqual(release_exit_code(report), 2)


if __name__ == "__main__":
    unittest.main()
