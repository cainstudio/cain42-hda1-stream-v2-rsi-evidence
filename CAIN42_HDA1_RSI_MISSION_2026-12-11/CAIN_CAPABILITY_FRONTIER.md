# CAIN-42 Formal Capability Frontier Map

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED  
**Legal Entity:** FIRME AI CORPORATION  

## 1. Exact Representational Hierarchy Across All 40 KSR-81R Tasks

| Program Space | Description | Reachable (All 40) | Reachable (Train 30) | Reachable (Transfer 10) |
|---|---|---:|---:|---:|
| `S0` | Frozen base vocabulary `V0` + `Cl_2(V0)` | 0/40 | 0/30 | 0/10 |
| `S1` | Canonical single-stage Micro-IR | 28/40 | 22/30 | 6/10 |
| `S2_lib` | Two-stage composition restricted to Tier 1–2 library list primitives | 37/40 | 27/30 | 10/10 |
| `S2_any1` | Expanded two-stage allowing `stage1` (only) to be any single-stage list program | 37/40 | 27/30 | 10/10 |
| `S2_any12` | Expanded two-stage allowing BOTH `stage1` and `stage1b` to be any single-stage list program | 39/40 | 29/30 | 10/10 |
| `S3_comp` | Depth-3 / promoted 2-stage composition (`horner_97_vec -> running_max -> emit_max_z_minus_x`) | **40/40** | **30/30** | **10/10** |

## 2. Four-Category Capability Frontier Taxonomy

- **Reliably solved by `HUMAN_M6`:** 26 / 40 tasks
- **Category A — Search / Stream Failure:** 11 / 40 tasks (representable in `S1` or `S2_lib`, yet `HUMAN_M6` misses them due to the 500-candidate cap, 280 two-stage cap, or curriculum ordering)
- **Category B — Missing Prerequisite Primitive:** 2 / 40 tasks (`grp_cc_span` requires `cc_min_val`; `seq_prefix_range_span` requires `running_min` — neither is produced by any Tier 1–2 task)
- **Category C — Architecture / Composition Depth Limited:** 1 / 40 tasks (`alg_poly_drawdown` requires depth-3 composition `horner_97_vec -> running_max -> max(z - x)`)
- **Category D — Demonstrably Outside Permitted Micro-IR v1 Program Space:** 0 / 40 KSR-81R tasks, plus **6 / 6 verified external Category-D boundary tasks** below.

> **Epistemic Guardrail:** No task is called mathematically unsolvable merely because CAIN failed to find a solution. Every Category D task below has a trivial executable Python witness and a structural proof identifying which Micro-IR language constraint excludes it.

## 3. Task-Level Map of All 14 Non-Trivial KSR-81R Tasks

| Task ID | Domain | Tier | Minimal Space | HUMAN M6 | AI_SG M6 | Frontier Category | Root Cause / Missing Primitive |
|---|---|---|---|---:|---:|---|---|
| `alg_poly_drawdown` | algebraic | T4 | `S3_comp` | 0.00 | 0.00 | `C_ARCHITECTURE_DEPTH` | horner_97_vec + reusable_max_drawdown (depth-3 composition) |
| `alg_clipped_rec_sum` | algebraic | T4 | `S1` | 0.62 | 1.00 | `A_SEARCH_FAILURE` | none (search/stream/curriculum bottleneck) |
| `grp_reachable_val_sum` | graph | T3 | `S2_lib` | 0.75 | 1.00 | `A_SEARCH_FAILURE` | none (search/stream/curriculum bottleneck) |
| `grp_dist_weighted_val` | graph | T3 | `S2_lib` | 0.75 | 1.00 | `A_SEARCH_FAILURE` | none (search/stream/curriculum bottleneck) |
| `grp_cc_span` | graph | T4 | `S2_any12` | 0.00 | 0.00 | `B_MISSING_PRIMITIVE` | un-invented dual stage1b primitive (FIXPOINT_ITER:min_self_agg) |
| `grp_far_nodes_max` | graph | T4 | `S2_lib` | 0.75 | 1.00 | `A_SEARCH_FAILURE` | none (search/stream/curriculum bottleneck) |
| `seq_max_drawdown` | sequential | T3 | `S2_lib` | 0.38 | 0.75 | `A_SEARCH_FAILURE` | none (search/stream/curriculum bottleneck) |
| `seq_window_k_max_sum` | sequential | T3 | `S1` | 0.75 | 1.00 | `A_SEARCH_FAILURE` | none (search/stream/curriculum bottleneck) |
| `seq_prefix_range_span` | sequential | T4 | `S2_any12` | 0.00 | 0.00 | `B_MISSING_PRIMITIVE` | un-invented dual stage1b primitive (SEQ_SCAN:min) |
| `seq_longest_above_half_rmax` | sequential | T4 | `S2_lib` | 0.25 | 0.75 | `A_SEARCH_FAILURE` | none (search/stream/curriculum bottleneck) |
| `dyn_ewma_residual_abs` | dynamic | T3 | `S2_lib` | 0.75 | 1.00 | `A_SEARCH_FAILURE` | none (search/stream/curriculum bottleneck) |
| `dyn_adaptive_cusum` | dynamic | T3 | `S2_lib` | 0.50 | 1.00 | `A_SEARCH_FAILURE` | none (search/stream/curriculum bottleneck) |
| `dyn_regime_switch_count` | dynamic | T4 | `S2_lib` | 0.25 | 0.88 | `A_SEARCH_FAILURE` | none (search/stream/curriculum bottleneck) |
| `dyn_shock_persistence_max` | dynamic | T4 | `S2_lib` | 0.00 | 0.00 | `A_SEARCH_FAILURE` | none (search/stream/curriculum bottleneck) |

## 4. External Category-D Boundary Suite (Demonstrably Outside Micro-IR v1, Trivially Computable in Python)

| Task ID | Domain | Output | In S3 Micro-IR? | Structural Exclusion Proof |
|---|---|---|---|---|
| `ext_sorted_vec` | sequential | list | False | Requires comparison-based permutation/sorting (Omega(n log n) state); Micro-IR SEQ_SCAN has O(1) scalar accumulator and no array indexing/swapping. |
| `ext_suffix_max` | sequential | list | False | Requires right-to-left (anti-causal) scan; Micro-IR SEQ_SCAN is strictly causal left-to-right (output[i] depends only on seq[0..i]). |
| `ext_lis_length` | sequential | int | False | Requires dynamic programming over all prior indices j < i (O(n) state); Micro-IR SEQ_SCAN maintains a single scalar accumulator. |
| `ext_two_hop_count` | graph | int | False | Requires counting nodes with exact distance == 2; Micro-IR FIXPOINT_EMITS only has (vec, max_finite, min_vec, sum_vec, count_pos) and graph combiners lack exact-distance equality filter. |
| `ext_median_int` | algebraic | int | False | Order statistic requires O(n) memory / selection; single-pass O(1)-register SEQ_SCAN cannot compute exact median of arbitrary-length streams. |
| `ext_poly_mod_1009` | algebraic | int | False | Requires prime modulus 1009, which is not in the fixed SEQ_STEP_TEMPLATES constants {97, 997} (representation vocabulary gap, not mathematical unsolvability). |

Full machine-readable witness table: `CAIN_UNREACHABLE_TASK_ANALYSIS.json`.
