#!/usr/bin/env bash
set -euo pipefail
REPO="${1:-/root/cain-studio-platform}"
MISSION="$REPO/CAIN42_HDA1_RSI_MISSION_2026-12-11"
echo '[1/5] Verify frozen HDA-1 offline (zero CAIN imports)'
python3 -I "$REPO/cain/hda/verify_hda1_offline.py" "$REPO/artifacts/hda"
echo '[2/5] Verify complete mission package offline (zero CAIN imports)'
python3 -I "$MISSION/CAIN_REPRODUCTION_PACKAGE/verify_mission_offline.py" "$MISSION" "$REPO"
echo '[3/5] Optional full re-execution commands (deterministic):'
echo '  python3 cain/hda2_rsi/phase1_2_forensics.py'
echo '  python3 cain/hda2_rsi/phase3_frontier.py'
echo '  python3 cain/hda2_rsi/phase4_inventor_eval.py'
echo '  python3 cain/hda2_rsi/phase5_stream_v2_eval.py'
echo '  python3 cain/hda2_rsi/second_order_rsi.py'
