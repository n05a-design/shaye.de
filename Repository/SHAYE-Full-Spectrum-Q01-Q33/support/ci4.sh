set -ex
cd $O/ci-final
unset PYTHONPATH
export ASTRO_TELEMETRY_DISABLED=1
python -m venv .local/venv
export PATH="$PWD/.local/venv/bin:$PATH"
uv pip install --python .local/venv/bin/python -r requirements.txt ruff
npm ci --no-audit --prefer-offline
npm run design
npm run build:fixture
node scripts/release.mjs || test $? -eq 2
node scripts/release.mjs --public || test $? -eq 2
python scripts/qa_suite.py --profile quick --fixture --out "$O/ci-out4"
python tests/test_pq_contracts.py Contracts.test_identity Contracts.test_css Contracts.test_http
python scripts/release_e.py SYNTHETIC_ONLY
python tests/test_public_release.py
python tests/indexing_policy.py
python tests/release_atomic.py
