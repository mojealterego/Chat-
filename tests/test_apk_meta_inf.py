import base64
import tempfile
import unittest
from pathlib import Path
from tools.audit_apk_meta_inf import MetaInfAuditError, _headers, _sections, _sha1_b64, audit

class MetaInfParserTests(unittest.TestCase):
    def test_sections_preserve_signed_crlf_framing(self):
        sections=_sections(b"Manifest-Version: 1.0\r\n\r\nName: base.apk\r\nSHA1-Digest: abc=\r\n\r\n")
        self.assertEqual(len(sections),2)
        self.assertEqual(sections[0],b"Manifest-Version: 1.0\r\n\r\n")
        self.assertEqual(_headers(sections[1])["Name"],"base.apk")
    def test_continuation_lines_are_unfolded(self):
        section=b"Name: a-very-long-\r\n name.apk\r\nSHA1-Digest: abc=\r\n\r\n"
        self.assertEqual(_headers(section)["Name"],"a-very-long-name.apk")
    def test_sha1_base64_uses_exact_bytes(self):
        self.assertEqual(_sha1_b64(b"abc"),"qZk+NkcGgWq6PiVxeFDCbJzQ2J0=")
    def test_lf_only_is_rejected(self):
        with self.assertRaises(MetaInfAuditError): _sections(b"Manifest-Version: 1.0\n\n")
    def test_uploaded_meta_inf_signature_and_digests(self):
        fixture=Path("apkm/meta-inf")
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            for name in ("MANIFEST.MF","APKMIRRO.SF","APKMIRRO.RSA"):
                encoded=(fixture/(name+".base64")).read_text().strip()
                (root/name).write_bytes(base64.b64decode(encoded,validate=True))
            result=audit(root/"MANIFEST.MF",root/"APKMIRRO.SF",root/"APKMIRRO.RSA")
        self.assertEqual(result["status"],"PASS_METADATA_ONLY")
        self.assertEqual(result["manifest_entries"],40)
        self.assertEqual(result["section_digests_pass"],40)
        self.assertTrue(result["cms_signature_valid"])
        self.assertEqual(len(result["payload_files_unchecked"]),40)

if __name__=="__main__": unittest.main()
