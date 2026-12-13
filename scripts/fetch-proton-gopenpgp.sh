#!/usr/bin/env bash
set -euo pipefail

# Fetch the official GopenPGP Android AAR shipped with Proton Core 34.0.0.
# Run from the android-drive repository root.
CORE_COMMIT="4ded50460a8ea624339b9ecdd69d5d582cd73233"
EXPECTED_GIT_BLOB_SHA="0151f7b41b77acfcf3b1fec9d4ffff1a6e815b38"
SOURCE_URL="https://raw.githubusercontent.com/ProtonMail/protoncore_android/${CORE_COMMIT}/gopenpgp/gopenpgp.aar"
DEST_DIR="../proton-libs/gopenpgp"
DEST_FILE="${DEST_DIR}/gopenpgp.aar"
TMP_FILE="${DEST_FILE}.download"

command -v curl >/dev/null 2>&1 || { echo "ERROR: curl is required." >&2; exit 1; }
command -v git >/dev/null 2>&1 || { echo "ERROR: git is required to verify the Git blob SHA." >&2; exit 1; }

mkdir -p "${DEST_DIR}"
trap 'rm -f "${TMP_FILE}"' EXIT

echo "Downloading Proton's pinned GopenPGP AAR..."
curl --fail --location --silent --show-error "${SOURCE_URL}" --output "${TMP_FILE}"

ACTUAL_GIT_BLOB_SHA="$(git hash-object "${TMP_FILE}")"
if [[ "${ACTUAL_GIT_BLOB_SHA}" != "${EXPECTED_GIT_BLOB_SHA}" ]]; then
  echo "ERROR: AAR integrity check failed." >&2
  echo "Expected Git blob: ${EXPECTED_GIT_BLOB_SHA}" >&2
  echo "Actual Git blob:   ${ACTUAL_GIT_BLOB_SHA}" >&2
  exit 1
fi

mv "${TMP_FILE}" "${DEST_FILE}"
trap - EXIT
echo "Verified AAR installed at: ${DEST_FILE}"
echo "Git blob SHA: ${ACTUAL_GIT_BLOB_SHA}"
