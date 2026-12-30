#!/bin/sh
set -eu
printf '%s\n' \
  'Chat+ Router Scan integration is disabled.' \
  'The supplied rs-module declares proprietary software and warns that telemetry/data collection may be present.' \
  'Its installer sets world-writable permissions, writes into /usr/bin and /lib, and installs default authentication lists.' \
  'No binary, shared library, credential list, or privileged file operation is permitted.'
exit 78
