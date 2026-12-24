import json
import unittest
from tools.security.finding_import import FindingImportError, normalize_finding, parse_openhack_report

VALID = {
    "id": "finding-1", "title": "Missing authorization check", "severity": "high",
    "cwe": "CWE-862", "file": "src/api/users.ts", "line": 10, "endLine": 14,
    "summary": "A route is missing an authorization guard.",
    "evidence": "The handler returns a user record without checking ownership.",
    "dataFlow": "Request parameter reaches the repository query.",
    "impact": "An authenticated user may read another user's record.",
    "remediation": "Enforce ownership in the service layer.",
    "validation": "validated",
    "poc": {"script": "MUST NOT BE IMPORTED"}
}

class OpenHackFindingImportTests(unittest.TestCase):
    def envelope(self, findings=None):
        return json.dumps({"version": 1, "project": "demo", "state": "complete",
                           "findings": [VALID] if findings is None else findings}).encode()

    def test_imports_normalized_finding_and_discards_poc(self):
        result = parse_openhack_report(self.envelope())
        self.assertEqual(result["findings"][0]["cwe"], "CWE-862")
        self.assertFalse(result["findings"][0]["poc_imported"])
        self.assertTrue(result["poc_scripts_discarded"])
        self.assertFalse(result["execution_performed"])
        self.assertNotIn("poc", result["findings"][0])

    def test_rejects_path_traversal(self):
        item = dict(VALID, file="../outside.py")
        with self.assertRaises(FindingImportError): normalize_finding(item)

    def test_rejects_absolute_and_windows_paths(self):
        for path in ("/etc/passwd", r"..\secret.txt", "C:/secret.txt", "src//main.kt"):
            with self.subTest(path=path), self.assertRaises(FindingImportError):
                normalize_finding(dict(VALID, file=path))

    def test_rejects_invalid_severity_and_cwe(self):
        for changes in ({"severity": "urgent"}, {"cwe": "CWE-ABC"}):
            with self.subTest(changes=changes), self.assertRaises(FindingImportError):
                normalize_finding(dict(VALID, **changes))

    def test_rejects_invalid_line_ranges(self):
        for changes in ({"line": 0}, {"line": True}, {"line": 20, "endLine": 10}):
            with self.subTest(changes=changes), self.assertRaises(FindingImportError):
                normalize_finding(dict(VALID, **changes))

    def test_rejects_duplicate_ids(self):
        with self.assertRaises(FindingImportError):
            parse_openhack_report(self.envelope([VALID, VALID]))

    def test_rejects_invalid_envelope_and_oversized_input(self):
        with self.assertRaises(FindingImportError): parse_openhack_report(b'{"version":2,"findings":[]}')
        with self.assertRaises(FindingImportError): parse_openhack_report(b"x" * (20 * 1024 * 1024 + 1))

    def test_rejects_non_string_enums_and_boolean_version(self):
        for changes in ({"severity": []}, {"validation": {}}):
            with self.subTest(changes=changes), self.assertRaises(FindingImportError):
                normalize_finding(dict(VALID, **changes))
        with self.assertRaises(FindingImportError):
            parse_openhack_report(b'{"version":true,"findings":[]}')

    def test_rejects_control_characters(self):
        with self.assertRaises(FindingImportError):
            normalize_finding(dict(VALID, summary="bad\x00value"))

if __name__ == "__main__":
    unittest.main()
