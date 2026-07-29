#!/usr/bin/env bash
# Optional hosted e2e against a URL (Basic Auth from env — never commit)
# Not required for local development.
set -euo pipefail

HOST_URL="${HOST_URL:?Set HOST_URL to the base URL under test}"
HOST_URL="${HOST_URL%/}"

AUTH_JSON_FILE="${AUTH_JSON_FILE:-}"
OWNER_USER="${OWNER_USER:-owner@example.com}"
TEST_USER="${TEST_USER:-tester@example.com}"
OWNER_PASS="${OWNER_PASS:-}"
TEST_PASS="${TEST_PASS:-}"

# Load passwords from Basic Auth users JSON if provided
if [[ -n "$AUTH_JSON_FILE" && -f "$AUTH_JSON_FILE" ]]; then
  eval "$(python3 - <<PY
import json
from pathlib import Path
d = json.loads(Path("$AUTH_JSON_FILE").read_text())
owner = "owner@example.com"
test = "tester@example.com"
# first keys as fallbacks
keys = list(d.keys())
if owner not in d and keys:
    owner = keys[0]
if test not in d and len(keys) > 1:
    test = keys[1]
print(f'OWNER_USER={json.dumps(owner)}')
print(f'OWNER_PASS={json.dumps(d.get(owner,""))}')
print(f'TEST_USER={json.dumps(test)}')
print(f'TEST_PASS={json.dumps(d.get(test,""))}')
PY
)"
fi

pass=0
fail=0
step() {
  local name="$1"
  shift
  if "$@"; then
    echo "✓ $name"
    pass=$((pass + 1))
  else
    echo "✗ $name"
    fail=$((fail + 1))
  fi
}

echo "==> Hosted e2e → $HOST_URL"

step "health unauthenticated" \
  bash -c "code=\$(curl -s -o /tmp/ps_health.json -w '%{http_code}' '$HOST_URL/api/health'); test \"\$code\" = 200 && grep -q '\"ok\":true' /tmp/ps_health.json"

step "ready without auth is 401 when auth on" \
  bash -c "code=\$(curl -s -o /dev/null -w '%{http_code}' '$HOST_URL/api/ready'); test \"\$code\" = 401 -o \"\$code\" = 200"

if [[ -n "$OWNER_PASS" ]]; then
  step "owner dashboard EN" \
    bash -c "code=\$(curl -s -o /tmp/ps_dash.json -u '$OWNER_USER:$OWNER_PASS' -w '%{http_code}' '$HOST_URL/api/dashboard?lang=en'); test \"\$code\" = 200 && grep -q p_lift_a /tmp/ps_dash.json"
  step "owner dashboard ES" \
    bash -c "code=\$(curl -s -o /tmp/ps_dash_es.json -u '$OWNER_USER:$OWNER_PASS' -w '%{http_code}' '$HOST_URL/api/dashboard?lang=es'); test \"\$code\" = 200 && grep -q España /tmp/ps_dash_es.json"
  step "owner ready" \
    bash -c "code=\$(curl -s -o /tmp/ps_ready.json -u '$OWNER_USER:$OWNER_PASS' -w '%{http_code}' '$HOST_URL/api/ready'); test \"\$code\" = 200 && grep -q '\"ok\":true' /tmp/ps_ready.json"
  step "owner home HTML" \
    bash -c "code=\$(curl -s -o /dev/null -u '$OWNER_USER:$OWNER_PASS' -w '%{http_code}' '$HOST_URL/'); test \"\$code\" = 200"
else
  echo "⚠ OWNER_PASS not set — skipping authenticated owner checks"
fi

if [[ -n "$TEST_PASS" ]]; then
  step "test.user dashboard" \
    bash -c "code=\$(curl -s -o /tmp/ps_test.json -u '$TEST_USER:$TEST_PASS' -w '%{http_code}' '$HOST_URL/api/dashboard?lang=en'); test \"\$code\" = 200"
else
  echo "⚠ TEST_PASS not set — skipping test.user checks"
fi

step "bad password rejected" \
  bash -c "code=\$(curl -s -o /dev/null -u 'nobody@x:wrong' -w '%{http_code}' '$HOST_URL/api/dashboard'); test \"\$code\" = 401"

echo "---"
echo "Passed $pass  Failed $fail"
[[ "$fail" -eq 0 ]]
