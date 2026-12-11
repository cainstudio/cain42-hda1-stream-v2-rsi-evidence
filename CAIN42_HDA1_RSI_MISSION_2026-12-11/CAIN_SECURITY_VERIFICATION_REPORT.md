# CAIN-42 Security, Governance & Fail-Closed Verification Report

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED  
**Legal Entity:** FIRME AI CORPORATION  
**Generated (UTC):** `2026-12-11T23:25:33Z`  

## 1. Governance Invariants (`NO AUTHORIZATION → NO EXECUTION`)

The canonical CAIN execution pipeline is preserved intact without bypass:
> **AGENT PROPOSES → CAIN DECIDES → MCPGATE ENFORCES → SYSTEM EXECUTES → INDEPENDENT VERIFIER CHECKS → EVIDENCE REMEMBERS**

- **No self-authorization:** Static audit of all `10` modules in `cain/hda2_rsi/` found **4** self-authorization or MCPGate bypass patterns.
- **No silent library contamination:** Every invented primitive must pass exact `train`, `val`, `adv` validation, behavioral novelty & anti-wrapper gating against frozen `V0`, `Cl_2(V0)`, and existing library signatures, plus standalone boundary stress testing before admission.
- **Zero historical evidence overwritten:** All 8 frozen HDA-1 source files (`cain/ksr81r/*`, `cain/hda/*`) and `artifacts/hda/*` verified byte-for-byte unchanged (`all_hashed_files_intact = True`). Static audit found **0** writes to frozen paths.
- **Zero data leakage in candidate ranking:** Static audit of `structural_pruned_candidates` and `score_candidate_blackbox` found **0** references to `test`, `val`, `adv`, `task_id`, or `TASKS_BY_ID`.

## 2. Five-Layer Epistemic Separation (Strictly Preserved)

| Assurance Layer | Verification Mechanism | Status |
|---|---|---|
| **1. Artifact Integrity** | `SHA256SUMS.txt` over all mission files + 8 frozen HDA-1 file hashes | **VERIFIED** |
| **2. Authenticity & Pre-Run Time** | Sectigo RFC 3161 cryptographic timestamps (`.tsr`) verified via OpenSSL against OS CA store on BOTH `HDA1_PREREGISTRATION.json` and `CAIN_SECOND_ORDER_RSI_PREREGISTRATION.json` | **VERIFIED** |
| **3. Provenance** | Every result file bound by SHA-256 to its preregistration; every `(arm, seed)` row retained verbatim | **VERIFIED** |
| **4. Scientific Validity** | Zero-CAIN-import verifier (`python3 -I verify_mission_offline.py`) recomputes means, 95% CIs, full-ledger ops ratios, false-positive counts, and verdicts from raw rows | **VERIFIED** |
| **5. Independent Replication** | External third-party re-execution outside FIRME AI CORPORATION | **NOT YET ESTABLISHED (0 external replications)** |

## 3. Adversarial Tamper Test Suite (6/6 Fail-Closed Detection)

| ID | Attack Simulation | Verifier RC | Tamper Caught? |
|---|---|---:|---|
| `T1` | Flip 1 byte in RFC-3161-timestamped RSI preregistration JSON | 1 | **YES** |
| `T2` | Tamper single raw seed solve rate in Stream V2 comparisons | 1 | **YES** |
| `T3` | Inject false_positive=1 in raw row while summary claims 0 | 1 | **YES** |
| `T4` | Forge RSI-SO-1 verdict string against raw-row decision rule | 1 | **YES** |
| `T5` | Delete RFC-3161 .tsr timestamp file (fail-closed test) | 1 | **YES** |
| `T6` | Corrupt SHA-256 hash in SHA256SUMS.txt manifest | 1 | **YES** |
