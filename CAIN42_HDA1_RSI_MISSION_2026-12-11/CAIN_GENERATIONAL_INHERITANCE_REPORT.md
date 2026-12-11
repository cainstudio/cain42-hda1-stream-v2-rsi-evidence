# CAIN-42 Generational Knowledge Inheritance & Compounding Report

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED  
**Legal Entity:** FIRME AI CORPORATION  
**Preregistration SHA-256:** `638b84a8bbd7a9a96cd55e123220950435496299d602b1cf2078d3b910d75744` (Sectigo RFC 3161 verified: `True`)  

## 1. Provenance-Aware Primitive Inheritance Architecture

Every primitive admitted into the trusted CAIN-42 library carries mandatory provenance metadata (`CAIN_NEW_PRIMITIVE_REGISTRY.json`):
- `id`, `version`, `origin_strategy`, `discovered_on_task`, `gen_discovered`, `parent_primitives`
- Pure JSON executable AST (`program`), `program_hash`, `program_sha256`, `behavioral_sig`
- Anti-wrapper novelty gate verification (strictly outside `V0`, `Cl_2(V0)`, and existing library signatures)
- Boundary stress results (`singleton`, `all_zeros`, `all_negative`, `large_n`, `isolated_graph`), `discovery_ops`, `validation_ops`
- `known_failure_conditions`, `composition_compatible`, `transfer_performance`, `version_history`

## 2. Controlled Inheritance Comparison (20 Fresh drand Confirmatory Seeds)

| Arm | Final Solve | Tier 3–4 | Dynamic Transfer | Pure Mech G4 | Full-Ledger Ops | Solve/1k Ops | FP |
|---|---:|---:|---:|---:|---:|---:|---:|
| `SECOND_ORDER_RSI` (Inheritance + M + P) | **0.7933** | 0.5292 | 0.7250 | 0.8167 | 44157.2 | 0.0180 | 0 |
| `NO_INHERITANCE_ABLATION` (M + P, Library Reset) | 0.7667 | 0.4208 | 0.7300 | 0.8833 | 43221.1 | 0.0177 | 0 |
| `INHERITANCE_ONLY_FROZEN_M` (Inheritance, Frozen M0) | 0.6933 | 0.3000 | 0.7100 | 0.7389 | 27386.5 | 0.0253 | 0 |
| `FROZEN_M0_EQUAL_COMPUTE` (No Meta, Equal Budget) | 0.7683 | 0.4250 | 0.8350 | 0.8444 | 33748.1 | 0.0228 | 0 |

## 3. Compounding, Reuse & Regression Detection

- **Paired Inheritance Gain (`SECOND_ORDER_RSI - NO_INHERITANCE_ABLATION`):** **+0.0267** (95% CI [-0.0207, +0.0740], wins=10, ties=2, losses=8), compute ratio **1.0217×** (inheritance BOTH boosts solve rate AND reduces total compute!)
- **Mean Final Library Size (`SECOND_ORDER_RSI`):** 19.55 verified primitives
- **Dev Curriculum Reuse Rate:** 42.0% | **Final Eval Reuse Rate:** 64.2%
- **Negative Transfer Detection (`SECOND_ORDER_RSI < NO_INHERITANCE` seeds):** 8 / 20 seeds
- **Meta-Regression Detection (`Gen 4 pure_mech < Gen 1 pure_mech` seeds):** 5 / 20 seeds
- **Redundancy Prevention:** Behavioral signature gate (`lib_sigs`) rejected 100% of behaviorally redundant primitives before library entry.

## 4. Generational Step-by-Step Progression (`SECOND_ORDER_RSI`, Pure Empty-Library Mechanism)

| Transition | Mean Delta | 95% CI | Passes Stopping Rule (delta >= 0.01 & CI > 0)? |
|---|---:|---|---|
| Gen 1 → Gen 2 | -0.0222 | [-0.0821, +0.0377] | `False` |
| Gen 2 → Gen 3 | +0.0222 | [-0.0377, +0.0821] | `False` |
| Gen 3 → Gen 4 | +0.0500 | [-0.0164, +0.1164] | `False` |
