#!/usr/bin/env bash
# One entry point for the repository's deterministic checks. No network,
# no model API calls, no Orca connection, no outward actions.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."

echo "[1/10] skill catalog, real YAML frontmatter, router, generated refs, raw payloads"
node scripts/validate-skills.mjs
echo "[2/10] frontmatter fixture regressions"
python3 scripts/quality/test_frontmatter.py
echo "[3/10] local Markdown links"
node scripts/quality/check-links.mjs
echo "[4/10] resume scanner regressions"
python3 scripts/orca-resume/test_scan.py
echo "[5/10] benchmark validity regressions"
python3 scripts/benchmark/test_hstack_bench.py
echo "[6/10] live benchmark harness regressions"
python3 -m pytest scripts/benchmark/test_live_bench.py -q
echo "[7/10] authorization document checks"
python3 scripts/quality/test_authorization_scope.py
echo "[8/10] handoff/process document checks"
python3 scripts/quality/test_handoff_lifecycle.py
echo "[9/10] Orca closeout preflight regressions"
python3 scripts/orca-closeout/test_check.py
echo "[10/10] whitespace / diff hygiene"
git diff --check

echo "V6 Git integration pilot fixtures"
python3 docs/proposals/v6-git-pilot/validate.py

echo "V6 design pilot fixtures"
python3 docs/proposals/v6-design/validate.py

echo "V6 Orca escalation preflight regressions"
python3 scripts/orca-escalation/test_check.py

echo "V6 verified completion and recovery regressions"
python3 scripts/orca-completion/test_check.py

echo "V6 Orca independent-wave planner regressions"
python3 scripts/orca-parallel/test_plan.py

echo "V6 read-only package canary"
python3 -B scripts/orca-parallel/canary.py

echo "V6 scoped CEO installation and rollback regressions"
python3 scripts/install/test_ceo_v6_install.py
python3 -B scripts/install/test_task_closure_install.py

python3 scripts/token-balancer/test_snapshot.py
python3 scripts/token-balancer/test_recalibrate.py

echo "All repository checks passed."
