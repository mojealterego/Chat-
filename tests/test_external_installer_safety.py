import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class HardenedExternalInstallerTests(unittest.TestCase):
    def read(self, path):
        return (ROOT / path).read_text(encoding="utf-8")

    def test_nethunter_installer_requires_hash_and_package_identity(self):
        script = self.read("integrations/termux-nethunter/main.sh")
        self.assertIn("sha256sum", script)
        self.assertIn("aapt dump badging", script)
        self.assertIn("apkanalyzer manifest application-id", script)
        self.assertIn("pm install -r", script)
        self.assertNotIn("pm uninstall", script)
        self.assertNotIn("http://", script)
        self.assertNotIn("chmod 777", script)
        self.assertNotIn("rm -rf", script)

    def test_searchsploit_installer_requires_pinned_official_checkout(self):
        script = self.read("integrations/searchsploit/install.sh")
        self.assertIn("offensive-security/exploitdb", script)
        self.assertIn("40-character commit SHA", script)
        self.assertIn("rev-parse HEAD", script)
        self.assertIn(".chatplus-exploitdb-commit", script)
        self.assertNotIn("sudo ", script)
        self.assertNotIn("git clone https://", script)

    def test_searchsploit_remover_is_ownership_scoped(self):
        script = self.read("integrations/searchsploit/delete.sh")
        self.assertIn(".chatplus-exploitdb-commit", script)
        self.assertIn("Refusing to remove unmanaged", script)
        self.assertIn("Refusing unexpected marker", script)

    @unittest.skipUnless(shutil.which("bash"), "Bash is required for syntax validation")
    def test_all_shell_entrypoints_parse(self):
        scripts = (
            "integrations/termux-nethunter/main.sh",
            "integrations/searchsploit/install.sh",
            "integrations/searchsploit/delete.sh",
            "integrations/router-scan/install.sh",
            "integrations/router-scan/delete.sh",
        )
        for relative in scripts:
            with self.subTest(script=relative):
                result = subprocess.run(["bash", "-n", str(ROOT / relative)], capture_output=True, text=True, check=False)
                self.assertEqual(result.returncode, 0, result.stderr)

    def test_proprietary_router_scan_installation_fails_closed(self):
        install = self.read("integrations/router-scan/install.sh")
        remove = self.read("integrations/router-scan/delete.sh")
        for script in (install, remove):
            self.assertIn("exit 78", script)
            self.assertNotIn("chmod 777", script)
            self.assertNotIn("rm -rf", script)
            self.assertNotIn("sudo ", script)


if __name__ == "__main__":
    unittest.main()
