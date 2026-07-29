#!/usr/bin/env bash
# Create Secret Manager secret from a Basic Auth users JSON file + IAM bindings.
# Never commit real passwords. Use deploy/.local/basic-auth-users.json (gitignored).
#
# Usage:
#   AUTH_JSON_FILE=deploy/.local/basic-auth-users.json ./deploy/setup-secrets-and-iam.sh
# Or env OWNER_*/TEST_* (legacy).

set -euo pipefail

PROJECT="${PROJECT_ID:?Set PROJECT_ID to your GCP project}"
REGION="${REGION:-us-central1}"
SECRET_ID="${SECRET_ID:-pred-sky-basic-auth-json}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
AUTH_JSON_FILE="${AUTH_JSON_FILE:-$ROOT/deploy/.local/basic-auth-users.json}"

echo "==> Project: $PROJECT  Secret: $SECRET_ID"
echo "==> Auth JSON file: $AUTH_JSON_FILE"

if ! gcloud auth print-access-token >/dev/null 2>&1; then
  echo "ERROR: gcloud not authenticated. Run: gcloud auth login"
  exit 1
fi

gcloud config set project "$PROJECT" --quiet

gcloud services enable \
  run.googleapis.com \
  secretmanager.googleapis.com \
  artifactregistry.googleapis.com \
  cloudbuild.googleapis.com \
  iam.googleapis.com \
  --project="$PROJECT" --quiet

PROJECT_NUMBER="$(gcloud projects describe "$PROJECT" --format='value(projectNumber)')"
RUNTIME_SA="${RUNTIME_SA:-${PROJECT_NUMBER}-compute@developer.gserviceaccount.com}"
CB_SA="${PROJECT_NUMBER}@cloudbuild.gserviceaccount.com"

echo "==> Runtime SA: $RUNTIME_SA"
echo "==> Cloud Build SA: $CB_SA"

# Resolve AUTH_JSON content
if [[ -f "$AUTH_JSON_FILE" ]]; then
  # Validate JSON object of string→string
  python3 - <<PY
import json, sys
from pathlib import Path
p = Path("$AUTH_JSON_FILE")
d = json.loads(p.read_text())
if not isinstance(d, dict) or not d:
    sys.exit("AUTH JSON must be non-empty object {email: password}")
for k, v in d.items():
    if not isinstance(k, str) or not isinstance(v, str) or not k or not v:
        sys.exit(f"Invalid entry for {k!r}")
    if "CHANGE_ME" in v:
        sys.exit(f"Placeholder password for {k} — use real values in .local JSON")
print("JSON OK:", ", ".join(d.keys()))
PY
  AUTH_JSON="$(python3 -c "import json;from pathlib import Path;print(json.dumps(json.loads(Path('$AUTH_JSON_FILE').read_text()), ensure_ascii=False))")"
elif [[ -n "${OWNER_USER:-}" && -n "${OWNER_PASS:-}" && -n "${TEST_USER:-}" && -n "${TEST_PASS:-}" ]]; then
  AUTH_JSON="$(OWNER_USER="$OWNER_USER" OWNER_PASS="$OWNER_PASS" TEST_USER="$TEST_USER" TEST_PASS="$TEST_PASS" python3 - <<'PY'
import json, os
print(json.dumps({
  os.environ["OWNER_USER"]: os.environ["OWNER_PASS"],
  os.environ["TEST_USER"]: os.environ["TEST_PASS"],
}, ensure_ascii=False))
PY
)"
else
  echo "ERROR: Provide AUTH_JSON_FILE (preferred) or OWNER_USER/OWNER_PASS/TEST_USER/TEST_PASS"
  echo "Example file (see deploy/basic-auth-users.example.json):"
  echo '  {"owner@example.com":"…","tester@example.com":"…"}'
  exit 1
fi

if gcloud secrets describe "$SECRET_ID" --project="$PROJECT" &>/dev/null; then
  echo "==> Adding new secret version to $SECRET_ID"
  printf '%s' "$AUTH_JSON" | gcloud secrets versions add "$SECRET_ID" \
    --project="$PROJECT" --data-file=-
else
  echo "==> Creating secret $SECRET_ID"
  printf '%s' "$AUTH_JSON" | gcloud secrets create "$SECRET_ID" \
    --project="$PROJECT" \
    --replication-policy=automatic \
    --data-file=-
fi

gcloud secrets add-iam-policy-binding "$SECRET_ID" \
  --project="$PROJECT" \
  --member="serviceAccount:${RUNTIME_SA}" \
  --role="roles/secretmanager.secretAccessor" \
  --quiet

gcloud secrets add-iam-policy-binding "$SECRET_ID" \
  --project="$PROJECT" \
  --member="serviceAccount:${CB_SA}" \
  --role="roles/secretmanager.secretAccessor" \
  --quiet

gcloud projects add-iam-policy-binding "$PROJECT" \
  --member="serviceAccount:${CB_SA}" \
  --role="roles/run.admin" \
  --quiet >/dev/null || true
gcloud projects add-iam-policy-binding "$PROJECT" \
  --member="serviceAccount:${CB_SA}" \
  --role="roles/iam.serviceAccountUser" \
  --quiet >/dev/null || true
gcloud projects add-iam-policy-binding "$PROJECT" \
  --member="serviceAccount:${CB_SA}" \
  --role="roles/artifactregistry.writer" \
  --quiet >/dev/null || true

echo "==> Secret + IAM wired from JSON."
echo "    Secret: projects/${PROJECT}/secrets/${SECRET_ID}"
echo "    Source: $AUTH_JSON_FILE"
echo "Next: ./deploy/deploy-cloud-run.sh"
