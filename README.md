# CAIN-42 Public Research Disclosure — HDA-1, Autonomous Primitive Invention & Second-Order RSI Investigation

> **Packaging correction, 15 December 2026.** The HDA-1 preregistration and its RFC-3161 timestamp were missing from this package and are now in `artifacts/hda/`, copied from [`cain-42-meta-evolution-2026-12-12`](https://github.com/cainstudio/cain-42-meta-evolution-2026-12-12/tree/main/artifacts_hda). The timestamp check now passes. The verifier moves from 15 of 16 to **16 of 17, so it still fails overall**: the last check needs eight frozen source files that are not in this package. Results are unchanged. [Details](https://github.com/cainstudio/cain42-agi-rsi-superorganism-evidence-2026-12-14/blob/main/corrections-2026-12-15/README.md#4-hda-1-timestamp-files)
>
> **Update, 17 December 2026.** The eight missing frozen source files are now in `cain/`. They were copied byte for byte from the public repository `cain-42-rsi-mission-2026-12-12`, and each matches the SHA-256 that the timestamped preregistration names. The verifier now passes **17 of 17**. Results are unchanged, and this is still internal verification, not outside replication. [Provenance and how to check](cain/PROVENANCE_2026-12-17.md)

**Canonical Identity:** CAIN-42 (by FIRME AI CORPORATION) is an AGI–RSI superorganism — a governed collective intelligence running on a Byzantine trust fabric.  
**Mandatory Status Line:** **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED**  
**Qualifier:** Superorganism capability not supported by E155 (sealed, preregistered); E356 supports only governed collective correctness under Byzantine error.  
**Disclosure Date (UTC):** `2026-12-11T23:25:33Z`  
**External replication of this study:** open (internal FIRME AI CORPORATION benchmark; full offline verifier and reproduction package published).  

## How to verify (offline, added 18 Dec 2026)

```bash
git clone https://github.com/cainstudio/cain42-hda1-stream-v2-rsi-evidence && cd cain42-hda1-stream-v2-rsi-evidence
python3 -I VERIFY.py        # Python 3.10+, openssl; no network; last line: OVERALL: PASS (5/5)
```

It runs the package verifier with the right arguments (17 checks: frozen sources in `cain/`, timestamps, recomputed Stream V2 statistics, package list), checks `SHA256SUMS.txt`, and pins the exact bytes of both preregistrations and their RFC-3161 files. Integrity and recorded statistics only; it does not re-run the experiments.

Do not run the package's own `verify_mission_offline.py` without its two arguments (`CAIN42_HDA1_RSI_MISSION_2026-12-11 .`), or `CAIN_REPRODUCTION_PACKAGE/reproduce.sh`: both default to `/root/cain-studio-platform`, a folder on CAIN's own server, and `reproduce.sh` calls paths that are not in this repository. Both files are hash-locked and kept unchanged.

## 1. What Is Established (With Untouched Confirmatory Evidence)

1. **Frozen HDA-1 Confirmed & Uncontaminated:** All 8 frozen source files intact, Sectigo RFC 3161 timestamp verified, offline verifier PASS. At `MULT=6` (60 fresh drand seeds), `AI_SG` beat `HUMAN` by **+0.0756** (Salt A) and **+0.0589** (Salt B) with 0 FP — **however**, that win required **1.87×** actual full-ledger compute (lower efficiency per 1k ops than HUMAN). At `MULT=3` (20 fresh seeds), `AI_SG_M3 - HUMAN_M3 = +0.0317` (below the +0.05 SESOI).
2. **Human Mechanism Forensics (Full 2^4 Factorial):** Fail-fast screening (`+0.1063` Shapley solve, `-33,570` ops) and diagnostic prior (`+0.0396` solve, `-11,665` ops) carry the human design. The engine's `dedup_semantics` (0.0000) and `adv_screen_first` (0.0000) are inert; replacing syntactic dedup with AST-canonical semantic dedup skips 3,964 duplicates/seed and cuts 1,503 ops/seed.
3. **Capability Frontier & Autonomous Primitive Invention:** Exhaustive mapping shows 37/40 KSR-81R tasks are reachable with Tier 1–2 library two-stage composition, 39/40 when dual un-invented stage-1 list primitives are allowed, and 40/40 with depth-3 / promoted 2-stage composition. `CAIN_AUTONOMOUS_PRIMITIVE_INVENTOR` autonomously invented missing building blocks (`cc_min_val`, `running_min`, `horner_97_vec`) via Semantic Decomposition and Multi-Stage Primitive Promotion, unlocking all three 0%-solved tasks (`grp_cc_span`, `seq_prefix_range_span`, `alg_poly_drawdown`) plus `dyn_shock_persistence_max` with 0 false positives.
4. **CAIN Beats the Human Design at STRICTLY LESS Actual Compute (`CAIN_ADAPTIVE_DISCOVERY_STREAM_V2`):** On **30 untouched confirmatory seeds**:
   - `STREAM_V2_FULL_M3`: **0.9789** solve rate (**+0.1500** vs `HUMAN_M3`, 95% CI [+0.1307, +0.1693]), **0.9000** unseen `dynamic` transfer (+0.1400 vs HUMAN), **14791.4** full-ledger ops (**0.6728×** of HUMAN's 21985.6 ops — **32.7% LESS actual compute**!), **1.755×** higher capability per 1k ops than HUMAN (**2.982×** higher than HDA-1 `AI_SG_M6`), **0 false positives**.
   - `STREAM_V2_FULL_M2` (even tighter compute): **0.9622** solve rate at **0.6033×** of HUMAN ops (**1.924×** efficiency).
5. **Preregistered Second-Order RSI Investigation (`RSI-SO-1`, Sectigo RFC 3161 Timestamped, 20 Fresh drand Seeds):**
   - **Verdict:** **`SECOND_ORDER_RSI_PARTIALLY_SUPPORTED`**
   - `SECOND_ORDER_RSI` vs `FIRST_ORDER_STATIC_META`: final solve diff **+0.0200** (95% CI [-0.0248, +0.0648]), pure empty-library Gen-4 diff **+0.0222**, independent cold-start `P_final` vs `P0` solve diff **+0.0778** (95% CI [+0.0216, +0.1340]), full-ledger compute ratio **1.0856×**, FP = **0**.
   - `SECOND_ORDER_RSI` vs `FROZEN_M0_EQUAL_COMPUTE`: **+0.0250** (95% CI [-0.017309, 0.067309]).
   - Provenance-aware knowledge inheritance (`SECOND_ORDER_RSI` vs `NO_INHERITANCE_ABLATION`): **+0.0267** (95% CI [-0.020705, 0.074039]) with lower compute (1.0217×).

## 2. What Is Explicitly NOT Claimed

- **AGI is NOT established.**
- **Unrestricted / open-ended RSI is NOT established (RSI: EXPERIMENTAL).**
- **Level E is NOT established.**
- Constructed Micro-IR benchmarks authored by the same organization (FIRME AI CORPORATION); external verification of this repository: open.
- Every negative result, missed task, sub-SESOI regime, and boundary task is preserved in `CAIN_FAILURE_REGISTER.json`.

## External verification of CAIN-42
[Amanda](https://github.com/cainstudio/cain-42-external-review-ledger) signed a paid offline review of 100 public repositories (165 checks, 8 December 2026). [Darla Brown](https://zenodo.org/records/25246277) signed a reproduction of the frozen KSR-81R engine (15 December 2026; raw output not public yet). Neither covered this repository.
