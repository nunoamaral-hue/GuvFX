#!/bin/bash
# Workflow stage 3 helper (NODE): verify signature vs pinned release key, assemble (READY last), full validate.
# Value-blind. Args: <candidate_dir> <signature_path> <calendar_store> <sealed_out_dir>
set -e
CAND="$1"; SIG="$2"; CAL="$3"; OUTDIR="$4"
PY="/home/ubuntu/tim-build-venv/bin/python"; CLI="/home/ubuntu/tim-pilot-f715b5bd/tools/tim_release_cli.py"
rm -rf "$OUTDIR"; mkdir -p "$(dirname "$OUTDIR")"
cp -r "$CAND" "$OUTDIR"
rm -f "$OUTDIR/manifest.sig.json" "$OUTDIR/READY"
NOWZ=$(date -u +%Y-%m-%dT%H:%M:%SZ)
echo "WFVERIFY|assemble_begin"
"$PY" "$CLI" assemble --candidate "$OUTDIR" --signature "$SIG" --ready-created-at "$NOWZ"
echo "WFVERIFY|validate_begin"
"$PY" "$CLI" validate --release-dir "$OUTDIR" --calendar-store "$CAL"
echo "WFVERIFY|ready_last=$([ -f "$OUTDIR/READY" ] && echo true || echo false)"
echo "WFVERIFY_DONE"
