#!/data/data/com.termux/files/usr/bin/bash
set -Eeuo pipefail
IFS=$'\n\t'
root="$HOME/.local/share/chatplus/exploitdb"
wrapper="$HOME/.local/bin/searchsploit"
if [[ -e "$wrapper" || -L "$wrapper" ]]; then
  [[ -f "$wrapper" && ! -L "$wrapper" ]] || { echo 'Refusing to remove non-regular wrapper' >&2; exit 1; }
  grep -Fxq '# CHATPLUS-MANAGED-SEARCHSPLOIT' "$wrapper" || { echo 'Refusing to remove unmanaged searchsploit command' >&2; exit 1; }
  grep -Fq "$root/" "$wrapper" || { echo 'Ownership marker path mismatch' >&2; exit 1; }
  rm -- "$wrapper"
fi
if [[ -d "$root" && ! -L "$root" ]]; then
  while IFS= read -r -d '' marker; do
    dir="$(dirname "$marker")"
    [[ "$dir" == "$root/"* ]] || { echo "Unexpected marker: $marker" >&2; exit 1; }
    rm -rf -- "$dir"
  done < <(find "$root" -mindepth 2 -maxdepth 2 -type f -name .chatplus-exploitdb-commit -print0)
  rmdir "$root" 2>/dev/null || true
fi
echo 'Removed only Chat+ managed SearchSploit installs.'
