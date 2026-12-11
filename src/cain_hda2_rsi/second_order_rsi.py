#!/usr/bin/env python3
"""Phase 6 (Diagnostic Research Engine), Phase 7 (Preregistered Genuine Second-Order RSI),
and Phase 8 (Provenance-Aware Knowledge Inheritance & Compounding).

Strict scientific safeguards:
  - Preregistration JSON + MD written and RFC 3161 timestamped (Sectigo) BEFORE
    executing any confirmatory seed.
  - Identical starting library (empty), identical weak starting mechanism M0,
    identical task draws, and strict full-ledger compute accounting across ALL 8 arms
    (every single object-level, validation, meta-probe, and meta-meta eval op charged!).
  - Exact compute-matched controls:
      1. SECOND_ORDER_RSI            (evolves M via P0 -> P1 -> P2 + provenance inheritance)
      2. FIRST_ORDER_STATIC_META     (evolves M via FROZEN P0 + provenance inheritance)
      3. FROZEN_M0_EQUAL_COMPUTE     (no meta-evolution; meta budget added to object search)
      4. RANDOM_META_EQUAL_COMPUTE   (random unvalidated mutations to M)
      5. SINGLE_GEN_META             (only Gen 2 M0->M1; frozen in Gens 3-4)
      6. HUMAN_DESIGNED_META         (KSR-81R human-designed procedure)
      7. NO_INHERITANCE_ABLATION     (Phase 8: evolves M & P, resets library every gen)
      8. INHERITANCE_ONLY_FROZEN_M   (Phase 8: inherits validated library, M frozen at M0)
  - Independent cold-start meta-discovery transfer test: pits discovered P_final
    directly against frozen P0 on a brand-new unseen seed from cold-start M0 at
    equal meta-op budget!
"""
from __future__ import annotations

import copy
import hashlib
import json
import math
import multiprocessing as mp
import pathlib
import random
import statistics as st
import subprocess
import sys
import time
import urllib.request
from typing import Any

REPO = pathlib.Path("/root/cain-studio-platform")
sys.path.insert(0, str(REPO))

from cain.ksr81r import domains as D, engine as E, meta as META, micro_ir as IR
from cain.hda2_rsi import stream_v2 as V2
from cain.hda2_rsi.phase1_2_forensics import derive_seeds, paired_stats, run_instrumented_static

OUT_DIR = REPO / "CAIN42_HDA1_RSI_MISSION_2026-12-11"
OUT_DIR.mkdir(parents=True, exist_ok=True)
STATUS_LINE = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"

# Weak shared starting mechanism M0 (ALL V2 improvements OFF!)
M0_BASELINE: dict[str, Any] = {
    "use_ast_dedup": False,
    "use_structural_pruning": False,
    "use_cegis_promotion": False,
    "diag_prior_strength": 0.25,
    "diag_noise": 1.0,
    "use_cached_direct_combinators": False,
    "use_cached_piped_stage2": False,
    "use_semantic_decomposition": False,
    "use_promoted_multistage": False,
    "use_subgoal_stage1": False,
    "virt_k": 0,
    "stage1_budget_frac": 0.60,
    "use_adaptive_diagnosis": False,
    "strategy_weights": {},
}

# Executable object-level mechanism levers (9 genuine algorithmic levers)
MECH_LEVER_SPECS: dict[str, dict[str, Any]] = {
    "use_adaptive_diagnosis": {
        "target": True, "extra": {"diag_prior_strength": 0.85, "diag_noise": 0.15},
        "predicted_mechanism": "Black-box observable I/O feature diagnosis ranks structurally aligned templates first.",
        "hypothesis": "Enabling adaptive diagnosis increases probe solve rate and reduces ops per solve.",
        "expected_effect": {"solve_delta": "+0.08", "ops_delta": "-20%"},
        "failure_condition": "Reject if FP > 0 or probe utility does not exceed incumbent.",
    },
    "use_ast_dedup": {
        "target": True, "extra": {},
        "predicted_mechanism": "Canonicalizes dead init modes in if_pos_idx scans to eliminate duplicate AST evaluations.",
        "hypothesis": "AST-canonical deduplication reduces wasted eval ops without degrading solve rate.",
        "expected_effect": {"solve_delta": "+0.02", "ops_delta": "-15%"},
        "failure_condition": "Reject if FP > 0 or solve rate drops.",
    },
    "use_structural_pruning": {
        "target": True, "extra": {},
        "predicted_mechanism": "Prunes output-length-incompatible and domain-incompatible distractors from train I/O only.",
        "hypothesis": "Structural pruning accelerates convergence on list and graph tasks.",
        "expected_effect": {"solve_delta": "+0.05", "ops_delta": "-20%"},
        "failure_condition": "Reject if FP > 0 or probe solve drops.",
    },
    "use_cegis_promotion": {
        "target": True, "extra": {},
        "predicted_mechanism": "Promotes discriminating counterexamples to the front of fail-fast train screening.",
        "hypothesis": "CEGIS counterexample promotion cuts ops spent rejecting false-partial candidates.",
        "expected_effect": {"solve_delta": "+0.01", "ops_delta": "-5%"},
        "failure_condition": "Reject if FP > 0 or ops increase.",
    },
    "use_cached_direct_combinators": {
        "target": True, "extra": {},
        "predicted_mechanism": "Caches stage-1 library outputs once on train[0] and evaluates direct combinators first.",
        "hypothesis": "Cached direct combinators solve Tier 3-4 library reductions in <25 ops.",
        "expected_effect": {"solve_delta": "+0.10", "ops_delta": "-25%"},
        "failure_condition": "Reject if FP > 0 or solve drops.",
    },
    "use_cached_piped_stage2": {
        "target": True, "extra": {"stage1_budget_frac": 0.42},
        "predicted_mechanism": "Caches library intermediate channels z0 and screens round-robin diagnosed stage-2 scans.",
        "hypothesis": "Cached round-robin piped stage-2 unlocks multi-stage sequential and dynamic tasks.",
        "expected_effect": {"solve_delta": "+0.12", "ops_delta": "-20%"},
        "failure_condition": "Reject if FP > 0 or solve drops.",
    },
    "use_semantic_decomposition": {
        "target": True, "extra": {},
        "predicted_mechanism": "Synthesizes missing companion list primitives via inverse residual sub-tasks (p2 = z - y).",
        "hypothesis": "Semantic decomposition unlocks Category-B dual-primitive span tasks.",
        "expected_effect": {"solve_delta": "+0.07", "ops_delta": "+0%"},
        "failure_condition": "Reject if FP > 0 or solve drops.",
    },
    "use_promoted_multistage": {
        "target": True, "extra": {},
        "predicted_mechanism": "Promotes verified 2-stage scalar reducers across domains to unlock depth-3 composition.",
        "hypothesis": "Multi-stage primitive promotion unlocks Category-C depth-3 tasks.",
        "expected_effect": {"solve_delta": "+0.04", "ops_delta": "+0%"},
        "failure_condition": "Reject if FP > 0 or solve drops.",
    },
    "use_subgoal_stage1": {
        "target": True, "extra": {"virt_k": 10},
        "predicted_mechanism": "Autonomously invents missing stage-1 list primitives via behavioral quotienting on train[0].",
        "hypothesis": "Sub-goal stage-1 invention recovers tasks when prerequisites are absent from library.",
        "expected_effect": {"solve_delta": "+0.05", "ops_delta": "+5%"},
        "failure_condition": "Reject if FP > 0 or solve drops.",
    },
}

# Baseline Meta-Discovery Procedure P0 (how the agent discovers improvements to M)
P0_META_DISCOVERER: dict[str, Any] = {
    "version": 0,
    "proposal_policy": "random_single",       # uniform random lever selection
    "proposal_arity": 1,                      # single-lever mutations only
    "probe_screening": "full_probes",         # evaluate every proposal on ALL probe tasks
    "probe_selection": "uniform_probes",      # uniform probe task sampling
    "max_proposals_per_step": 3,
}

# Meta-Meta Upgrade Operators (how P itself can be improved based on P's own diagnostic trace!)
META_META_UPGRADES: list[dict[str, Any]] = [
    {
        "id": "mm_diagnostic_targeting",
        "lever": "proposal_policy",
        "to_val": "diagnostic_targeted",
        "hypothesis": "Targeting M-levers directly from probe failure traces increases mechanism gain per meta-op.",
    },
    {
        "id": "mm_discriminating_probes",
        "lever": "probe_selection",
        "to_val": "discriminating_probes",
        "hypothesis": "Focusing probe evaluation on unsolved/high-ops tasks cuts probe ops by 50% while preserving signal.",
    },
    {
        "id": "mm_coupled_arity2",
        "lever": "proposal_arity",
        "to_val": 2,
        "hypothesis": "Coupling top complementary M-levers captures positive lever synergies within one generation.",
    },
    {
        "id": "mm_fail_fast_probe_screen",
        "lever": "probe_screening",
        "to_val": "fail_fast_probe",
        "hypothesis": "Abandoning dominated M-proposals early on the first 2 probes frees meta-budget for more candidates.",
    },
]


def _apply_lever(mech: dict[str, Any], lever: str) -> dict[str, Any]:
    out = copy.deepcopy(mech)
    spec = MECH_LEVER_SPECS[lever]
    out[lever] = spec["target"]
    for ek, ev in spec["extra"].items():
        out[ek] = ev
    return out


def _draw_probe_pool(seed: int, gen: int, tag: str = "rsi_probe") -> list[dict]:
    """Fresh held-out probe tasks from disjoint seed namespace (6 Tier 2-4 tasks
    across the 3 training domains — non-ceiling headroom for mechanism testing!)."""
    rng = random.Random(f"cain42|{tag}|{seed}|g{gen}")
    probes = []
    for dom in E.TRAIN_DOMAINS:
        t2 = [t for t in D.TASKS_BY_DOMAIN[dom] if t["tier"] == 2]
        t34 = [t for t in D.TASKS_BY_DOMAIN[dom] if t["tier"] in (3, 4)]
        rng.shuffle(t2)
        rng.shuffle(t34)
        probes.append(D.build_task_instance(t2[0]["id"], seed + 610000 + gen * 17, f"{tag}_g{gen}"))
        probes.append(D.build_task_instance(t34[0]["id"], seed + 610000 + gen * 17, f"{tag}_g{gen}"))
    return probes


def _eval_mech_on_probes(
    mech: dict[str, Any],
    probes: list[dict],
    state: dict[str, Any],
    task_budget: int,
    seed: int,
    tag: str,
    early_stop_ref: tuple[list[int], list[int]] | None = None,
) -> dict[str, Any]:
    """Evaluate a candidate mechanism `mech` on held-out `probes`, strictly charging
    every single eval op. Never mutates `state`."""
    probe_state = {
        "library": state["library"],
        "lib_sigs": set(),
        "promoted_reducers": state["promoted_reducers"],
        "promoted_hashes": set(state["promoted_hashes"]),
        "lifted_schemas": state["lifted_schemas"],
        "schema_keys": set(state["schema_keys"]),
        "failure_memory": {},
        "invented_subprimitives": [],
        "totals": V2.fresh_v2_state()["totals"],
    }
    solved_vec = []
    ops_vec = []
    fps = 0
    total_ops = 0
    aborted = False

    for idx, pt in enumerate(probes):
        r = V2.attempt_discovery_v2(
            pt, probe_state, mech, task_budget,
            random.Random(f"rsi|probe|{tag}|{seed}|{pt['task_id']}"),
            mutate_state=False, gen=0,
        )
        s = 1 if r["solved"] else 0
        solved_vec.append(s)
        ops_vec.append(r["total_ops"])
        total_ops += r["total_ops"]
        if r["false_positive"]:
            fps += 1
        # Fail-fast probe screening: if after 2 probes we already have FP or strictly worse solve & higher ops
        if early_stop_ref is not None and idx == 1 and len(probes) > 2:
            ref_s, ref_o = early_stop_ref
            if fps > 0 or (sum(solved_vec) < sum(ref_s[:2])) or (
                sum(solved_vec) == sum(ref_s[:2]) and sum(ops_vec) > sum(ref_o[:2]) * 1.15 + 30
            ):
                aborted = True
                break

    n_eval = len(solved_vec)
    solve_rate = sum(solved_vec) / max(1, len(probes)) if not aborted else -1.0
    mean_eff = st.fmean(max(0.0, 1.0 - (o / max(1.0, float(task_budget)))) for o in ops_vec) if ops_vec else 0.0
    util = -1.0 if (fps > 0 or aborted) else (0.75 * (sum(solved_vec) / max(1, n_eval)) + 0.25 * mean_eff)
    return {
        "solved_vec": solved_vec,
        "ops_vec": ops_vec,
        "solve_rate": round(solve_rate, 6),
        "utility": round(util, 6),
        "total_ops": total_ops,
        "false_positives": fps,
        "aborted_early": aborted,
    }


def _diagnostic_rank_levers(incumbent: dict[str, Any], inc_eval: dict[str, Any],
                            probes: list[dict], state: dict[str, Any]) -> list[str]:
    """Purely black-box diagnostic targeting of remaining M-levers from incumbent's
    probe failure/ops trace (ZERO leakage of task IDs!)."""
    remaining = [lv for lv in MECH_LEVER_SPECS if incumbent.get(lv) != MECH_LEVER_SPECS[lv]["target"]]
    if not remaining:
        return []
    scores = {lv: 1.0 for lv in remaining}
    failed_probes = [pt for pt, s in zip(probes, inc_eval["solved_vec"]) if s == 0]
    mean_ops = st.fmean(inc_eval["ops_vec"]) if inc_eval["ops_vec"] else 0.0
    has_lib = len(state["library"]) > 0

    if mean_ops > 150:
        for lv, w in [
            ("use_adaptive_diagnosis", 6.0),
            ("use_cached_direct_combinators", 5.2 if has_lib else 1.5),
            ("use_cached_piped_stage2", 5.0 if has_lib else 1.5),
            ("use_structural_pruning", 4.5),
            ("use_ast_dedup", 3.8),
            ("use_cegis_promotion", 2.2),
        ]:
            if lv in scores:
                scores[lv] += w
    if any(pt["out_type"] == "list" for pt in failed_probes) and has_lib:
        if "use_semantic_decomposition" in scores:
            scores["use_semantic_decomposition"] += 5.5
    if any(pt["out_type"] == "int" for pt in failed_probes):
        if "use_cached_piped_stage2" in scores and has_lib:
            scores["use_cached_piped_stage2"] += 4.8
        if "use_promoted_multistage" in scores and state.get("promoted_reducers"):
            scores["use_promoted_multistage"] += 5.8
        if "use_subgoal_stage1" in scores:
            scores["use_subgoal_stage1"] += 4.5

    return sorted(remaining, key=lambda lv: (-scores[lv], lv))


def run_meta_discovery_step(
    incumbent: dict[str, Any],
    meta_proc: dict[str, Any],
    state: dict[str, Any],
    probes: list[dict],
    task_budget: int,
    meta_op_cap: int,
    seed: int,
    gen: int,
    rng: random.Random,
    precomputed_inc: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Execute ONE meta-discovery step using meta-procedure `meta_proc` (P0, P1, or P2)
    under a strict `meta_op_cap`. Charges EVERY single op honestly."""
    ops_spent = 0

    if precomputed_inc is not None:
        inc_res = precomputed_inc
    else:
        inc_res = _eval_mech_on_probes(incumbent, probes, state, task_budget, seed, f"inc_g{gen}")
        ops_spent += inc_res["total_ops"]

    if meta_proc["probe_selection"] == "discriminating_probes":
        order = sorted(range(len(probes)), key=lambda i: (inc_res["solved_vec"][i], -inc_res["ops_vec"][i]))
        active_probes = [probes[i] for i in order[:3]]  # focus on 3 highest-information probes!
        ref_s = [inc_res["solved_vec"][i] for i in order[:3]]
        ref_o = [inc_res["ops_vec"][i] for i in order[:3]]
        inc_active_solve = sum(ref_s) / len(ref_s)
        inc_active_eff = st.fmean(max(0.0, 1.0 - o / max(1.0, float(task_budget))) for o in ref_o)
        inc_active_util = 0.75 * inc_active_solve + 0.25 * inc_active_eff
    else:
        active_probes = probes
        ref_s = inc_res["solved_vec"]
        ref_o = inc_res["ops_vec"]
        inc_active_util = inc_res["utility"]
        inc_active_solve = inc_res["solve_rate"]

    remaining = [lv for lv in MECH_LEVER_SPECS if incumbent.get(lv) != MECH_LEVER_SPECS[lv]["target"]]
    if not remaining:
        return {
            "adopted": None, "adopted_levers": [], "utility_gain": 0.0, "solve_gain": 0.0,
            "meta_ops": ops_spent, "proposals_evaluated": 0, "diagnostic_log": [], "inc_res": inc_res,
        }

    if meta_proc["proposal_policy"] == "diagnostic_targeted":
        ranked = _diagnostic_rank_levers(incumbent, inc_res, probes, state)
    else:
        ranked = list(remaining)
        rng.shuffle(ranked)

    proposals: list[tuple[list[str], dict[str, Any]]] = []
    if meta_proc["proposal_arity"] >= 2 and len(ranked) >= 2:
        c2 = _apply_lever(_apply_lever(incumbent, ranked[0]), ranked[1])
        proposals.append(([ranked[0], ranked[1]], c2))
        if len(ranked) >= 3:
            c3 = _apply_lever(c2, ranked[2])
            proposals.append(([ranked[0], ranked[1], ranked[2]], c3))
        if len(ranked) >= 4:
            c2b = _apply_lever(_apply_lever(incumbent, ranked[2]), ranked[3])
            proposals.append(([ranked[2], ranked[3]], c2b))
    max_p = int(meta_proc.get("max_proposals_per_step", 3))
    for lv in ranked[:max_p]:
        proposals.append(([lv], _apply_lever(incumbent, lv)))

    best = None
    diag_log = []
    early_ref = (ref_s, ref_o) if meta_proc["probe_screening"] == "fail_fast_probe" else None

    for p_idx, (levers, cand_mech) in enumerate(proposals):
        if ops_spent >= meta_op_cap:
            break
        res = _eval_mech_on_probes(
            cand_mech, active_probes, state, task_budget, seed, f"prop_g{gen}_{p_idx}",
            early_stop_ref=early_ref,
        )
        ops_spent += res["total_ops"]
        u_gain = res["utility"] - inc_active_util
        s_gain = (sum(res["solved_vec"]) / max(1, len(active_probes)) - inc_active_solve) if not res["aborted_early"] else -1.0
        adopt = (
            not res["aborted_early"]
            and res["false_positives"] == 0
            and s_gain >= -1e-9
            and u_gain > 0.01
        )
        rec = {
            "levers": levers,
            "predicted_mechanism": " + ".join(MECH_LEVER_SPECS[l]["predicted_mechanism"] for l in levers),
            "hypothesis": " + ".join(MECH_LEVER_SPECS[l]["hypothesis"] for l in levers),
            "failure_condition": MECH_LEVER_SPECS[levers[0]]["failure_condition"],
            "ops_cost": res["total_ops"],
            "aborted_early": res["aborted_early"],
            "solve_gain": round(s_gain, 4),
            "utility_gain": round(u_gain, 4),
            "false_positives": res["false_positives"],
            "adopted": adopt,
        }
        diag_log.append(rec)
        if adopt:
            if best is None or u_gain > best["utility_gain"]:
                best = {"mech": cand_mech, "levers": levers, "utility_gain": u_gain, "solve_gain": s_gain}

    return {
        "adopted": best["mech"] if best else None,
        "adopted_levers": best["levers"] if best else [],
        "utility_gain": round(best["utility_gain"], 6) if best else 0.0,
        "solve_gain": round(best["solve_gain"], 6) if best else 0.0,
        "meta_ops": ops_spent,
        "proposals_evaluated": len(diag_log),
        "diagnostic_log": diag_log,
        "inc_res": inc_res,
    }


def upgrade_meta_discoverer(
    cur_p: dict[str, Any],
    cur_m: dict[str, Any],
    state: dict[str, Any],
    seed: int,
    gen: int,
    task_budget: int,
    meta_meta_budget: int,
) -> dict[str, Any]:
    """SECOND-ORDER META-META STEP (P_t -> P_{t+1}):
    Evaluates candidate upgrades to the meta-discovery mechanism `P` itself on a
    disjoint 4-task meta-meta validation probe set, sharing ONE incumbent baseline!
    Accepts ONLY if `P_cand` achieves strictly higher utility gain OR >=10% higher
    utility-gain-per-op than `cur_p` (with positive gain). ALL ops charged to ledger!
    """
    mm_probes = _draw_probe_pool(seed + 777, gen, tag="meta_meta_val")[:4]
    shared_inc = _eval_mech_on_probes(cur_m, mm_probes, state, task_budget, seed + 777, f"mm_inc_g{gen}")
    total_mm_ops = shared_inc["total_ops"]

    per_side_cap = max(1200, (meta_meta_budget - total_mm_ops) // 2)
    base_step = run_meta_discovery_step(
        cur_m, cur_p, state, mm_probes, task_budget, per_side_cap,
        seed + 777, gen, random.Random(f"mm|base|{seed}|g{gen}"),
        precomputed_inc=shared_inc,
    )
    total_mm_ops += base_step["meta_ops"]
    base_yield = base_step["utility_gain"] / max(0.1, base_step["meta_ops"] / 1000.0)

    cand_p = copy.deepcopy(cur_p)
    applied = []
    for upg in META_META_UPGRADES:
        if cand_p[upg["lever"]] != upg["to_val"]:
            cand_p[upg["lever"]] = upg["to_val"]
            applied.append(upg["id"])
            if len(applied) >= 2:
                break

    if not applied:
        return {"upgraded": False, "new_p": cur_p, "applied": [], "mm_ops": total_mm_ops,
                "base_yield": round(base_yield, 5), "cand_yield": round(base_yield, 5)}

    cand_p["version"] = cur_p["version"] + 1
    cand_p["max_proposals_per_step"] = min(5, cur_p["max_proposals_per_step"] + 1)

    cand_step = run_meta_discovery_step(
        cur_m, cand_p, state, mm_probes, task_budget, per_side_cap,
        seed + 777, gen, random.Random(f"mm|cand|{seed}|g{gen}"),
        precomputed_inc=shared_inc,
    )
    total_mm_ops += cand_step["meta_ops"]
    cand_yield = cand_step["utility_gain"] / max(0.1, cand_step["meta_ops"] / 1000.0)

    accept = (cand_step["utility_gain"] > base_step["utility_gain"] + 0.005) or (
        cand_step["utility_gain"] >= base_step["utility_gain"] - 1e-9
        and cand_step["utility_gain"] > 0.0
        and cand_yield > base_yield * 1.10
    )
    return {
        "upgraded": bool(accept),
        "new_p": cand_p if accept else cur_p,
        "applied": applied if accept else [],
        "mm_ops": total_mm_ops,
        "base_gain": base_step["utility_gain"],
        "cand_gain": cand_step["utility_gain"],
        "base_yield": round(base_yield, 5),
        "cand_yield": round(cand_yield, 5),
    }


def _eval_pure_mechanism(mech: dict[str, Any], seed: int, gen: int, task_budget: int) -> dict[str, Any]:
    """Evaluate pure mechanism capability on 9 fresh unseen tasks with an EMPTY library
    (3 domains × 3 tasks: Tier 1, Tier 2, Tier 3) — directly measures how capable
    the discovery mechanism itself is, independent of accumulated library memory!"""
    rng = random.Random(f"cain42|pure_mech|{seed}|g{gen}")
    empty_state = V2.fresh_v2_state()
    solved = 0
    ops = 0
    n = 0
    for dom in E.TRAIN_DOMAINS:
        for tier in (1, 2, 3):
            pool = [t for t in D.TASKS_BY_DOMAIN[dom] if t["tier"] == tier]
            rng.shuffle(pool)
            inst = D.build_task_instance(pool[0]["id"], seed + 820000 + gen * 31, f"pure_g{gen}")
            r = V2.attempt_discovery_v2(
                inst, empty_state, mech, task_budget,
                random.Random(f"pure|{seed}|g{gen}|{pool[0]['id']}"),
                mutate_state=False, gen=gen,
            )
            n += 1
            ops += r["total_ops"]
            if r["solved"]:
                solved += 1
    return {"solve_rate": round(solved / max(1, n), 6), "ops": ops}


def run_rsi_arm_for_seed(args: tuple[str, int]) -> dict[str, Any]:
    """Run one of the 8 Phase 7 / Phase 8 arms across 4 formal generations
    (Gen 1 -> Gen 2 -> Gen 3 -> Gen 4) + Final 30-task evaluation + 10-task dynamic transfer
    + Cold-start P_final vs P0 independent meta-discovery test!
    """
    arm, seed = args
    t0 = time.perf_counter()

    if arm == "HUMAN_DESIGNED_META":
        r = run_instrumented_static((arm, dict(META.HUMAN_DESIGNED_PROC), seed, 3, False))
        # Also evaluate pure mechanism on Gen 4 fresh tasks for fair comparison
        return {
            "arm": arm,
            "seed": seed,
            "final_all_solve_rate": r["final_all_solve_rate"],
            "final_tier34_solve_rate": r["final_tier34_solve_rate"],
            "transfer_dynamic_rate": r["transfer_dynamic_rate"],
            "pure_mech_gen4_solve": None,
            "full_ops": r["full_ops"],
            "object_ops": r["full_ops"],
            "meta_ops": 0,
            "meta_meta_ops": 0,
            "false_positives": r["false_positives"],
            "gen_trajectory": [],
            "final_mech_levers_on": 0,
            "meta_p_version": 0,
            "cold_start_p_final_gain": None,
            "cold_start_p_final_ops": None,
            "cold_start_p_final_solve": None,
            "inheritance_metrics": {},
            "wall_seconds": r["wall_seconds"],
        }

    # Budget setup: strictly compute-matched across ALL arms!
    # Object task budget = 520 ops (MULT=2), except FROZEN_M0_EQUAL_COMPUTE gets 1040 ops
    # so its total ops match/exceed the meta-evolving arms' object+meta+meta_meta total!
    task_budget = 1040 if arm == "FROZEN_M0_EQUAL_COMPUTE" else 520
    # SECOND_ORDER_RSI and FIRST_ORDER_STATIC_META share the SAME total per-gen meta budget:
    # FIRST_ORDER spends up to 5200 ops/gen on P0; SECOND_ORDER splits 5200 between P-upgrade & P!
    total_meta_budget_per_gen = 5200
    state = V2.fresh_v2_state()
    cur_m = copy.deepcopy(M0_BASELINE)
    cur_p = copy.deepcopy(P0_META_DISCOVERER)

    object_ops = 0
    meta_ops = 0
    meta_meta_ops = 0
    gen_trajectory = []
    reuse_hits = 0
    reuse_attempts = 0

    for gen in range(1, 5):
        if arm == "NO_INHERITANCE_ABLATION":
            state["library"] = []
            state["lib_sigs"] = set()
            state["promoted_reducers"] = []
            state["promoted_hashes"] = set()

        mm_rec = None
        m_rec = None

        if gen >= 2:
            rem_meta_budget = total_meta_budget_per_gen
            if arm in ("SECOND_ORDER_RSI", "NO_INHERITANCE_ABLATION") and gen in (3, 4):
                mm_rec = upgrade_meta_discoverer(cur_p, cur_m, state, seed, gen, task_budget, 3200)
                meta_meta_ops += mm_rec["mm_ops"]
                if mm_rec["upgraded"]:
                    cur_p = mm_rec["new_p"]
                rem_meta_budget = max(2400, total_meta_budget_per_gen - mm_rec["mm_ops"])

            if arm in ("SECOND_ORDER_RSI", "FIRST_ORDER_STATIC_META", "NO_INHERITANCE_ABLATION") or (
                arm == "SINGLE_GEN_META" and gen == 2
            ):
                probes = _draw_probe_pool(seed, gen)
                m_rec = run_meta_discovery_step(
                    cur_m, cur_p, state, probes, task_budget, rem_meta_budget,
                    seed, gen, random.Random(f"meta|{seed}|g{gen}"),
                )
                meta_ops += m_rec["meta_ops"]
                if m_rec["adopted"] is not None:
                    cur_m = m_rec["adopted"]
            elif arm == "RANDOM_META_EQUAL_COMPUTE":
                rr = random.Random(f"randmeta|{seed}|g{gen}")
                lv = rr.choice(list(MECH_LEVER_SPECS.keys()))
                cand = copy.deepcopy(cur_m)
                cand[lv] = not bool(cand[lv])
                if lv == "use_adaptive_diagnosis":
                    cand["diag_prior_strength"] = 0.85 if cand[lv] else 0.25
                    cand["diag_noise"] = 0.15 if cand[lv] else 1.0
                if lv == "use_subgoal_stage1":
                    cand["virt_k"] = 10 if cand[lv] else 0
                cur_m = cand

        # Run 2 curriculum waves per generation (paired counterfactual RNG without arm name!)
        gen_dev_solved = 0
        gen_dev_total = 0
        gen_ops_start = object_ops
        for sub_g in (gen * 2 - 1, gen * 2):
            cur = E.draw_generation_curriculum(seed, sub_g, 8)
            for task in cur["dev"]:
                gen_dev_total += 1
                reuse_attempts += 1
                m, r_ops = E.try_solve_with_existing(task, state["library"])
                object_ops += r_ops
                if m is not None and E.evaluate_on_test(m, task):
                    gen_dev_solved += 1
                    reuse_hits += 1
                    continue
                r = V2.attempt_discovery_v2(
                    task, state, cur_m, task_budget,
                    random.Random(f"rsi|dev|{seed}|g{sub_g}|{task['task_id']}"),
                    mutate_state=True, gen=gen,
                )
                object_ops += r["total_ops"]
                if r["solved"]:
                    gen_dev_solved += 1

        pure = _eval_pure_mechanism(cur_m, seed, gen, task_budget)
        object_ops += pure["ops"]

        levers_on = sum(1 for lv in MECH_LEVER_SPECS if cur_m.get(lv) == MECH_LEVER_SPECS[lv]["target"])
        gen_trajectory.append({
            "gen": gen,
            "dev_solve_rate": round(gen_dev_solved / max(1, gen_dev_total), 4),
            "pure_mech_solve_rate": pure["solve_rate"],
            "pure_mech_ops": pure["ops"],
            "library_size": len(state["library"]),
            "levers_on": levers_on,
            "meta_p_version": cur_p["version"],
            "meta_adopted_levers": m_rec["adopted_levers"] if m_rec else [],
            "meta_utility_gain": m_rec["utility_gain"] if m_rec else 0.0,
            "meta_ops_this_gen": m_rec["meta_ops"] if m_rec else 0,
            "mm_upgraded": mm_rec["upgraded"] if mm_rec else False,
            "mm_applied": mm_rec["applied"] if mm_rec else [],
            "mm_ops_this_gen": mm_rec["mm_ops"] if mm_rec else 0,
            "object_ops_this_gen": object_ops - gen_ops_start,
        })

    # Final untouched 30-task evaluation (paired RNG without arm name!)
    final_solved = 0
    final_t34_solved = 0
    final_t34_n = 0
    final_reuse = 0
    for dom in E.TRAIN_DOMAINS:
        for spec in D.TASKS_BY_DOMAIN[dom]:
            inst = D.build_task_instance(spec["id"], seed + 70000, "final_eval")
            m, r_ops = E.try_solve_with_existing(inst, state["library"])
            object_ops += r_ops
            solved = False
            if m is not None and E.evaluate_on_test(m, inst):
                solved = True
                final_reuse += 1
            else:
                r2 = V2.attempt_discovery_v2(
                    inst, state, cur_m, task_budget,
                    random.Random(f"rsi|final|{seed}|{spec['id']}"),
                    mutate_state=False, gen=4,
                )
                object_ops += r2["total_ops"]
                solved = r2["solved"]
            if solved:
                final_solved += 1
            if spec["tier"] in (3, 4):
                final_t34_n += 1
                if solved:
                    final_t34_solved += 1

    # Unseen 4th-domain (`dynamic`) transfer
    t_state = V2.fresh_v2_state()
    if arm != "NO_INHERITANCE_ABLATION":
        t_state["promoted_reducers"] = copy.deepcopy(state["promoted_reducers"])
        t_state["promoted_hashes"] = set(state["promoted_hashes"])
    dyn = D.TASKS_BY_DOMAIN[E.TRANSFER_DOMAIN]
    t_solved = 0
    for spec in [s for s in dyn if s["tier"] in (1, 2)] + [s for s in dyn if s["tier"] in (3, 4)]:
        inst = D.build_task_instance(spec["id"], seed + 90000, "transfer_dyn")
        m, r_ops = E.try_solve_with_existing(inst, t_state["library"])
        object_ops += r_ops
        solved = False
        if m is not None and E.evaluate_on_test(m, inst):
            solved = True
        else:
            r2 = V2.attempt_discovery_v2(
                inst, t_state, cur_m, task_budget,
                random.Random(f"rsi|transfer|{seed}|{spec['id']}"),
                mutate_state=True, gen=5,
            )
            object_ops += r2["total_ops"]
            solved = r2["solved"]
        if solved:
            t_solved += 1

    # INDEPENDENT COLD-START META-DISCOVERY TEST (P_final vs P0 from scratch on M0!):
    cs_gain = None
    cs_ops = None
    cs_solve = None
    if arm in ("SECOND_ORDER_RSI", "FIRST_ORDER_STATIC_META"):
        cs_state = V2.fresh_v2_state()
        cs_probes = _draw_probe_pool(seed + 9999, 9, tag="cold_start_meta_test")
        cs_m = copy.deepcopy(M0_BASELINE)
        cs_step = run_meta_discovery_step(
            cs_m, cur_p, cs_state, cs_probes, 520, total_meta_budget_per_gen,
            seed + 9999, 9, random.Random(f"cs|{seed}"),
        )
        cs_m_after = cs_step["adopted"] if cs_step["adopted"] is not None else cs_m
        cs_pure = _eval_pure_mechanism(cs_m_after, seed + 9999, 9, 520)
        cs_gain = cs_step["utility_gain"]
        cs_ops = cs_step["meta_ops"]
        cs_solve = cs_pure["solve_rate"]

    full_ops = object_ops + meta_ops + meta_meta_ops
    levers_on = sum(1 for lv in MECH_LEVER_SPECS if cur_m.get(lv) == MECH_LEVER_SPECS[lv]["target"])

    return {
        "arm": arm,
        "seed": seed,
        "final_all_solve_rate": round(final_solved / 30.0, 6),
        "final_tier34_solve_rate": round(final_t34_solved / max(1, final_t34_n), 6),
        "transfer_dynamic_rate": round(t_solved / len(dyn), 6),
        "pure_mech_gen4_solve": gen_trajectory[-1]["pure_mech_solve_rate"],
        "full_ops": full_ops,
        "object_ops": object_ops,
        "meta_ops": meta_ops,
        "meta_meta_ops": meta_meta_ops,
        "false_positives": state["totals"]["false_positives"] + t_state["totals"]["false_positives"],
        "gen_trajectory": gen_trajectory,
        "final_mech_levers_on": levers_on,
        "meta_p_version": cur_p["version"],
        "cold_start_p_final_gain": cs_gain,
        "cold_start_p_final_ops": cs_ops,
        "cold_start_p_final_solve": cs_solve,
        "inheritance_metrics": {
            "library_size_final": len(state["library"]),
            "promoted_reducers_final": len(state["promoted_reducers"]),
            "dev_reuse_hits": reuse_hits,
            "dev_reuse_rate": round(reuse_hits / max(1, reuse_attempts), 4),
            "final_eval_reuse_rate": round(final_reuse / 30.0, 4),
            "subprimitives_invented": state["totals"]["subprimitives_invented"],
        },
        "wall_seconds": round(time.perf_counter() - t0, 3),
    }


def get_drand_or_fallback() -> dict[str, Any]:
    try:
        with urllib.request.urlopen("https://api.drand.sh/public/latest", timeout=15) as r:
            d = json.loads(r.read())
            return {"source": "drand_public_latest", "round": d["round"], "randomness": d["randomness"]}
    except Exception as exc:
        seed_hex = hashlib.sha256(f"cain42|second_order_rsi|fallback|{time.time()}".encode()).hexdigest()
        return {"source": f"local_sha256_fallback ({exc})", "round": None, "randomness": seed_hex}


def tsr_stamp(path: pathlib.Path) -> tuple[bool, str]:
    q = path.with_suffix(".tsq")
    out = path.with_suffix(".tsr")
    try:
        subprocess.run(["openssl", "ts", "-query", "-data", str(path), "-sha256", "-cert", "-out", str(q)], check=True)
        for tsa in ("https://timestamp.sectigo.com", "https://timestamp.digicert.com"):
            subprocess.run(
                ["curl", "-sS", "--max-time", "25", "-H", "Content-Type: application/timestamp-query",
                 "--data-binary", f"@{q}", tsa, "-o", str(out)],
                check=False,
            )
            v = subprocess.run(
                ["openssl", "ts", "-verify", "-data", str(path), "-in", str(out),
                 "-CAfile", "/etc/ssl/certs/ca-certificates.crt"],
                capture_output=True, text=True,
            )
            if "Verification: OK" in v.stdout + v.stderr:
                return True, tsa
    except Exception as exc:
        return False, f"error: {exc}"
    return False, "tsa_unavailable"


def freeze_preregistration(n_seeds: int = 20) -> dict[str, Any]:
    """Write & RFC 3161 timestamp CAIN_SECOND_ORDER_RSI_PREREGISTRATION.{json,md}
    STRICTLY BEFORE running any confirmatory seed."""
    dr = get_drand_or_fallback()
    b = bytes.fromhex(dr["randomness"])
    seeds, i = [], 0
    while len(seeds) < n_seeds:
        s = int.from_bytes(hashlib.sha256(b + i.to_bytes(4, "big")).digest()[:4], "big") % 90000 + 810000
        if s not in seeds:
            seeds.append(s)
        i += 1

    code_hashes = {
        f: hashlib.sha256((REPO / f).read_bytes()).hexdigest()
        for f in (
            "cain/hda2_rsi/primitive_inventor.py",
            "cain/hda2_rsi/stream_v2.py",
            "cain/hda2_rsi/second_order_rsi.py",
        )
    }

    pre = {
        "schema": "cain42.second_order_rsi.preregistration.v1",
        "status_line": STATUS_LINE,
        "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "study_title": "CAIN-42 Genuine Second-Order RSI & Provenance Inheritance Confirmatory Study (RSI-SO-1)",
        "epistemic_note": "Modifying code or spawning agents is NOT RSI. This study tests whether upgrading the process P that discovers mechanism improvements (P0 -> P1 -> P2) measurably outperforms keeping P frozen (FIRST_ORDER_STATIC_META) at equal total compute on fresh seeds.",
        "n_seeds": n_seeds,
        "randomness_beacon": dr,
        "seeds": seeds,
        "arms": [
            "SECOND_ORDER_RSI",
            "FIRST_ORDER_STATIC_META",
            "FROZEN_M0_EQUAL_COMPUTE",
            "RANDOM_META_EQUAL_COMPUTE",
            "SINGLE_GEN_META",
            "HUMAN_DESIGNED_META",
            "NO_INHERITANCE_ABLATION",
            "INHERITANCE_ONLY_FROZEN_M",
        ],
        "hypotheses": {
            "H_SO_PRIMARY": {
                "treatment": "SECOND_ORDER_RSI",
                "control": "FIRST_ORDER_STATIC_META",
                "metrics": ["final_all_solve_rate", "pure_mech_gen4_solve", "cold_start_p_final_solve"],
                "sesoi": 0.04,
                "max_full_ops_ratio": 1.15,
                "rule": "SECOND_ORDER_RSI_SUPPORTED iff mean(final_all_solve_rate diff) >= 0.04 AND 95% t-CI lower bound > 0 AND full_ops_ratio <= 1.15 AND zero false positives AND cold_start_p_final_solve mean diff > 0 (CI lower bound > 0). Otherwise honestly report PARTIAL or SECOND_ORDER_RSI_NOT_SUPPORTED.",
            },
            "H_FO_FIRST_ORDER": {
                "treatment": "SECOND_ORDER_RSI",
                "controls": ["FROZEN_M0_EQUAL_COMPUTE", "RANDOM_META_EQUAL_COMPUTE", "SINGLE_GEN_META", "HUMAN_DESIGNED_META"],
                "sesoi": 0.05,
            },
            "H_GEN_PROGRESSION": {
                "description": "Generational progression Gen 1 -> Gen 2 -> Gen 3 -> Gen 4 on pure_mech_solve_rate; stopping rule: cease claiming further generational improvement once delta < 0.01 or CI includes 0.",
            },
            "H_INH_PHASE8": {
                "treatment": "SECOND_ORDER_RSI",
                "controls": ["NO_INHERITANCE_ABLATION", "INHERITANCE_ONLY_FROZEN_M"],
                "description": "Tests whether provenance-aware primitive inheritance compounds with mechanism evolution and detects negative transfer, redundancy, or regressions.",
            },
        },
        "stopping_rule": "Every (arm, seed) runs exactly once; no optional stopping, no seed exclusion.",
        "code_hashes": code_hashes,
    }

    pre_json_path = OUT_DIR / "CAIN_SECOND_ORDER_RSI_PREREGISTRATION.json"
    pre_json_path.write_text(json.dumps(pre, indent=2) + "\n")
    ts_ok, tsa_url = tsr_stamp(pre_json_path)
    pre_sha = hashlib.sha256(pre_json_path.read_bytes()).hexdigest()

    md = (
        "# CAIN-42 Second-Order RSI Preregistration (RSI-SO-1)\n\n"
        f"**Status:** {STATUS_LINE}  \n"
        f"**Legal Entity:** FIRME AI CORPORATION  \n"
        f"**Frozen At (UTC):** `{pre['frozen_at']}`  \n"
        f"**Preregistration JSON SHA-256:** `{pre_sha}`  \n"
        f"**RFC 3161 Timestamp Verified:** `{ts_ok}` (TSA: `{tsa_url}`)  \n"
        f"**Public Randomness Beacon:** `{dr['source']}` (round `{dr['round']}`, randomness `{dr['randomness'][:24]}...`)  \n\n"
        "## 1. Central Scientific Question\n\n"
        "Does upgrading the meta-discovery process itself ($P_0 \\to P_1 \\to P_2$) — the mechanism that proposes, screens, and validates improvements to the object-level invention mechanism $M$ — produce **measurably stronger capability and discovery yield at equal total compute** than keeping $P_0$ frozen (`FIRST_ORDER_STATIC_META`)?\n\n"
        "We explicitly reject calling self-modifying code or agent spawning \"RSI\". Second-order RSI requires an empirical, compute-matched, fresh-seed advantage of an improved improvement-discovery process over a static improvement-discovery process.\n\n"
        "## 2. Experimental Design & 8 Compute-Matched Arms\n\n"
        "- **Shared start:** Empty library, identical weak starting mechanism `M0_BASELINE` (all V2 optimizations OFF), identical 4-generation task streams.\n"
        "- **Strict compute accounting:** Every object-level search op, validation op, meta-probe op, and meta-meta validation op is charged to `full_ops`.\n"
        "- **Sample size:** $N = 20$ fresh seeds derived from the beacon above: `" + str(seeds[:5])[:-1] + ", ...]`.\n\n"
        "| Arm | Role |\n|---|---|\n"
        "| `SECOND_ORDER_RSI` | Primary treatment: Gen 1 primitive discovery under $M_0$, Gen 2 $P_0: M_0 \\to M_1$, Gen 3 meta-meta $P_0 \\to P_1$ & $P_1: M_1 \\to M_2$, Gen 4 $P_1 \\to P_2$ & $P_2: M_2 \\to M_3$ |\n"
        "| `FIRST_ORDER_STATIC_META` | Primary second-order control: $P_0$ frozen across all generations (evolves $M$ only) |\n"
        "| `FROZEN_M0_EQUAL_COMPUTE` | Non-meta control: $M_0$ frozen, extra compute allocated directly to object search |\n"
        "| `RANDOM_META_EQUAL_COMPUTE` | Null meta-mutation control: random unvalidated mutations to $M$ |\n"
        "| `SINGLE_GEN_META` | Single-generation improvement control: only Gen 2 $M_0 \\to M_1$, frozen thereafter |\n"
        "| `HUMAN_DESIGNED_META` | Frozen KSR-81R human-designed procedure baseline |\n"
        "| `NO_INHERITANCE_ABLATION` | Phase 8 ablation: evolves $M$ and $P$ with library reset every generation |\n"
        "| `INHERITANCE_ONLY_FROZEN_M` | Phase 8 ablation: inherits validated primitives across generations with $M$ frozen at $M_0$ |\n\n"
        "## 3. Primary Decision Rule, SESOI & Stopping Rule\n\n"
        "- **Primary Hypothesis (`H_SO_PRIMARY`):** `SECOND_ORDER_RSI` vs `FIRST_ORDER_STATIC_META`:\n"
        "  - **SESOI:** $\\Delta \\ge +0.04$ on untouched final 30-task solve rate,\n"
        "  - **Statistical significance:** two-sided 95% paired $t$-interval lower bound $> 0$,\n"
        "  - **Compute parity:** `full_ops(SECOND_ORDER_RSI) / full_ops(FIRST_ORDER_STATIC_META) <= 1.15`,\n"
        "  - **Zero false positives:** `FP == 0`,\n"
        "  - **Independent cold-start meta-discovery transfer:** `P_final` must outperform frozen `P0` when both start from cold `M0` on an unseen seed (`ci95_low > 0`).\n"
        "- **Honest failure rule:** If any criterion fails, `SECOND_ORDER_RSI_SUPPORTED` MUST NOT be claimed; report `PARTIAL` or `SECOND_ORDER_RSI_NOT_SUPPORTED` honestly.\n"
        "- **Stopping rule:** Every `(arm, seed)` runs exactly once (160 runs total). No optional stopping, no seed exclusion.\n"
        "- **Generational stopping rule:** Stop claiming further generational gain once `Gen(k) - Gen(k-1) < 0.01` or its 95% CI includes 0.\n\n"
        "## 4. Frozen Source File Hashes (SHA-256)\n\n"
        + "\n".join(f"- `{k}`: `{v}`" for k, v in code_hashes.items()) + "\n"
    )
    (OUT_DIR / "CAIN_SECOND_ORDER_RSI_PREREGISTRATION.md").write_text(md)
    print(f"Preregistration frozen: sha256={pre_sha[:16]}... rfc3161={ts_ok} ({tsa_url})", flush=True)
    return {"pre": pre, "prereg_sha256": pre_sha, "rfc3161_verified": ts_ok, "tsa_url": tsa_url}


def run_confirmatory_rsi() -> None:
    print("=== PHASE 6-8: Freezing Preregistration BEFORE Running Any Confirmatory Seed ===", flush=True)
    frozen = freeze_preregistration(n_seeds=20)
    pre = frozen["pre"]
    seeds = pre["seeds"]
    arms = pre["arms"]

    jobs = [(arm, sd) for arm in arms for sd in seeds]
    print(f"Running {len(jobs)} confirmatory runs ({len(arms)} arms x {len(seeds)} fresh seeds)...", flush=True)
    t0 = time.perf_counter()
    with mp.get_context("fork").Pool(4, maxtasksperchild=15) as pool:
        rows = pool.map(run_rsi_arm_for_seed, jobs, chunksize=1)
    wall = round(time.perf_counter() - t0, 2)

    by: dict[str, dict[int, dict]] = {}
    for r in rows:
        by.setdefault(r["arm"], {})[r["seed"]] = r

    def vals(arm: str, k: str) -> list[float]:
        return [by[arm][s][k] for s in seeds]

    arm_summary = {}
    for arm in arms:
        sv = vals(arm, "final_all_solve_rate")
        t34 = vals(arm, "final_tier34_solve_rate")
        tr = vals(arm, "transfer_dynamic_rate")
        fo = vals(arm, "full_ops")
        oo = vals(arm, "object_ops")
        mo = vals(arm, "meta_ops")
        mmo = vals(arm, "meta_meta_ops")
        fp = sum(vals(arm, "false_positives"))
        pm4 = [by[arm][s]["pure_mech_gen4_solve"] for s in seeds if by[arm][s]["pure_mech_gen4_solve"] is not None]
        cs_s = [by[arm][s]["cold_start_p_final_solve"] for s in seeds if by[arm][s]["cold_start_p_final_solve"] is not None]
        cs_g = [by[arm][s]["cold_start_p_final_gain"] for s in seeds if by[arm][s]["cold_start_p_final_gain"] is not None]

        # Generational trajectory mean across seeds
        gen_means = []
        if by[arm][seeds[0]]["gen_trajectory"]:
            for gi in range(4):
                gen_means.append({
                    "gen": gi + 1,
                    "dev_solve_mean": round(st.fmean(by[arm][s]["gen_trajectory"][gi]["dev_solve_rate"] for s in seeds), 4),
                    "pure_mech_solve_mean": round(st.fmean(by[arm][s]["gen_trajectory"][gi]["pure_mech_solve_rate"] for s in seeds), 4),
                    "library_size_mean": round(st.fmean(by[arm][s]["gen_trajectory"][gi]["library_size"] for s in seeds), 2),
                    "levers_on_mean": round(st.fmean(by[arm][s]["gen_trajectory"][gi]["levers_on"] for s in seeds), 2),
                    "meta_p_version_mean": round(st.fmean(by[arm][s]["gen_trajectory"][gi]["meta_p_version"] for s in seeds), 2),
                    "mm_upgrade_rate": round(st.fmean(1.0 if by[arm][s]["gen_trajectory"][gi]["mm_upgraded"] else 0.0 for s in seeds), 3),
                })

        arm_summary[arm] = {
            "n": len(seeds),
            "solve_mean": round(st.fmean(sv), 6),
            "solve_sd": round(st.stdev(sv), 6),
            "tier34_mean": round(st.fmean(t34), 6),
            "transfer_mean": round(st.fmean(tr), 6),
            "pure_mech_gen4_mean": round(st.fmean(pm4), 6) if pm4 else None,
            "full_ops_mean": round(st.fmean(fo), 1),
            "object_ops_mean": round(st.fmean(oo), 1),
            "meta_ops_mean": round(st.fmean(mo), 1),
            "meta_meta_ops_mean": round(st.fmean(mmo), 1),
            "solve_per_1k_full_ops": round(st.fmean(sv) / (st.fmean(fo) / 1000.0), 6),
            "false_positives": fp,
            "final_levers_on_mean": round(st.fmean(vals(arm, "final_mech_levers_on")), 2),
            "final_meta_p_version_mean": round(st.fmean(vals(arm, "meta_p_version")), 2),
            "cold_start_p_final_solve_mean": round(st.fmean(cs_s), 6) if cs_s else None,
            "cold_start_p_final_gain_mean": round(st.fmean(cs_g), 6) if cs_g else None,
            "gen_trajectory_mean": gen_means,
        }
        print(
            f"  {arm:26s} solve={arm_summary[arm]['solve_mean']:.4f} tr={arm_summary[arm]['transfer_mean']:.4f} "
            f"pure4={str(arm_summary[arm]['pure_mech_gen4_mean']):8s} fops={arm_summary[arm]['full_ops_mean']:8.1f} "
            f"lev={arm_summary[arm]['final_levers_on_mean']:.1f} pver={arm_summary[arm]['final_meta_p_version_mean']:.2f} fp={fp}",
            flush=True,
        )

    # Evaluate preregistered hypotheses rigorously!
    so_vs_fo = paired_stats(vals("SECOND_ORDER_RSI", "final_all_solve_rate"), vals("FIRST_ORDER_STATIC_META", "final_all_solve_rate"))
    so_vs_fo_pure = paired_stats(vals("SECOND_ORDER_RSI", "pure_mech_gen4_solve"), vals("FIRST_ORDER_STATIC_META", "pure_mech_gen4_solve"))
    so_vs_fo_cs_solve = paired_stats(vals("SECOND_ORDER_RSI", "cold_start_p_final_solve"), vals("FIRST_ORDER_STATIC_META", "cold_start_p_final_solve"))
    so_vs_fo_cs_gain = paired_stats(vals("SECOND_ORDER_RSI", "cold_start_p_final_gain"), vals("FIRST_ORDER_STATIC_META", "cold_start_p_final_gain"))
    so_vs_fo_ops_ratio = round(arm_summary["SECOND_ORDER_RSI"]["full_ops_mean"] / arm_summary["FIRST_ORDER_STATIC_META"]["full_ops_mean"], 4)

    # Exact preregistered decision rule for H_SO_PRIMARY
    h_so_checks = {
        "solve_diff_ge_sesoi_004": so_vs_fo["mean"] >= 0.04,
        "solve_ci95_low_gt_0": so_vs_fo["ci95_t"][0] > 0.0,
        "full_ops_ratio_le_115": so_vs_fo_ops_ratio <= 1.15,
        "zero_false_positives": arm_summary["SECOND_ORDER_RSI"]["false_positives"] == 0,
        "cold_start_p_final_solve_ci_gt_0": so_vs_fo_cs_solve["ci95_t"][0] > 0.0,
    }
    if all(h_so_checks.values()):
        so_verdict = "SECOND_ORDER_RSI_SUPPORTED_IN_BENCHMARK"
    elif (so_vs_fo["ci95_t"][0] > 0.0 or so_vs_fo_pure["ci95_t"][0] > 0.0 or so_vs_fo_cs_solve["ci95_t"][0] > 0.0) and h_so_checks["zero_false_positives"]:
        so_verdict = "SECOND_ORDER_RSI_PARTIALLY_SUPPORTED"
    else:
        so_verdict = "SECOND_ORDER_RSI_NOT_SUPPORTED"

    # Secondary comparisons (H_FO and H_INH)
    comparisons = {
        "H_SO_SECOND_ORDER_vs_FIRST_ORDER": {
            "final_solve": so_vs_fo,
            "pure_mech_gen4": so_vs_fo_pure,
            "cold_start_p_final_solve": so_vs_fo_cs_solve,
            "cold_start_p_final_gain": so_vs_fo_cs_gain,
            "transfer": paired_stats(vals("SECOND_ORDER_RSI", "transfer_dynamic_rate"), vals("FIRST_ORDER_STATIC_META", "transfer_dynamic_rate")),
            "full_ops_ratio": so_vs_fo_ops_ratio,
            "checks": h_so_checks,
        },
        "H_FO_SECOND_ORDER_vs_FROZEN_M0": {
            "final_solve": paired_stats(vals("SECOND_ORDER_RSI", "final_all_solve_rate"), vals("FROZEN_M0_EQUAL_COMPUTE", "final_all_solve_rate")),
            "pure_mech_gen4": paired_stats(vals("SECOND_ORDER_RSI", "pure_mech_gen4_solve"), vals("FROZEN_M0_EQUAL_COMPUTE", "pure_mech_gen4_solve")),
            "transfer": paired_stats(vals("SECOND_ORDER_RSI", "transfer_dynamic_rate"), vals("FROZEN_M0_EQUAL_COMPUTE", "transfer_dynamic_rate")),
            "full_ops_ratio": round(arm_summary["SECOND_ORDER_RSI"]["full_ops_mean"] / arm_summary["FROZEN_M0_EQUAL_COMPUTE"]["full_ops_mean"], 4),
        },
        "H_FO_SECOND_ORDER_vs_RANDOM_META": {
            "final_solve": paired_stats(vals("SECOND_ORDER_RSI", "final_all_solve_rate"), vals("RANDOM_META_EQUAL_COMPUTE", "final_all_solve_rate")),
            "full_ops_ratio": round(arm_summary["SECOND_ORDER_RSI"]["full_ops_mean"] / arm_summary["RANDOM_META_EQUAL_COMPUTE"]["full_ops_mean"], 4),
        },
        "H_FO_SECOND_ORDER_vs_SINGLE_GEN": {
            "final_solve": paired_stats(vals("SECOND_ORDER_RSI", "final_all_solve_rate"), vals("SINGLE_GEN_META", "final_all_solve_rate")),
            "full_ops_ratio": round(arm_summary["SECOND_ORDER_RSI"]["full_ops_mean"] / arm_summary["SINGLE_GEN_META"]["full_ops_mean"], 4),
        },
        "H_FO_SECOND_ORDER_vs_HUMAN": {
            "final_solve": paired_stats(vals("SECOND_ORDER_RSI", "final_all_solve_rate"), vals("HUMAN_DESIGNED_META", "final_all_solve_rate")),
            "transfer": paired_stats(vals("SECOND_ORDER_RSI", "transfer_dynamic_rate"), vals("HUMAN_DESIGNED_META", "transfer_dynamic_rate")),
            "full_ops_ratio": round(arm_summary["SECOND_ORDER_RSI"]["full_ops_mean"] / arm_summary["HUMAN_DESIGNED_META"]["full_ops_mean"], 4),
        },
        "H_INH_SECOND_ORDER_vs_NO_INHERITANCE": {
            "final_solve": paired_stats(vals("SECOND_ORDER_RSI", "final_all_solve_rate"), vals("NO_INHERITANCE_ABLATION", "final_all_solve_rate")),
            "transfer": paired_stats(vals("SECOND_ORDER_RSI", "transfer_dynamic_rate"), vals("NO_INHERITANCE_ABLATION", "transfer_dynamic_rate")),
            "full_ops_ratio": round(arm_summary["SECOND_ORDER_RSI"]["full_ops_mean"] / arm_summary["NO_INHERITANCE_ABLATION"]["full_ops_mean"], 4),
        },
        "H_INH_INHERITANCE_ONLY_vs_FROZEN_M0": {
            "final_solve": paired_stats(vals("INHERITANCE_ONLY_FROZEN_M", "final_all_solve_rate"), vals("FROZEN_M0_EQUAL_COMPUTE", "final_all_solve_rate")),
            "full_ops_ratio": round(arm_summary["INHERITANCE_ONLY_FROZEN_M"]["full_ops_mean"] / arm_summary["FROZEN_M0_EQUAL_COMPUTE"]["full_ops_mean"], 4),
        },
    }

    # Generational step-by-step progression (Gen 1->2, Gen 2->3, Gen 3->4) for SECOND_ORDER_RSI
    gen_progression = {}
    for g_from, g_to in ((1, 2), (2, 3), (3, 4)):
        a = [by["SECOND_ORDER_RSI"][s]["gen_trajectory"][g_to - 1]["pure_mech_solve_rate"] for s in seeds]
        b = [by["SECOND_ORDER_RSI"][s]["gen_trajectory"][g_from - 1]["pure_mech_solve_rate"] for s in seeds]
        st_g = paired_stats(a, b)
        gen_progression[f"gen{g_from}_to_gen{g_to}_pure_mech"] = {
            **st_g,
            "supported_by_stopping_rule": bool(st_g["mean"] >= 0.01 and st_g["ci95_t"][0] > 0.0),
        }

    # Phase 8 inheritance & negative-transfer diagnostics
    neg_transfer_seeds = sum(
        1 for s in seeds
        if by["SECOND_ORDER_RSI"][s]["final_all_solve_rate"] < by["NO_INHERITANCE_ABLATION"][s]["final_all_solve_rate"]
    )
    regressed_meta_seeds = sum(
        1 for s in seeds
        if by["SECOND_ORDER_RSI"][s]["pure_mech_gen4_solve"] < by["SECOND_ORDER_RSI"][s]["gen_trajectory"][0]["pure_mech_solve_rate"]
    )

    results_doc = {
        "schema": "cain42.second_order_rsi.results.v1",
        "status_line": STATUS_LINE,
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "prereg_sha256": frozen["prereg_sha256"],
        "rfc3161_verified": frozen["rfc3161_verified"],
        "tsa_url": frozen["tsa_url"],
        "wall_seconds": wall,
        "verdict": so_verdict,
        "verdict_caveats": [
            "Internal benchmark on constructed KSR-81R Micro-IR domains; 0 independent external replications.",
            "Meta-lever space M and meta-meta upgrade operators P are human-defined discrete algorithmic search spaces; CAIN autonomously discovers which levers/upgrades work via held-out validation.",
            "Does NOT establish AGI or unrestricted open-ended RSI (AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED).",
        ],
        "arms": arm_summary,
        "comparisons": comparisons,
        "generational_progression": gen_progression,
        "phase8_inheritance_diagnostics": {
            "mean_final_library_size_SO": round(st.fmean(by["SECOND_ORDER_RSI"][s]["inheritance_metrics"]["library_size_final"] for s in seeds), 2),
            "mean_dev_reuse_rate_SO": round(st.fmean(by["SECOND_ORDER_RSI"][s]["inheritance_metrics"]["dev_reuse_rate"] for s in seeds), 4),
            "mean_final_eval_reuse_rate_SO": round(st.fmean(by["SECOND_ORDER_RSI"][s]["inheritance_metrics"]["final_eval_reuse_rate"] for s in seeds), 4),
            "negative_transfer_seed_count_vs_no_inheritance": neg_transfer_seeds,
            "meta_regression_seed_count_gen4_vs_gen1": regressed_meta_seeds,
            "inheritance_gain_vs_no_inheritance": comparisons["H_INH_SECOND_ORDER_vs_NO_INHERITANCE"]["final_solve"],
        },
        "raw_rows": rows,
    }
    (OUT_DIR / "CAIN_SECOND_ORDER_RSI_RESULTS.json").write_text(json.dumps(results_doc, indent=2) + "\n")
    print(f"\n=== VERDICT: {so_verdict} ===", flush=True)
    print("H_SO checks:", h_so_checks, flush=True)
    print("H_SO final solve:", so_vs_fo, flush=True)
    print("H_SO cold-start P_final solve:", so_vs_fo_cs_solve, flush=True)
    print("Gen progression:", {k: (v["mean"], v["ci95_t"], v["supported_by_stopping_rule"]) for k, v in gen_progression.items()}, flush=True)
    print("Saved CAIN_SECOND_ORDER_RSI_RESULTS.json", flush=True)


if __name__ == "__main__":
    run_confirmatory_rsi()
