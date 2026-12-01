#!/usr/bin/env bash
set -euo pipefail

# Safely inspect Android /data storage usage and flush rebuildable app caches via ADB.
# Runs in DRY-RUN mode by default. Pass --execute to run `pm trim-caches`.

EXECUTE="0"
SERIAL=""
TARGET_BYTES="999999999999"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --execute)
      EXECUTE="1"
      shift
      ;;
    --serial|-s)
      SERIAL="${2:-}"
      shift 2
      ;;
    --target-bytes)
      TARGET_BYTES="${2:-999999999999}"
      shift 2
      ;;
    -h|--help)
      echo "Usage: $0 [--execute] [--serial SERIAL] [--target-bytes BYTES]"
      exit 0
      ;;
    *)
      echo "Unknown option: $1" >&2
      exit 2
      ;;
  esac
done

if ! command -v adb >/dev/null 2>&1; then
  echo "adb not found in PATH. Install Android Platform Tools first." >&2
  exit 1
fi

ADB_ARGS=()
if [[ -n "$SERIAL" ]]; then
  ADB_ARGS=(-s "$SERIAL")
fi

if ! adb devices | grep -Eq '^[[:graph:]]+[[:space:]]+device$'; then
  echo "No authorized ADB device connected. Enable USB Debugging and accept the RSA prompt on your phone." >&2
  exit 1
fi

get_data_usage() {
  adb "${ADB_ARGS[@]}" shell df -h /data | awk '/\/data$/ {line=$0} END {if (line=="") line=$0; print line}'
}

BEFORE="$(get_data_usage)"
echo "[BEFORE] $BEFORE"

if [[ "$EXECUTE" != "1" ]]; then
  echo "[DRY-RUN] No changes made. Re-run with --execute to run: adb shell pm trim-caches $TARGET_BYTES"
  exit 0
fi

echo "[RUN] Executing: adb shell pm trim-caches $TARGET_BYTES"
adb "${ADB_ARGS[@]}" shell pm trim-caches "$TARGET_BYTES"

AFTER="$(get_data_usage)"
echo "[AFTER]  $AFTER"
echo "[DONE] App logins and user files were not touched."
