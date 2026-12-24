#!/bin/sh
set -eu
printf '%s\n' \
  'No Router Scan files were installed by Chat+.' \
  'Refusing to delete /usr/bin/rs, /lib/liblibrouter.so, or /sdcard/Stryker paths because ownership cannot be proven.' \
  'If a previous manual installation exists, inspect and remove it manually after verifying its provenance.'
exit 78
