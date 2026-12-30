import struct
import unittest

from tools.apkm_audit import AuditError, _parse_elf


def make_shared_elf(elf_class: int, machine: int) -> bytes:
    is_64 = elf_class == 2
    header_size = 64 if is_64 else 52
    phentsize = 56 if is_64 else 32
    phoff = header_size
    data = bytearray(0x400 if is_64 else 0x300)
    data[:7] = b"\x7fELF" + bytes([elf_class, 1, 1])

    strtab = b"\x00libc.so\x00libexample.so\x00"
    dynamic_values = [
        (5, 0x240 if is_64 else 0x200),
        (10, len(strtab)),
        (1, 1),
        (14, 9),
        (24, 0),
        (0, 0),
    ]
    dynamic_entry_format = "<qQ" if is_64 else "<iI"
    dynamic = b"".join(struct.pack(dynamic_entry_format, tag, value) for tag, value in dynamic_values)
    dynamic_offset = 0x160  # Beyond the full ELF64 program-header table (0x120).
    strtab_offset = 0x240 if is_64 else 0x200
    data[dynamic_offset:dynamic_offset + len(dynamic)] = dynamic
    data[strtab_offset:strtab_offset + len(strtab)] = strtab

    program_headers = [
        (1, 0, 0, len(data), len(data), 5, 0x1000),
        (2, dynamic_offset, dynamic_offset, len(dynamic), len(dynamic), 6, 8 if is_64 else 4),
        (0x6474E551, 0, 0, 0, 0, 6, 16),
        (0x6474E552, 0x180, 0x180, 0x20, 0x20, 4, 1),
    ]
    if is_64:
        struct.pack_into(
            "<HHIQQQIHHHHHH", data, 16, 3, machine, 1, 0, phoff, 0, 0,
            header_size, phentsize, len(program_headers), 0, 0, 0,
        )
        for index, (ptype, offset, vaddr, filesz, memsz, flags, align) in enumerate(program_headers):
            struct.pack_into(
                "<IIQQQQQQ", data, phoff + index * phentsize,
                ptype, flags, offset, vaddr, vaddr, filesz, memsz, align,
            )
    else:
        struct.pack_into(
            "<HHIIIIIHHHHHH", data, 16, 3, machine, 1, 0, phoff, 0, 0,
            header_size, phentsize, len(program_headers), 0, 0, 0,
        )
        for index, (ptype, offset, vaddr, filesz, memsz, flags, align) in enumerate(program_headers):
            struct.pack_into(
                "<IIIIIIII", data, phoff + index * phentsize,
                ptype, offset, vaddr, vaddr, filesz, memsz, flags, align,
            )
    return bytes(data)


class ArmElfAbiTests(unittest.TestCase):
    def test_arm64_shared_elf_is_accepted(self):
        parsed = _parse_elf(
            make_shared_elf(2, 183), "arm64-v8a", "lib/arm64-v8a/example.so"
        )
        self.assertEqual(parsed["elf_class"], 64)
        self.assertEqual(parsed["machine"], 183)
        self.assertEqual(parsed["elf_type"], "ET_DYN")
        self.assertEqual(parsed["soname"], "libexample.so")
        self.assertTrue(parsed["gnu_relro"])
        self.assertTrue(parsed["non_executable_stack"])
        self.assertTrue(parsed["bind_now"])

    def test_armv7_shared_elf_is_accepted(self):
        parsed = _parse_elf(
            make_shared_elf(1, 40), "armeabi-v7a", "lib/armeabi-v7a/example.so"
        )
        self.assertEqual(parsed["elf_class"], 32)
        self.assertEqual(parsed["machine"], 40)
        self.assertTrue(parsed["bind_now"])

    def test_abi_mismatch_is_rejected(self):
        with self.assertRaises(AuditError):
            _parse_elf(make_shared_elf(2, 183), "armeabi-v7a", "lib/armeabi-v7a/example.so")


if __name__ == "__main__":
    unittest.main()
