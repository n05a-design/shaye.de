#!/bin/zsh
set -eu
cd "${0:A:h}"
for runner in "${SHAYE_PYTHON:-}" /usr/bin/python3 python3; do
  if [[ -n "$runner" ]] && "$runner" -c 'import sys; sys.exit(sys.version_info < (3,9))' 2>/dev/null; then
    exec "$runner" -B start_rc1.py
  fi
done
echo "Python ab 3.9 fehlt. SHAYE_PYTHON auf einen geeigneten Interpreter setzen." >&2
exit 1
