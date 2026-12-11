# HDA-1 Final Confirmatory & Forensic Audit Report

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED  
**Legal Entity:** FIRME AI CORPORATION (CAIN-42 AGI–RSI superorganism)  
**Generated (UTC):** `2026-12-11T23:25:33Z`  
**Git HEAD:** `dc823b16d756cafc8ab3cb05fb1ca7b3fac17776`  

## 1. Execution Integrity & Contamination Audit

We audited the frozen HDA-1 study (`artifacts/hda/`) without modifying a single byte of any frozen file:

- **Frozen Preregistration SHA-256:** `9bb37913dc7330d7c60b8108318cf4308dbf97a66d157bf35478a292a4cf06d6` (frozen `2026-12-11T20:57:42Z`)
- **RFC 3161 Timestamp:** Verified OK via `https://timestamp.sectigo.com`
- **Frozen Source File Integrity:** `True` (all 8 hashed files match byte-for-byte)
- **Standalone Offline Verifier (`cain/hda/verify_hda1_offline.py`):** Exit code `0` (PASS, 0 failures)
- **Confirmatory Execution Completeness:** `600/600` `(arm, seed)` rows present; wall time `570.0s`; **NOT interrupted**
- **Interrupted Development Artifact Disclosed:** `artifacts/hda/dev/grid.log (0 bytes: 768-procedure dev grid stopped early to free host CPU; explicitly disclosed in HDA1_PREREGISTRATION.json before freeze; did not contaminate confirmatory run)`
- **Deviation D1 (`artifacts/hda/HDA1_DEVIATIONS.json`):** `confirm.py` computed `ops_ratio` from `eval_ops_total` (1.677× / 1.696×) rather than `full_ops` (1.878× / 1.865×); `verify_hda1_offline.py` enforces the preregistered full-ledger rule and passes under both (well below the 3.0× cap).

## 2. Frozen HDA-1 Confirmatory Results (60 Fresh drand Seeds: 30 Salt A + 30 Salt B, MULT=6)

| Metric | Salt A (drand #6719720, n=30) | Salt B (drand #6719721, n=30) |
|---|---|---|
| `HUMAN` solve rate | 0.8211 | 0.8322 |
| `AI_BF` solve rate | 0.8844 | 0.8833 |
| `AI_SG` solve rate | **0.8967** | **0.8911** |
| Paired diff `AI_SG - HUMAN` | **+0.0756** (95% CI [+0.0634, +0.0878]) | **+0.0589** (95% CI [+0.0459, +0.0718]) |
| Full-ledger `full_ops` (`HUMAN` vs `AI_SG`) | 21608.0 vs 40579.9 (**1.878×**) | 22104.8 vs 41219.5 (**1.865×**) |
| Efficiency (solve / 1k full ops) | 0.0380 vs 0.0221 | 0.0376 vs 0.0216 |
| Unseen `dynamic` transfer (`HUMAN` vs `AI_SG`) | 0.7400 vs 0.8700 | 0.7467 vs 0.8933 |
| False positives | 0 | 0 |

**Frozen Preregistered Verdict:** `AI_DESIGN_BEATS_HUMAN_DESIGN` (exceeds +0.05 SESOI on both drand salts with CI > 0, full_ops ratio ≤ 3.0×, 0 FP).

## 3. Reconciliation with Preliminary +0.043 Finding & Independent 20-Fresh-Seed Audit

To directly reconcile the preliminary finding (`0.856 vs 0.813 = +0.043`, ~11% overhead) with the frozen `MULT=6` confirmation, we executed an independent 20-fresh-seed confirmation (`cain42|phase1_20seed_confirm_v1`, offset 510000) across BOTH `MULT=3` and `MULT=6` plus `HUMAN_4X (MULT=12)`:

| Arm (20 Fresh Seeds) | Solve Rate | Transfer | Full-Ledger Ops | Solve / 1k Ops | FP |
|---|---|---|---|---|---|
| `HUMAN_M3` | 0.8217 | 0.7350 | 22327.2 | 0.0368 | 0 |
| `AI_BF_M3` | 0.8450 | 0.8350 | 26459.1 | 0.0319 | 0 |
| `AI_SG_M3` | 0.8533 | 0.7850 | 29902.7 | 0.0285 | 0 |
| `HUMAN_M6` | 0.8217 | 0.7350 | 22378.8 | 0.0367 | 0 |
| `AI_BF_M6` | 0.8867 | 0.8750 | 29329.7 | 0.0302 | 0 |
| `AI_SG_M6` | **0.9000** | **0.8750** | 41095.8 | 0.0219 | 0 |
| `HUMAN_M12_4X` | 0.8217 | 0.7350 | 22378.8 | 0.0367 | 0 |
| `DEFAULT_M6` | 0.7800 | 0.6300 | 96288.6 | 0.0081 | 0 |

- **At `MULT=3` (honest sub-SESOI finding):** `AI_SG_M3 - HUMAN_M3 = +0.0317` (95% CI [0.00933, 0.054003], ops ratio `1.3393×`) — **below** the +0.05 SESOI!
- **At `MULT=6` (replicates frozen HDA-1):** `AI_SG_M6 - HUMAN_M6 = +0.0783` (95% CI [0.0606, 0.096066], ops ratio `1.8364×`) — **exceeds** +0.05 SESOI, **but** spends ~1.84× actual compute (lower efficiency per 1k ops than HUMAN).
- **`HUMAN` at 4× budget (`HUMAN_M12_4X`):** `diff = +0.0000` — confirms HUMAN is **stream-exhausted (500-cap / 280 two-stage cap), NOT budget-bound**.

## 4. Phase 2 Human Component Forensics Summary (Full 2^4 = 16 Factorial)

Exact Shapley attribution across all 16 cells (`HDA1_COMPONENT_ABLATIONS.json`):

| Human Component | Shapley Solve Attribution | Shapley Full-Ops Attribution | Forensic Diagnosis |
|---|---|---|---|
| **Fail-fast screening (`F`)** | **+0.1063** | **-33570.2** | Dominant lever (~3.1× compute cut + major solve gain) |
| **Diagnostic prior (`P`)** | **+0.0396** | **-11664.9** | Second real lever; interacts positively with `F` |
| **Engine `dedup_semantics` (`D`)** | +0.0000 | +0.0 | Inert syntactic AST hash when `use_lifted_schemas=False` |
| **Adversarial screen first (`A`)** | +0.0000 | -9.1 | Reorders post-train validation only; ~9 ops/seed |

**AI-discovered replacement (`HUMAN_TRUE_SEM_DEDUP`):** Canonicalizing dead `init` in `if_pos_idx` skips **3964.4** duplicates/seed and saves **-1503.4 full ops (0.9327×)** with 0.0000 solve loss.

**Note:** HDA-1 alone is **not** evidence of RSI (static AI-designed procedure; see Phase 5 for Stream V2 beating HUMAN at **0.67×** compute, and Phase 7 for the preregistered second-order RSI test).
