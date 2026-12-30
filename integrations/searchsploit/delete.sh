#!/data/data/com.termux/files/usr/bin/bash
set -Eeuo pipefail
IFS=$'\n\t'
root="$HOME/.local/share/chatplus/exploitdb"
wrapper="$HOME/.local/bin/searchsploit"
fail() { printf '%s\n' "$*" >&2; exit 1; }
for parent in "$HOME/.local" "$HOME/.local/share" "$HOME/.local/share/chatplus" "$root" "$HOME/.local/bin"; do
  [[ ! -L "$parent" ]] || fail 'Refusing symlink directory'
done
declare -a owned=()
if [[ -d "$root" ]]; then
  while IFS= read -r -d '' marker; do
    dir="$(dirname "$marker")"
    version="${dir##*/}"
    [[ "$dir" == "$root/$version" && "$version" =~ ^[0-9a-f]{40}$ && ! -L "$dir" && -f "$marker" && ! -L "$marker" ]] || fail 'Refusing unexpected marker'
    [[ "$(wc -c < "$marker")" == 41 && "$(cat "$marker")" == "$version" ]] || fail 'Refusing unexpected marker contents'
    owned+=("$dir")
  done < <(find "$root" -mindepth 2 -maxdepth 2 -name .chatplus-exploitdb-commit -print0)
fi
if [[ -e "$wrapper" || -L "$wrapper" ]]; then
  [[ -f "$wrapper" && ! -L "$wrapper" ]] || fail 'Refusing to remove non-regular wrapper'
  grep -Fxq '# CHATPLUS-MANAGED-SEARCHSPLOIT' "$wrapper" || fail 'Refusing to remove unmanaged searchsploit command'
  approved=false
  for dir in "${owned[@]}"; do
    if grep -Fxq "exec \"$dir/searchsploit\" \"\$@\"" "$wrapper"; then approved=true; break; fi
  done
  [[ "$approved" == true ]] || fail 'Ownership marker path mismatch'
  rm -- "$wrapper"
fi
for dir in "${owned[@]}"; do
  rm -rf -- "$dir"
done
if [[ -d "$root" ]]; then rmdir "$root" 2>/dev/null || true; fi
echo 'Removed only Chat+ managed SearchSploit installs.'
