#!/bin/sh
# Run from the Foundation root. Never replace an existing environment.
set -eu
umask 077
[ "$(uname -s)" = Darwin ] && [ -f package-lock.json ] && [ -f requirements.txt ] || exit 1
runtime=${1:?Pass an absolute local runtime directory outside OneDrive}
case "$runtime" in
  /*) ;;
  *) exit 1 ;;
esac
for folder in .local "$runtime"; do
  [ ! -L "$folder" ] || exit 1
done
mkdir -p "$runtime"
runtime=$(cd "$runtime" && pwd -P)
case "$runtime/" in
  */CloudStorage/*|"$PWD/"*) echo "Use a separate local directory" >&2; exit 1 ;;
esac
for target in node_modules .local/mac-venv "$runtime/deps" "$runtime/venv"; do
  if [ -e "$target" ] || [ -L "$target" ]; then
    echo "Existing path, refusing to replace: $target" >&2
    exit 1
  fi
done
mkdir "$runtime/deps"
cp package.json package-lock.json "$runtime/deps/"
(cd "$runtime/deps" && npm ci --ignore-scripts --no-audit --no-fund --cache "$runtime/npm")
"${PYTHON:-python3.14}" -m venv "$runtime/venv"
"$runtime/venv/bin/python" -m pip install --no-cache-dir -r requirements.txt
"$runtime/venv/bin/python" -m playwright install chromium firefox webkit
mkdir -p .local
ln -s "$runtime/venv" .local/mac-venv
ln -s "$runtime/deps/node_modules" node_modules
