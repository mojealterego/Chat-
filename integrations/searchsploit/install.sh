#!/data/data/com.termux/files/usr/bin/bash
set -Eeuo pipefail
IFS=$'\n\t'
umask 077
die() { printf 'Chat+ SearchSploit: %s\n' "$*" >&2; exit 1; }
source_dir=""
commit=""
while (($#)); do
  case "$1" in
    --source) (($# >= 2)) || die '--source requires a path'; source_dir="$2"; shift 2 ;;
    --commit) (($# >= 2)) || die '--commit requires a full SHA'; commit="$2"; shift 2 ;;
    -h|--help) echo 'Usage: install.sh --source EXISTING_EXPLOITDB_CHECKOUT --commit 40_HEX_SHA'; exit 0 ;;
    *) die "Unknown option: $1" ;;
  esac
done
[[ "$commit" =~ ^[0-9a-fA-F]{40}$ ]] || die 'A full 40-character commit SHA is mandatory'
[[ -d "$source_dir/.git" && ! -L "$source_dir" ]] || die 'Source must be an existing Git checkout'
command -v git >/dev/null 2>&1 || die 'git is required'
origin="$(git -C "$source_dir" remote get-url origin)"
case "$origin" in
  https://github.com/offensive-security/exploitdb|https://github.com/offensive-security/exploitdb.git) ;;
  *) die "Unexpected upstream: $origin" ;;
esac
actual="$(git -C "$source_dir" rev-parse HEAD)"
[[ "$actual" == "$commit" ]] || die "Expected $commit but found $actual"
[[ -x "$source_dir/searchsploit" ]] || die 'searchsploit executable missing'
root="$HOME/.local/share/chatplus/exploitdb"
dest="$root/$commit"
bin="$HOME/.local/bin"
[[ ! -e "$dest" ]] || die 'This pinned version is already installed'
[[ ! -e "$bin/searchsploit" && ! -L "$bin/searchsploit" ]] || die 'Refusing to overwrite an existing searchsploit command'
mkdir -p "$root" "$bin"
git clone --quiet --shared --no-hardlinks "$source_dir" "$dest"
git -C "$dest" checkout --quiet --detach "$commit"
printf '%s\n' "$commit" > "$dest/.chatplus-exploitdb-commit"
tmp="$(mktemp "$bin/.searchsploit.XXXXXX")"
cat > "$tmp" <<EOF
#!/bin/sh
set -eu
exec "$dest/searchsploit" "\$@"
EOF
chmod 700 "$tmp"
mv "$tmp" "$bin/searchsploit"
echo "Installed pinned Exploit-DB revision $commit"
echo 'The database is for reference/search only; this installer does not execute exploits.'
