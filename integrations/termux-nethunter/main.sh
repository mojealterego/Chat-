#!/data/data/com.termux/files/usr/bin/bash
set -Eeuo pipefail
IFS=$'\n\t'
umask 077
die() { printf 'Chat+ NetHunter helper: %s\n' "$*" >&2; exit 1; }
usage() {
  printf '%s\n' 'Usage: main.sh verify|stage|install --nhterm FILE --nhterm-sha256 HEX --nethunter FILE --nethunter-sha256 HEX'
  printf '%s\n' 'APK files and SHA-256 values must come from independently trusted sources.'
}
hash_file() {
  if command -v sha256sum >/dev/null 2>&1; then sha256sum "$1" | awk '{print $1}'
  elif command -v shasum >/dev/null 2>&1; then shasum -a 256 "$1" | awk '{print $1}'
  else die 'sha256sum or shasum is required'; fi
}
verify_one() {
  local file="$1" expected="$2" package="$3" actual
  [[ -f "$file" && ! -L "$file" ]] || die "Not a regular APK: $file"
  [[ "$expected" =~ ^[0-9a-fA-F]{64}$ ]] || die "Invalid SHA-256 for $file"
  actual="$(hash_file "$file")"
  [[ "$(printf '%s' "$actual" | tr '[:upper:]' '[:lower:]')" == "$(printf '%s' "$expected" | tr '[:upper:]' '[:lower:]')" ]] || die "SHA-256 mismatch: $file"
  if command -v aapt >/dev/null 2>&1; then
    aapt dump badging "$file" | grep -Fq "package: name='$package'" || die "Wrong package ID in $file"
  elif command -v apkanalyzer >/dev/null 2>&1; then
    [[ "$(apkanalyzer manifest application-id "$file")" == "$package" ]] || die "Wrong package ID in $file"
  else
    die 'aapt or apkanalyzer is required to verify package IDs'
  fi
  printf 'PASS %s %s\n' "$package" "$actual"
}
main() {
  [[ $# -ge 1 ]] || { usage; exit 2; }
  local action="$1"; shift
  local nhterm="" nhterm_sha="" nethunter="" nethunter_sha="" answer stage
  while (($#)); do
    case "$1" in
      --nhterm) (($# >= 2)) || die '--nhterm requires a path'; nhterm="$2"; shift 2 ;;
      --nhterm-sha256) (($# >= 2)) || die '--nhterm-sha256 requires a digest'; nhterm_sha="$2"; shift 2 ;;
      --nethunter) (($# >= 2)) || die '--nethunter requires a path'; nethunter="$2"; shift 2 ;;
      --nethunter-sha256) (($# >= 2)) || die '--nethunter-sha256 requires a digest'; nethunter_sha="$2"; shift 2 ;;
      -h|--help) usage; return 0 ;;
      *) die "Unknown option: $1" ;;
    esac
  done
  case "$action" in verify|stage|install) ;; *) usage; die 'Unknown action' ;; esac
  verify_one "$nhterm" "$nhterm_sha" 'com.offsec.nhterm'
  verify_one "$nethunter" "$nethunter_sha" 'com.offsec.nethunter'
  [[ "$nhterm" != "$nethunter" ]] || die 'Both APK paths are identical'
  [[ "$action" == verify ]] && { echo 'Verified; no device changes made.'; return 0; }
  stage="$HOME/.local/share/chatplus/nethunter-apks"
  mkdir -p "$stage"
  chmod 700 "$stage"
  install -m 600 "$nhterm" "$stage/nhterm.apk"
  install -m 600 "$nethunter" "$stage/nethunter.apk"
  echo "Verified APKs staged in $stage"
  [[ "$action" == stage ]] && return 0
  command -v pm >/dev/null 2>&1 || die 'Android package manager command pm is unavailable'
  echo 'This updates/installs only the two verified package IDs. No app is uninstalled and no permission is granted.'
  read -r -p 'Type INSTALL to continue: ' answer
  [[ "$answer" == INSTALL ]] || die 'Cancelled'
  pm install -r "$stage/nhterm.apk" || die 'NetHunter Terminal installation failed'
  pm install -r "$stage/nethunter.apk" || die 'NetHunter installation failed'
}
main "$@"
