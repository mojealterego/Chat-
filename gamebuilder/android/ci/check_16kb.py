#!/usr/bin/env python3
"""Weryfikacja 16 KB page size: segmenty PT_LOAD bibliotek .so
w APK/AAB/katalogu musza miec p_align >= 16384 (Google Play
od 1.02.2027 dla targetSdk 35+). Czysty stdlib, bez zaleznosci.
Uzycie: check_16kb.py <plik.apk|plik.aab|katalog> [...]
Kod wyjscia: 0 OK (tez gdy brak .so), 1 naruszenie, 2 blad."""
import struct, sys, zipfile
from pathlib import Path

def elf_alignments(data):
    if data[:4] != b"\x7fELF" or data[4] != 2:  # tylko ELF64
        return []
    e_phoff = struct.unpack_from("<Q", data, 32)[0]
    e_phentsize, e_phnum = struct.unpack_from("<HH", data, 54)
    out = []
    for i in range(e_phnum):
        off = e_phoff + i * e_phentsize
        p_type = struct.unpack_from("<I", data, off)[0]
        if p_type == 1:  # PT_LOAD
            out.append(struct.unpack_from("<Q", data, off + 48)[0])
    return out

def check(name, data):
    bad = [a for a in elf_alignments(data) if a < 16384]
    if bad:
        print(f"FAIL {name}: PT_LOAD align {bad} < 16384")
        return False
    print(f"OK   {name}")
    return True

def main(paths):
    ok, found = True, 0
    for p in paths:
        path = Path(p)
        if path.is_dir():
            for so in sorted(path.rglob("*.so")):
                found += 1
                ok &= check(str(so), so.read_bytes())
        elif path.suffix in (".apk", ".aab", ".zip"):
            with zipfile.ZipFile(path) as z:
                for n in z.namelist():
                    if n.endswith(".so"):
                        found += 1
                        ok &= check(f"{path}!{n}", z.read(n))
        else:
            print(f"pominieto (nieznany typ): {path}")
    print(f"bibliotek .so: {found}; wynik: {'OK' if ok else 'FAIL'}")
    return 0 if ok else 1

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(2)
    sys.exit(main(sys.argv[1:]))
