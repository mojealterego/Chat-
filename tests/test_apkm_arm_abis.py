import struct
import unittest

from tools.apkm_audit import _parse_elf


class ArmElfAbiTests(unittest.TestCase):
    @staticmethod
    def _elf(elf_class, machine):
        data = bytearray(20)
        data[:4] = b"\x7fELF"
        data[4], data[5] = elf_class, 1
        struct.pack_into("<H", data, 18, machine)
        return bytes(data)

    def test_arm64_elf_header_is_accepted(self):
        parsed = _parse_elf(self._elf(2, 183), "arm64-v8a", "lib/arm64-v8a/example.so")
        self.assertEqual(parsed["elf_class"], 64)
        self.assertEqual(parsed["machine"], 183)

    def test_armv7_elf_header_is_accepted(self):
        parsed = _parse_elf(self._elf(1, 40), "armeabi-v7a", "lib/armeabi-v7a/example.so")
        self.assertEqual(parsed["elf_class"], 32)
        self.assertEqual(parsed["machine"], 40)


if __name__ == "__main__":
    unittest.main()
