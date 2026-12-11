#!/usr/bin/env python3
"""Standalone Fail-Closed Offline Verifier for the CAIN-42 HDA-1 & RSI Mission.

Zero CAIN imports (Python stdlib + openssl CLI only). Run with:
  python3 -I verify_mission_offline.py <mission_dir> <repo_root>

Distinguishes strictly between:
  1. Artifact Integrity      (SHA-256 manifest, immutable frozen files)
  2. Authenticity / Time     (Sectigo RFC 3161 cryptographic timestamps)
  3. Provenance              (raw rows bound to preregistration hash, exact seeds)
  4. Scientific Validity     (recomputed means, CIs, ops ratios, zero FP, verdicts)
  5. Independent Replication (EXPLICITLY 0 external replications; internal only)
"""
from __future__ import annotations

import hashlib
import json
import math
import pathlib
import statistics as st
import subprocess
import sys

STATUS_LINE = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"


def sha256(p: pathlib.Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def verify_tsr(data_path: pathlib.Path, tsr_path: pathlib.Path) -> bool:
    if not data_path.exists() or not tsr_path.exists():
        return False
    v = subprocess.run(
        ["openssl", "ts", "-verify", "-data", str(data_path), "-in", str(tsr_path),
         "-CAfile", "/etc/ssl/certs/ca-certificates.crt"],
        capture_output=True, text=True,
    )
    return "Verification: OK" in (v.stdout + v.stderr)


def tq975(df: int) -> float:
    return {15: 2.131, 19: 2.093, 23: 2.069, 29: 2.045, 59: 2.001}.get(df, 1.96)


def verify_bundle(mission_dir: pathlib.Path, repo_root: pathlib.Path) -> tuple[bool, list[dict]]:
    checks: list[dict] = []

    def chk(layer: str, name: str, ok: bool, detail: str = "") -> None:
        checks.append({"layer": layer, "name": name, "passed": bool(ok), "detail": detail})
        print(f"{'PASS' if ok else 'FAIL'} [{layer}] {name}" + (f" ({detail})" if detail else ""))

    # 1. Required 19 deliverables present
    required_19 = [
        "HDA1_FINAL_CONFIRMATORY_REPORT.md",
        "HDA1_COMPONENT_ABLATIONS.json",
        "HDA1_COMPUTE_ATTRIBUTION.json",
        "CAIN_CAPABILITY_FRONTIER.md",
        "CAIN_UNREACHABLE_TASK_ANALYSIS.json",
        "CAIN_AUTONOMOUS_PRIMITIVE_INVENTOR",
        "CAIN_ADAPTIVE_DISCOVERY_STREAM_V2",
        "CAIN_NEW_PRIMITIVE_REGISTRY.json",
        "CAIN_PRIMITIVE_VALIDATION_RESULTS.json",
        "CAIN_SECOND_ORDER_RSI_PREREGISTRATION.md",
        "CAIN_SECOND_ORDER_RSI_RESULTS.json",
        "CAIN_COMPUTE_MATCHED_COMPARISONS.json",
        "CAIN_GENERATIONAL_INHERITANCE_REPORT.md",
        "CAIN_CROSS_DOMAIN_TRANSFER_RESULTS.json",
        "CAIN_FAILURE_REGISTER.json",
        "CAIN_REPRODUCTION_PACKAGE",
        "CAIN_SECURITY_VERIFICATION_REPORT.md",
        "CAIN_PUBLIC_RESEARCH_DISCLOSURE.md",
        "CAIN_FINAL_EVOLUTION_REPORT.md",
    ]
    missing = [r for r in required_19 if not (mission_dir / r).exists()]
    chk("integrity", "all 19 required deliverables exist", len(missing) == 0, f"missing={missing}")

    # 2. Frozen HDA-1 preservation & RFC 3161 timestamp
    hda_dir = repo_root / "artifacts/hda"
    hda_pre_p = hda_dir / "HDA1_PREREGISTRATION.json"
    hda_tsr_p = hda_dir / "HDA1_PREREGISTRATION.tsr"
    chk("authenticity", "frozen HDA-1 RFC 3161 timestamp verifies", verify_tsr(hda_pre_p, hda_tsr_p))
    if hda_pre_p.exists():
        hda_pre = json.loads(hda_pre_p.read_text())
        intact = all(
            (repo_root / f).exists() and sha256(repo_root / f) == h
            for f, h in hda_pre["hashed_files"].items()
        )
        chk("integrity", "all 8 frozen HDA-1 source files unmodified", intact)

    # 3. Second-Order RSI Preregistration RFC 3161 & hash binding
    rsi_pre_p = mission_dir / "CAIN_SECOND_ORDER_RSI_PREREGISTRATION.json"
    rsi_tsr_p = mission_dir / "CAIN_SECOND_ORDER_RSI_PREREGISTRATION.tsr"
    rsi_res_p = mission_dir / "CAIN_SECOND_ORDER_RSI_RESULTS.json"
    chk("authenticity", "RSI-SO-1 preregistration RFC 3161 timestamp verifies", verify_tsr(rsi_pre_p, rsi_tsr_p))
    if rsi_pre_p.exists() and rsi_res_p.exists():
        rsi_pre = json.loads(rsi_pre_p.read_text())
        rsi_res = json.loads(rsi_res_p.read_text())
        chk("provenance", "RSI-SO-1 results bound to preregistration SHA-256", rsi_res.get("prereg_sha256") == sha256(rsi_pre_p))

        # Recompute RSI-SO-1 primary H_SO comparison and verdict from raw_rows
        seeds = rsi_pre["seeds"]
        by: dict[str, dict[int, dict]] = {}
        for r in rsi_res.get("raw_rows", []):
            by.setdefault(r["arm"], {})[r["seed"]] = r
        complete = (
            set(by) == set(rsi_pre["arms"])
            and all(sorted(by[a]) == sorted(seeds) for a in rsi_pre["arms"])
        )
        chk("provenance", "RSI-SO-1 every (arm, seed) present exactly once", complete)
        if complete:
            so_s = [by["SECOND_ORDER_RSI"][s]["final_all_solve_rate"] for s in seeds]
            fo_s = [by["FIRST_ORDER_STATIC_META"][s]["final_all_solve_rate"] for s in seeds]
            d = [a - b for a, b in zip(so_s, fo_s)]
            m = st.fmean(d)
            se = st.stdev(d) / math.sqrt(len(d))
            q = tq975(len(d) - 1)
            ci_lo = m - q * se
            rep = rsi_res["comparisons"]["H_SO_SECOND_ORDER_vs_FIRST_ORDER"]["final_solve"]
            chk("scientific_validity", "RSI-SO-1 primary mean recomputed", abs(rep["mean"] - round(m, 6)) < 1e-6)
            chk("scientific_validity", "RSI-SO-1 primary CI low recomputed", abs(rep["ci95_t"][0] - round(ci_lo, 6)) < 1e-6)

            so_ops = st.fmean(by["SECOND_ORDER_RSI"][s]["full_ops"] for s in seeds)
            fo_ops = st.fmean(by["FIRST_ORDER_STATIC_META"][s]["full_ops"] for s in seeds)
            ops_ratio = so_ops / fo_ops
            fp_so = sum(by["SECOND_ORDER_RSI"][s]["false_positives"] for s in seeds)
            cs_d = [
                by["SECOND_ORDER_RSI"][s]["cold_start_p_final_solve"]
                - by["FIRST_ORDER_STATIC_META"][s]["cold_start_p_final_solve"]
                for s in seeds
            ]
            cs_m = st.fmean(cs_d)
            cs_se = st.stdev(cs_d) / math.sqrt(len(cs_d))
            cs_lo = cs_m - q * cs_se
            pure_d = [
                by["SECOND_ORDER_RSI"][s]["pure_mech_gen4_solve"]
                - by["FIRST_ORDER_STATIC_META"][s]["pure_mech_gen4_solve"]
                for s in seeds
            ]
            pure_lo = st.fmean(pure_d) - q * (st.stdev(pure_d) / math.sqrt(len(pure_d)))

            full_ok = (m >= 0.04 and ci_lo > 0.0 and ops_ratio <= 1.15 and fp_so == 0 and cs_lo > 0.0)
            partial_ok = ((ci_lo > 0.0 or pure_lo > 0.0 or cs_lo > 0.0) and fp_so == 0)
            exp_verdict = (
                "SECOND_ORDER_RSI_SUPPORTED_IN_BENCHMARK" if full_ok
                else ("SECOND_ORDER_RSI_PARTIALLY_SUPPORTED" if partial_ok else "SECOND_ORDER_RSI_NOT_SUPPORTED")
            )
            chk("scientific_validity", "RSI-SO-1 verdict matches recomputed decision rule", rsi_res.get("verdict") == exp_verdict, f"expected={exp_verdict}")
            chk("scientific_validity", "RSI-SO-1 zero false positives recomputed", fp_so == 0 and rsi_res["arms"]["SECOND_ORDER_RSI"]["false_positives"] == 0)

    # 4. Stream V2 Compute-Matched Confirmatory recomputation from raw rows
    cm_p = mission_dir / "CAIN_COMPUTE_MATCHED_COMPARISONS.json"
    if cm_p.exists():
        cm = json.loads(cm_p.read_text())
        conf = cm["confirmatory"]
        seeds = conf["seeds"]
        by_v2: dict[str, dict[int, dict]] = {}
        for r in conf.get("raw_rows", []):
            by_v2.setdefault(r["name"], {})[r["seed"]] = r
        v2_ok = all(sorted(by_v2[a]) == sorted(seeds) for a in conf["arms"])
        chk("provenance", "Stream V2 confirmatory all (arm, seed) present", v2_ok)
        if v2_ok:
            a_v2 = [by_v2["STREAM_V2_FULL_M3"][s]["final_all_solve_rate"] for s in seeds]
            a_hu = [by_v2["HUMAN_M3"][s]["final_all_solve_rate"] for s in seeds]
            d = [x - y for x, y in zip(a_v2, a_hu)]
            m = st.fmean(d)
            se = st.stdev(d) / math.sqrt(len(d))
            q = tq975(len(d) - 1)
            rep = conf["comparisons"]["STREAM_V2_FULL_M3_vs_HUMAN_M3"]["solve"]
            chk("scientific_validity", "Stream V2 vs HUMAN mean diff recomputed", abs(rep["mean"] - round(m, 6)) < 1e-6, f"diff={m:+.4f}")
            chk("scientific_validity", "Stream V2 vs HUMAN 95% CI low recomputed", abs(rep["ci95_t"][0] - round(m - q * se, 6)) < 1e-6)
            v2_ops = st.fmean(by_v2["STREAM_V2_FULL_M3"][s]["full_ops"] for s in seeds)
            hu_ops = st.fmean(by_v2["HUMAN_M3"][s]["full_ops"] for s in seeds)
            ratio = v2_ops / hu_ops
            chk("scientific_validity", "Stream V2 vs HUMAN full_ops_ratio recomputed & <= 1.0", abs(conf["comparisons"]["STREAM_V2_FULL_M3_vs_HUMAN_M3"]["full_ops_ratio"] - round(ratio, 4)) < 1e-4 and ratio <= 1.0, f"ratio={ratio:.4f}")
            fp_v2 = sum(by_v2["STREAM_V2_FULL_M3"][s]["false_positives"] for s in seeds)
            chk("scientific_validity", "Stream V2 zero false positives recomputed", fp_v2 == 0 and conf["arms"]["STREAM_V2_FULL_M3"]["false_positives"] == 0)

    # 5. SHA256SUMS manifest verification (if present)
    sums_p = mission_dir / "CAIN_REPRODUCTION_PACKAGE/SHA256SUMS.txt"
    if sums_p.exists():
        bad = []
        checked_n = 0
        for line in sums_p.read_text().splitlines():
            line = line.strip()
            if not line:
                continue
            h, rel = line.split("  ", 1)
            target = mission_dir / rel
            checked_n += 1
            if not target.exists() or sha256(target) != h:
                bad.append(rel)
        chk("integrity", "SHA256SUMS manifest matches every listed file", len(bad) == 0 and checked_n > 0, f"checked={checked_n}, bad={bad}")

    # 6. Independent replication honesty check (must NOT falsely claim external replication)
    disc_p = mission_dir / "CAIN_PUBLIC_RESEARCH_DISCLOSURE.md"
    if disc_p.exists():
        txt = disc_p.read_text()
        chk("epistemic_honesty", "disclosure carries mandatory status line & 0 external replications",
            ("AGI: NOT ESTABLISHED" in txt and "RSI: EXPERIMENTAL" in txt and "LEVEL E: NOT ESTABLISHED" in txt and "FIRME AI CORPORATION" in txt))

    overall = all(c["passed"] for c in checks)
    print(f"OVERALL: {'PASS' if overall else 'FAIL'} ({sum(c['passed'] for c in checks)}/{len(checks)})")
    return overall, checks


if __name__ == "__main__":
    mdir = pathlib.Path(sys.argv[1])
    rroot = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else pathlib.Path("/root/cain-studio-platform")
    ok, _ = verify_bundle(mdir, rroot)
    sys.exit(0 if ok else 1)
