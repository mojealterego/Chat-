import os
import tempfile
import unittest
import zipfile
from pathlib import Path

from tools.gamedev_skill_pack import SkillPackError, inspect_skill_pack, install_skill_pack


def skill(name):
    return f"---\nname: {name}\ndescription: Test skill for deterministic validation.\n---\n# {name}\n".encode()


class GameDevSkillPackTests(unittest.TestCase):
    def make_pack(self, root, names=None, license_text=b"Apache License\nVersion 2.0\n"):
        path = os.path.join(root, "skills.zip")
        names = names or ["router"] + [f"skill-{i}" for i in range(82)]
        with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
            archive.writestr("LICENSE", license_text)
            for name in names:
                archive.writestr(f"skills/{name}/SKILL.md", skill(name))
        return path

    def test_valid_pack_reports_all_skill_files(self):
        with tempfile.TemporaryDirectory() as root:
            report = inspect_skill_pack(self.make_pack(root))
        self.assertEqual(report["skill_count"], 83)
        self.assertEqual(report["license"], "Apache-2.0")
        self.assertFalse(report["execution_performed"])

    def test_rejects_missing_license(self):
        with tempfile.TemporaryDirectory() as root:
            path = self.make_pack(root, license_text=b"not a license")
            with self.assertRaises(SkillPackError):
                inspect_skill_pack(path)

    def test_rejects_wrong_skill_count(self):
        with tempfile.TemporaryDirectory() as root:
            path = self.make_pack(root, names=["only-one"])
            with self.assertRaises(SkillPackError):
                inspect_skill_pack(path)

    def test_rejects_duplicate_skill_names(self):
        with tempfile.TemporaryDirectory() as root:
            path = os.path.join(root, "duplicate.zip")
            with zipfile.ZipFile(path, "w") as archive:
                archive.writestr("LICENSE", b"Apache License")
                archive.writestr("skills/a/SKILL.md", skill("same"))
                archive.writestr("skills/b/SKILL.md", skill("same"))
                for i in range(81):
                    archive.writestr(f"skills/x{i}/SKILL.md", skill(f"skill-{i}"))
            with self.assertRaises(SkillPackError):
                inspect_skill_pack(path)

    def test_rejects_path_traversal(self):
        with tempfile.TemporaryDirectory() as root:
            path = os.path.join(root, "traversal.zip")
            with zipfile.ZipFile(path, "w") as archive:
                archive.writestr("LICENSE", b"Apache License")
                archive.writestr("../escape", b"no")
            with self.assertRaises(SkillPackError):
                inspect_skill_pack(path)

    def test_install_is_atomic_and_refuses_overwrite(self):
        with tempfile.TemporaryDirectory() as root:
            archive = self.make_pack(root)
            destination = os.path.join(root, "installed")
            report = install_skill_pack(archive, destination)
            self.assertEqual(report["skill_count"], 83)
            self.assertTrue(Path(destination, "LICENSE").is_file())
            with self.assertRaises(SkillPackError):
                install_skill_pack(archive, destination)

    def test_installed_files_are_not_executable(self):
        with tempfile.TemporaryDirectory() as root:
            archive = self.make_pack(root)
            destination = os.path.join(root, "installed")
            install_skill_pack(archive, destination)
            skill_file = Path(destination, "skills", "router", "SKILL.md")
            self.assertEqual(skill_file.stat().st_mode & 0o111, 0)


if __name__ == "__main__":
    unittest.main()
