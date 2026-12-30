#!/bin/zsh
set -eu
cd "${0:A:h}"
shasum -a 256 -c --quiet SHA256SUMS
for port in 4364 4365; do
 if lsof -nP -iTCP:$port -sTCP:LISTEN; then echo "Port $port belegt. Bestehende Sitzung prüfen."; exit 1; fi
done
/Users/shaye/.pyenv/shims/python3 serve_rc1.py site-private 4364 &
site=$!
/Users/shaye/.pyenv/shims/python3 serve_rc1.py preview/E 4365 preview/R &
preview=$!
trap 'kill $site $preview 2>/dev/null || true' EXIT
trap 'exit' INT TERM
sleep 1
curl -fsS http://127.0.0.1:4364/ >/dev/null
curl -fsS http://127.0.0.1:4365/system/ >/dev/null
echo 'http://127.0.0.1:4365/system/ · Beenden mit Ctrl+C'
wait
