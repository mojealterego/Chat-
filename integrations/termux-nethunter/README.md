# Termux → NetHunter helper (hardened)

The legacy v1.0 script is not safe to run: it uninstalls existing applications, downloads APKs over plain HTTP, grants broad permissions, uses unquoted paths, and extracts unverified rootfs archives as root.

The replacement at `integrations/termux-nethunter/main.sh` has three explicit modes:

- `verify`: validates SHA-256 and Android package IDs; makes no device changes.
- `stage`: verifies and stages APKs in a private directory.
- `install`: requires the exact word `INSTALL`, then uses `pm install -r` only. It never uninstalls existing apps or grants permissions.

Example:

```bash
./main.sh verify --nhterm ./nhterm.apk --nhterm-sha256 64_HEX_SHA \
  --nethunter ./nethunter.apk --nethunter-sha256 64_HEX_SHA
```

Requirements: Termux, Bash, SHA-256 utility, and Android `aapt` or `apkanalyzer`.

APK files and digests must be obtained independently from a trusted source. The helper deliberately does not download binaries or install a Kali/NetHunter root filesystem. Use the official NetHunter instructions for device-specific rootfs setup.
