#!/usr/bin/env python3
"""Portable offline verifier for this repository (added 18 Dec 2026).

    python3 -I VERIFY.py          # from the repository root; no network needed

Why this file exists: the package verifier
  CAIN42_HDA1_RSI_MISSION_2026-12-11/CAIN_REPRODUCTION_PACKAGE/verify_mission_offline.py
works, but it needs two arguments (the mission folder and the repository root).
Without the second one it silently uses /root/cain-studio-platform, a folder that
exists only on CAIN's own server, and the package's reproduce.sh does the same and
calls scripts at paths (cain/hda/verify_hda1_offline.py, cain/hda2_rsi/) that are
not in this repository. Both files are hash-locked in SHA256SUMS.txt and are left
unchanged. This script checks the verifier's hash, then runs it with the right
arguments, so it can never fall back to the server path.

Checks:
  1. verify_mission_offline.py matches its line in SHA256SUMS.txt, and the copy in
     src/cain_hda2_rsi/ is byte-identical
  2. verify_mission_offline.py MISSION . : 17 checks (frozen HDA-1 sources in cain/,
     RFC-3161 timestamp files, recomputed Stream V2 statistics, the package list)
  3. SHA256SUMS.txt, run from the mission folder (its paths are relative to it)
  4. exact SHA-256 of the two preregistrations and their RFC-3161 files (list
     TIMESTAMP_FILES below, made 18 Dec 2026 from commit 1262e88; each file is unchanged
     since it was first committed). openssl accepts a .tsr with bytes appended after
     the token, so the verifier's own timestamp check alone does not catch that.
     HDA-1 preregistration sha256 9bb37913... is the value cited in
     cain-42-rsi-mission-2026-12-12 (HDA1_COMPUTE_ATTRIBUTION.json).
Exit code 0 only if all pass. Integrity and recorded statistics only: this does not
re-run the experiments. For the frozen HDA-1 record itself see
cainstudio/cain-42-rsi-mission-2026-12-12 (python3 -I VERIFY.py there).
"""
from __future__ import annotations

import hashlib
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MISSION = ROOT / "CAIN42_HDA1_RSI_MISSION_2026-12-11"
VER = MISSION / "CAIN_REPRODUCTION_PACKAGE/verify_mission_offline.py"
SUMS = MISSION / "CAIN_REPRODUCTION_PACKAGE/SHA256SUMS.txt"
TIMESTAMP_FILES = {
    "artifacts/hda/HDA1_PREREGISTRATION.json": "9bb37913dc7330d7c60b8108318cf4308dbf97a66d157bf35478a292a4cf06d6",
    "artifacts/hda/HDA1_PREREGISTRATION.tsr": "3d773e5908029797fd95d652392882b2db227513269ef244bb7594a294695516",
    "CAIN42_HDA1_RSI_MISSION_2026-12-11/CAIN_SECOND_ORDER_RSI_PREREGISTRATION.json": "638b84a8bbd7a9a96cd55e123220950435496299d602b1cf2078d3b910d75744",
    "CAIN42_HDA1_RSI_MISSION_2026-12-11/CAIN_SECOND_ORDER_RSI_PREREGISTRATION.tsq": "d60e99771c6bb5878097b777e4587009188f445c03332d7e34246689f2d58cb7",
    "CAIN42_HDA1_RSI_MISSION_2026-12-11/CAIN_SECOND_ORDER_RSI_PREREGISTRATION.tsr": "885b3677d422ff57b3598e5b141ecf92a3839b21d4151c4db828b7b2c4d4c097",
}
results: list[bool] = []


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def check(name: str, ok: bool, detail: str = "") -> None:
    results.append(ok)
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f": {detail}" if detail else ""), flush=True)


def main() -> int:
    print("PORTABLE VERIFIER — cain42-hda1-stream-v2-rsi-evidence (integrity + recorded statistics; not a re-run)")
    listed = {}
    for l in SUMS.read_text().splitlines():
        if l.strip():
            h, rel = l.split(None, 1)
            listed[rel.lstrip("*").strip()] = h
    check("verifier matches its SHA256SUMS line",
          sha(VER) == listed.get("CAIN_REPRODUCTION_PACKAGE/verify_mission_offline.py"))
    copy = ROOT / "src/cain_hda2_rsi/verify_mission_offline.py"
    check("src/ copy of the verifier is byte-identical", copy.is_file() and sha(copy) == sha(VER))
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    p = subprocess.run([sys.executable, "-I", str(VER), str(MISSION), str(ROOT)], cwd=ROOT,
                       capture_output=True, text=True, timeout=600, env=env)
    out = (p.stdout + p.stderr).strip().splitlines()
    last = out[-1] if out else ""
    check("verify_mission_offline.py MISSION .", p.returncode == 0 and last == "OVERALL: PASS (17/17)",
          f"rc={p.returncode}; {last}")
    for l in out:
        if l.startswith("FAIL"):
            print("    " + l)
    bad, n = [], 0
    for rel, want in listed.items():
        n += 1
        f = MISSION / rel
        if not f.is_file() or sha(f) != want:
            bad.append(rel)
    check("SHA256SUMS.txt (paths relative to the mission folder)", n > 0 and not bad, f"{n} listed, bad={bad}")
    badt = [f for f, h in TIMESTAMP_FILES.items() if not (ROOT / f).is_file() or sha(ROOT / f) != h]
    check("preregistrations and RFC-3161 files match exact hashes", not badt and
          TIMESTAMP_FILES["artifacts/hda/HDA1_PREREGISTRATION.json"].startswith("9bb37913dc7330d7"),
          f"{len(TIMESTAMP_FILES)} files, bad={badt}")
    ok = all(results)
    print(f"OVERALL: {'PASS' if ok else 'FAIL'} ({sum(results)}/{len(results)})")
    print("AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · internal study; "
          "INDEPENDENT SCIENTIFIC REPLICATION OF RSI: NOT OBTAINED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
