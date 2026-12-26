import unittest

from tools.apkm_release_gate import release_exit_code


class ReleaseExitCodeTests(unittest.TestCase):
    def report(self, *, files_error=0, files_warn=0, group_levels=(), status=None):
        file_pass = 4 - files_error - files_warn
        if status is None:
            status = "INCOMPLETE" if "ERROR" in group_levels else (
                "REVIEW" if files_warn or "WARN" in group_levels else "PASS"
            )
        file_statuses = (
            ["ERROR"] * files_error
            + ["WARN"] * files_warn
            + ["PASS"] * file_pass
        )
        return {
            "schema_version": 1,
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
            "files": [
                {
                    "filename": f"split-{index}.apk",
                    "status": file_status,
                    "findings": (
                        [{"level": file_status, "code": "fixture", "message": "fixture"}]
                        if file_status in {"WARN", "ERROR"} else []
                    ),
                }
                for index, file_status in enumerate(file_statuses)
            ],
        }

    def test_complete_clean_batch_returns_success(self):
        self.assertEqual(release_exit_code(self.report()), 0)

    def test_file_error_has_highest_priority(self):
        self.assertEqual(release_exit_code(
            self.report(files_error=1, group_levels=("ERROR",))
        ), 2)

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

    def test_unhashable_status_or_finding_levels_fail_closed(self):
        report = self.report(status=[])
        self.assertEqual(release_exit_code(report), 2)
        report = self.report()
        report["group_findings"] = [{"level": []}]
        self.assertEqual(release_exit_code(report), 2)



    def test_summary_cannot_claim_pass_when_per_file_records_disagree(self):
        report = self.report()
        report["files"][0]["status"] = "ERROR"
        report["files"][0]["findings"] = [{"level": "ERROR", "code": "bad", "message": "bad"}]
        self.assertEqual(release_exit_code(report), 2)

    def test_file_record_count_must_match_summary(self):
        report = self.report()
        report["files"].pop()
        self.assertEqual(release_exit_code(report), 2)

    def test_file_findings_must_match_each_file_status(self):
        report = self.report()
        report["files"][0]["findings"] = [{"level": "ERROR", "code": "bad", "message": "bad"}]
        self.assertEqual(release_exit_code(report), 2)

    def test_duplicate_filenames_in_report_are_rejected(self):
        report = self.report()
        report["files"][1]["filename"] = report["files"][0]["filename"].upper()
        self.assertEqual(release_exit_code(report), 2)

if __name__ == "__main__":
    unittest.main()
