# SearchSploit / Exploit-DB integration

This module installs a pinned local reference checkout of the official Exploit-DB repository. It does not execute exploits, install system packages, use root, or delete unrelated files.

## Install

1. Obtain the official repository from https://github.com/offensive-security/exploitdb.
2. Select a full 40-character commit SHA and check out that exact commit.
3. Run:

```bash
./install.sh --source /path/to/exploitdb --commit FULL_40_CHARACTER_SHA
```

The installer validates the remote URL and exact commit, then creates a private Chat+-owned copy under `~/.local/share/chatplus/exploitdb/`. It refuses to overwrite an existing `~/.local/bin/searchsploit`.

## Remove

```bash
./delete.sh
```

Removal is restricted to versions carrying Chat+'s ownership marker. Unrelated files are not removed.

Exploit-DB entries are untrusted reference material. Use only in authorized security-testing contexts. This integration provides search and reference functionality, not automated exploit execution.
