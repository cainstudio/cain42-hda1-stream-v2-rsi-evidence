#!/usr/bin/env python3
"""Phase 5 — CAIN_ADAPTIVE_DISCOVERY_STREAM_V2.

A compute-efficient, zero-leakage, multi-stage adaptive discovery and primitive
invention engine built on the forensic findings of Phases 1-4.

Core mechanisms (all toggleable for strict ablations & Phase 7 second-order RSI):
  1. AST-canonical semantic deduplication (eliminates dead-init duplicates)
  2. Black-box structural output-shape & sign pruning (from task["train"] ONLY)
  3. CEGIS fail-fast screening with dynamic counterexample promotion
  4. Cached Stage-1 direct combinators & residual-diagnosed piped Stage-2
  5. Autonomous Semantic Decomposition (z - y, z + y) for missing companion primitives
  6. Promoted reusable 2-stage primitive composition (cross-domain depth-3 unlocking)
  7. Quotiented Sub-Goal Stage-1 list primitive invention
  8. Strict, honest full-ledger op accounting (every single IR evaluation = 1 op!)

ZERO data leakage:
  NEVER reads task["task_id"], task["tier"], task["val"], task["adv"], or task["test"]
  to generate, prune, or rank candidates. Validation uses val+adv ONLY after a
  candidate matches ALL train examples; final accuracy uses untouched test split.
"""
from __future__ import annotations

import copy
import random
import statistics as st
import sys
import time
from collections import defaultdict
from typing import Any
import pathlib

REPO = pathlib.Path("/root/cain-studio-platform")
sys.path.insert(0, str(REPO))

from cain.ksr81r import diagnosis as DIAG, domains as D, engine as E, meta as META, micro_ir as IR
from cain.hda2_rsi.primitive_inventor import (
    AutonomousPrimitiveInventor,
    canonical_ast_key,
    canonical_single_stage,
    run_cegis_screen,
    score_candidate_blackbox,
    structural_pruned_candidates,
    validate_candidate_primitive,
)

# Default V2 configuration (all forensic improvements enabled)
STREAM_V2_FULL: dict[str, Any] = {
    "use_ast_dedup": True,
    "use_structural_pruning": True,
    "use_cegis_promotion": True,
    "diag_prior_strength": 0.85,
    "diag_noise": 0.15,
    "use_cached_direct_combinators": True,
    "use_cached_piped_stage2": True,
    "use_semantic_decomposition": True,
    "use_promoted_multistage": True,
    "use_subgoal_stage1": True,
    "virt_k": 10,
    "stage1_budget_frac": 0.45,
    "use_adaptive_diagnosis": True,
    "strategy_weights": {},
}

# Ablation: V2 without primitive invention (no semantic decomp, no promoted multistage, no subgoal stage1)
STREAM_V2_NO_INVENTION: dict[str, Any] = {
    **STREAM_V2_FULL,
    "use_semantic_decomposition": False,
    "use_promoted_multistage": False,
    "use_subgoal_stage1": False,
}

# Ablation: V2 without adaptive diagnosis (uniform prior, no structural pruning)
STREAM_V2_NO_DIAGNOSIS: dict[str, Any] = {
    **STREAM_V2_FULL,
    "use_adaptive_diagnosis": False,
    "use_structural_pruning": False,
    "diag_prior_strength": 0.0,
    "diag_noise": 1.0,
}

# Ablation: V2 randomized search (uniform random order, no diagnosis, no pruning, no invention)
STREAM_V2_RANDOMIZED: dict[str, Any] = {
    "use_ast_dedup": False,
    "use_structural_pruning": False,
    "use_cegis_promotion": False,
    "diag_prior_strength": 0.0,
    "diag_noise": 10.0,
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


def fresh_v2_state() -> dict[str, Any]:
    return {
        "library": [],
        "lib_sigs": set(),
        "promoted_reducers": [],   # verified 2-stage scalar reductions reusable across domains
        "promoted_hashes": set(),
        "lifted_schemas": [],
        "schema_keys": set(),
        "failure_memory": {},
        "invented_subprimitives": [],
        "totals": {
            "full_ops": 0,
            "dev_ops": 0,
            "fresh_ops": 0,
            "final_ops": 0,
            "transfer_ops": 0,
            "search_ops": 0,
            "val_ops": 0,
            "cands_tested": 0,
            "dups_skipped": 0,
            "inventions_admitted": 0,
            "subprimitives_invented": 0,
            "false_positives": 0,
            "strategy_wins": defaultdict(int),
        },
    }


def _record_admitted(state: dict[str, Any], task: dict, prog: dict, val_res: dict[str, Any],
                     strategy: str, discovery_ops: int, gen: int, test_passed: bool) -> dict[str, Any]:
    dom = task["domain"]
    ph = val_res["program_hash"]
    entry = {
        "id": f"v2_{dom[:3]}_g{gen}_{len(state['library']):03d}_{ph[:6]}",
        "version": "1.0.0",
        "domain": dom,
        "out_type": task["out_type"],
        "origin_strategy": strategy,
        "discovered_on_task": task["task_id"],
        "gen_discovered": gen,
        "program": prog,
        "program_hash": ph,
        "ast_size": val_res["ast_size"],
        "behavioral_sig": val_res["sig"],
        "discovery_ops": discovery_ops,
        "validation_ops": val_res["val_ops"],
        "test_passed": test_passed,
    }
    state["library"].append(entry)
    state["lib_sigs"].add(val_res["sig"])
    # Promote reusable non-graph 2-stage scalar reductions (e.g., max_drawdown!) for depth-3 composition
    if dom != "graph" and task["out_type"] == "int" and prog.get("kind") == "TWO_STAGE_COMP":
        if ph not in state["promoted_hashes"]:
            state["promoted_hashes"].add(ph)
            state["promoted_reducers"].append(entry)
    sc = IR.lift_higher_order_schema(prog)
    if sc is not None:
        sk = IR.program_hash(sc)
        if sk not in state["schema_keys"]:
            state["schema_keys"].add(sk)
            state["lifted_schemas"].append(sc)
    return entry


def attempt_discovery_v2(
    task: dict,
    state: dict[str, Any],
    mech: dict[str, Any],
    budget_ops: int,
    rng: random.Random,
    mutate_state: bool = True,
    gen: int = 0,
) -> dict[str, Any]:
    """Run CAIN_ADAPTIVE_DISCOVERY_STREAM_V2 on a single black-box task.
    Strictly charges EVERY IR execution to `total_ops`.
    """
    dom = task["domain"]
    out_type = task["out_type"]
    train = task["train"]
    val = task["val"]
    adv = task["adv"]
    x0, y0 = train[0]

    total_ops = 0
    val_ops_acc = 0
    cands_tested = 0
    dups_skipped = 0
    winning_prog = None
    winning_val = None
    winning_strategy = None
    new_subprims: list[dict] = []

    use_diag = bool(mech.get("use_adaptive_diagnosis", True))
    diag_mode = "full" if use_diag else "no_diagnosis"
    features = DIAG.observe_io_features(task, state["library"]) if use_diag else {
        "domain": dom, "out_type": out_type, "sig_key": f"out={out_type}",
        "is_binary": False, "non_neg": False, "bounded_by_len": False,
        "mono_nondec": False, "min_val": 0, "has_sentinel": False,
    }
    hyp = DIAG.hypothesize_missing_capability(features, diag_mode, {}, 0.0, rng)
    ds = float(mech.get("diag_prior_strength", 0.85))
    noise = float(mech.get("diag_noise", 0.15))
    sw = mech.get("strategy_weights", {})

    inventor = AutonomousPrimitiveInventor(strategy_weights=sw)

    # ------------------------------------------------------------------
    # STAGE 1: Fast Cached Direct Combinators over existing library
    # (Only costs ~2-10 ops when library already has vec primitives!)
    # ------------------------------------------------------------------
    dom_vec_prims = [e["program"] for e in state["library"] if e["domain"] == dom and e["out_type"] == "list"]
    cached_lib_z0: list[tuple[dict, list[int]]] = []

    if mech.get("use_cached_direct_combinators", True) and dom_vec_prims and total_ops < budget_ops:
        for p1 in dom_vec_prims:
            if total_ops >= budget_ops:
                break
            total_ops += 1
            try:
                z0 = IR.run_micro_program(p1, x0)
                if isinstance(z0, list):
                    cached_lib_z0.append((p1, z0))
            except Exception:
                pass

        # Test direct zero-stage2 combinators on cached z0
        direct_candidates: list[dict] = []
        if dom == "graph":
            if out_type == "int":
                for p1, z0 in cached_lib_z0:
                    _, vals0, _ = x0
                    if sum(v for m, v in zip(z0, vals0) if m == 1) == y0:
                        direct_candidates.append({"kind": "TWO_STAGE_COMP", "stage1": p1, "combiner": "emit_mask_sum_vals"})
                    if sum(di * v for di, v in zip(z0, vals0) if di < 99) == y0:
                        direct_candidates.append({"kind": "TWO_STAGE_COMP", "stage1": p1, "combiner": "emit_weighted_vals"})
                    far = [v for di, v in zip(z0, vals0) if 3 <= di < 99]
                    if (max(far) if far else -999) == y0:
                        direct_candidates.append({"kind": "TWO_STAGE_COMP", "stage1": p1, "combiner": "emit_ge3_max_vals"})
            else:
                for i, (p1, z1) in enumerate(cached_lib_z0):
                    for j, (p2, z2) in enumerate(cached_lib_z0):
                        if i != j and len(z1) == len(z2) == len(y0) and [a - b for a, b in zip(z1, z2)] == y0:
                            direct_candidates.append({"kind": "TWO_STAGE_COMP", "stage1": p1, "stage1b": p2, "combiner": "emit_diff_two_prims"})
        else:
            seq0, _ = x0
            if out_type == "list":
                for p1, z0 in cached_lib_z0:
                    if len(z0) == len(seq0) and [abs(a - b) for a, b in zip(seq0, z0)] == y0:
                        direct_candidates.append({"kind": "TWO_STAGE_COMP", "stage1": p1, "combiner": "emit_abs_x_minus_z"})
                for i, (p1, z1) in enumerate(cached_lib_z0):
                    for j, (p2, z2) in enumerate(cached_lib_z0):
                        if i != j and len(z1) == len(z2) == len(y0) and [a - b for a, b in zip(z1, z2)] == y0:
                            direct_candidates.append({"kind": "TWO_STAGE_COMP", "stage1": p1, "stage1b": p2, "combiner": "emit_diff_two_prims"})
            else:
                for p1, z0 in cached_lib_z0:
                    if len(z0) == len(seq0) and (max(b - a for a, b in zip(seq0, z0)) if seq0 else 0) == y0:
                        direct_candidates.append({"kind": "TWO_STAGE_COMP", "stage1": p1, "combiner": "emit_max_z_minus_x"})

        for cand in direct_candidates:
            if total_ops >= budget_ops:
                break
            cands_tested += 1
            ok = True
            for x, y in train[1:]:
                total_ops += 1
                try:
                    if IR.run_micro_program(cand, x) != y:
                        ok = False
                        break
                except Exception:
                    ok = False
                    break
            if ok:
                vr = validate_candidate_primitive(cand, dom, state["lib_sigs"], val, adv)
                total_ops += vr["val_ops"]
                val_ops_acc += vr["val_ops"]
                if vr["valid"]:
                    winning_prog, winning_val, winning_strategy = cand, vr, "cached_direct_combinator"
                    break

    # ------------------------------------------------------------------
    # STAGE 2: Canonical + Structurally Pruned Single-Stage Search (Top Slice)
    # ------------------------------------------------------------------
    s1_tail: list[dict] = []
    if winning_prog is None and total_ops < budget_ops:
        raw_s1 = IR.enumerate_single_stage_space(dom, out_type)
        if mech.get("use_ast_dedup", True):
            s1_cands = canonical_single_stage(dom, out_type)
            dups_skipped += len(raw_s1) - len(s1_cands)
        else:
            s1_cands = list(raw_s1)

        if mech.get("use_structural_pruning", True):
            s1_cands = structural_pruned_candidates(s1_cands, train, dom, out_type)
            if dom == "graph":
                fp_only = [p for p in s1_cands if p["kind"] == "FIXPOINT_ITER"]
                if fp_only:
                    s1_cands = fp_only

        if use_diag:
            s1_cands.sort(key=lambda p: -score_candidate_blackbox(p, features, hyp, ds, rng, noise, sw))
        else:
            rng.shuffle(s1_cands)

        # First run top slice of single-stage so composed tasks don't waste ops in S1 tail
        frac_s1 = float(mech.get("stage1_budget_frac", 0.42))
        top_n = max(210, int(len(s1_cands) * frac_s1)) if (dom_vec_prims or mech.get("use_subgoal_stage1", True)) else len(s1_cands)
        s1_head, s1_tail = s1_cands[:top_n], s1_cands[top_n:]

        order = list(range(len(train)))
        use_cegis = bool(mech.get("use_cegis_promotion", True))
        for prog in s1_head:
            if total_ops >= budget_ops:
                break
            cands_tested += 1
            ok = True
            for pos, idx in enumerate(order):
                x, y = train[idx]
                total_ops += 1
                try:
                    if IR.run_micro_program(prog, x) != y:
                        ok = False
                        if use_cegis and pos > 0:
                            order[pos], order[pos - 1] = order[pos - 1], order[pos]
                        break
                except Exception:
                    ok = False
                    break
            if not ok:
                continue
            vr = validate_candidate_primitive(prog, dom, state["lib_sigs"], val, adv)
            total_ops += vr["val_ops"]
            val_ops_acc += vr["val_ops"]
            if vr["valid"]:
                winning_prog, winning_val, winning_strategy = prog, vr, "canonical_single_stage"
                break

    # ------------------------------------------------------------------
    # STAGE 3: Cached Residual-Diagnosed Round-Robin Piped Two-Stage
    # ------------------------------------------------------------------
    if winning_prog is None and dom != "graph" and dom_vec_prims and total_ops < budget_ops:
        if mech.get("use_cached_piped_stage2", True):
            if not cached_lib_z0:
                for p1 in dom_vec_prims:
                    if total_ops >= budget_ops:
                        break
                    total_ops += 1
                    try:
                        z0 = IR.run_micro_program(p1, x0)
                        if isinstance(z0, list):
                            cached_lib_z0.append((p1, z0))
                    except Exception:
                        pass

            seq0, param0 = x0
            pipe_combs = ("pipe_direct", "pipe_x_minus_z", "pipe_z_minus_x") if out_type == "list" else (
                "pipe_direct", "pipe_x_minus_z", "pipe_above_half_z"
            )
            s2_emits = ("vec",) if out_type == "list" else ("last", "max_vec", "sum_vec")
            s2_base = []
            seen_s2 = set()
            for ftag, otag, ast in IR.SEQ_STEP_TEMPLATES:
                inits = ("const_0", "first_x") if otag in ("max", "min", "ewma_100") else ("const_0",)
                for init in inits:
                    for em in s2_emits:
                        p_s2 = {
                            "kind": "SEQ_SCAN", "init": init, "step_ast": ast,
                            "emit": em, "family_tag": ftag, "step_tag": otag,
                        }
                        ck = canonical_ast_key(p_s2)
                        if ck not in seen_s2:
                            seen_s2.add(ck)
                            s2_base.append(p_s2)

            channels: list[tuple[dict, str, tuple, list[dict]]] = []
            seen_mid0: set[tuple] = set()
            for p1, z0 in cached_lib_z0:
                if len(z0) != len(seq0):
                    continue
                for comb in pipe_combs:
                    if comb == "pipe_direct":
                        mid0 = (z0, param0)
                    elif comb == "pipe_x_minus_z":
                        mid0 = ([a - b for a, b in zip(seq0, z0)], param0)
                    elif comb == "pipe_z_minus_x":
                        mid0 = ([b - a for a, b in zip(seq0, z0)], param0)
                    else:
                        mid0 = ([1 if a >= (b // 2) else 0 for a, b in zip(seq0, z0)], 0)
                    mkey = (tuple(mid0[0]), mid0[1])
                    if mkey in seen_mid0:
                        dups_skipped += len(s2_base)
                        continue
                    seen_mid0.add(mkey)

                    mid_is_bin = all(v in (0, 1) for v in mid0[0])
                    ch_pool = [p for p in s2_base if (not mid_is_bin or p.get("family_tag") in ("cond_run", "accum"))]
                    if use_diag:
                        def _ch_score(s2p, _bin=mid_is_bin):
                            sc = score_candidate_blackbox(s2p, features, hyp, ds, rng, noise, sw)
                            if _bin and s2p.get("family_tag") == "cond_run":
                                sc *= 4.0
                            return -sc
                        ranked_s2 = sorted(ch_pool, key=_ch_score)
                    else:
                        ranked_s2 = list(ch_pool)
                        rng.shuffle(ranked_s2)
                    channels.append((p1, comb, mid0, ranked_s2))

            slice_sz = 12
            max_len = max((len(ch[3]) for ch in channels), default=0)
            s3_budget = min(budget_ops - total_ops, max(240, int(budget_ops * 0.45)))
            s3_ops = 0
            for offset in range(0, max_len, slice_sz):
                if winning_prog is not None or s3_ops >= s3_budget or total_ops >= budget_ops:
                    break
                for p1, comb, mid0, ranked_s2 in channels:
                    if winning_prog is not None or s3_ops >= s3_budget or total_ops >= budget_ops:
                        break
                    for s2 in ranked_s2[offset:offset + slice_sz]:
                        if s3_ops >= s3_budget or total_ops >= budget_ops:
                            break
                        cands_tested += 1
                        s3_ops += 1
                        total_ops += 1
                        try:
                            if IR.run_micro_program(s2, mid0) != y0:
                                continue
                        except Exception:
                            continue
                        cand = {"kind": "TWO_STAGE_COMP", "stage1": p1, "combiner": comb, "stage2": s2}
                        ok = True
                        for x, y in train[1:]:
                            s3_ops += 1
                            total_ops += 1
                            try:
                                if IR.run_micro_program(cand, x) != y:
                                    ok = False
                                    break
                            except Exception:
                                ok = False
                                break
                        if ok:
                            vr = validate_candidate_primitive(cand, dom, state["lib_sigs"], val, adv)
                            total_ops += vr["val_ops"]
                            val_ops_acc += vr["val_ops"]
                            if vr["valid"]:
                                winning_prog, winning_val, winning_strategy = cand, vr, "cached_piped_stage2"
                                break
        else:
            two = IR.enumerate_two_stage_space(dom, out_type, state["library"], rng, cap=500)
            for cand in two:
                if total_ops >= budget_ops:
                    break
                cands_tested += 1
                ok = True
                for x, y in train:
                    total_ops += 1
                    try:
                        if IR.run_micro_program(cand, x) != y:
                            ok = False
                            break
                    except Exception:
                        ok = False
                        break
                if ok:
                    vr = validate_candidate_primitive(cand, dom, state["lib_sigs"], val, adv)
                    total_ops += vr["val_ops"]
                    val_ops_acc += vr["val_ops"]
                    if vr["valid"]:
                        winning_prog, winning_val, winning_strategy = cand, vr, "uncached_two_stage"
                        break

    # ------------------------------------------------------------------
    # STAGE 3.5: Autonomous Semantic Decomposition (p2 = z - y / z + y)
    # ------------------------------------------------------------------
    if winning_prog is None and mech.get("use_semantic_decomposition", True) and out_type == "list" and total_ops < budget_ops:
        rem = budget_ops - total_ops
        sd_res = inventor.invent_via_semantic_decomposition(task, state, rem, rng, mutate_state=mutate_state, gen=gen)
        total_ops += sd_res["ops"]
        new_subprims.extend(sd_res.get("new_subprimitives", []))
        if sd_res["solved"]:
            winning_prog = sd_res["program"]
            winning_val = sd_res["val_res"]
            winning_strategy = sd_res["strategy"]
            val_ops_acc += winning_val["val_ops"]

    # ------------------------------------------------------------------
    # STAGE 4: Promoted Reusable Multi-Stage Primitive Composition (Depth-3!)
    # ------------------------------------------------------------------
    if winning_prog is None and mech.get("use_promoted_multistage", True) and total_ops < budget_ops:
        rem = min(140, budget_ops - total_ops)
        pm_res = inventor.invent_via_promoted_multistage(task, state, rem, rng, mutate_state=mutate_state, gen=gen)
        total_ops += pm_res["ops"]
        new_subprims.extend(pm_res.get("new_subprimitives", []))
        if pm_res["solved"]:
            winning_prog = pm_res["program"]
            winning_val = pm_res["val_res"]
            winning_strategy = pm_res["strategy"]
            val_ops_acc += winning_val["val_ops"]

    # ------------------------------------------------------------------
    # STAGE 4.5: Remaining Canonical Single-Stage Tail (if not yet solved)
    # ------------------------------------------------------------------
    if winning_prog is None and s1_tail and total_ops < budget_ops:
        order = list(range(len(train)))
        use_cegis = bool(mech.get("use_cegis_promotion", True))
        for prog in s1_tail:
            if total_ops >= budget_ops:
                break
            cands_tested += 1
            ok = True
            for pos, idx in enumerate(order):
                x, y = train[idx]
                total_ops += 1
                try:
                    if IR.run_micro_program(prog, x) != y:
                        ok = False
                        if use_cegis and pos > 0:
                            order[pos], order[pos - 1] = order[pos - 1], order[pos]
                        break
                except Exception:
                    ok = False
                    break
            if not ok:
                continue
            vr = validate_candidate_primitive(prog, dom, state["lib_sigs"], val, adv)
            total_ops += vr["val_ops"]
            val_ops_acc += vr["val_ops"]
            if vr["valid"]:
                winning_prog, winning_val, winning_strategy = prog, vr, "canonical_single_stage_tail"
                break

    # ------------------------------------------------------------------
    # STAGE 5: Quotiented Autonomous Sub-Goal Stage-1 List Primitive Invention
    # ------------------------------------------------------------------
    if winning_prog is None and mech.get("use_subgoal_stage1", True) and total_ops < budget_ops:
        rem = budget_ops - total_ops
        sg_res = inventor.invent_via_subgoal_stage1(
            task, state, rem, rng, virt_k=int(mech.get("virt_k", 10)), mutate_state=mutate_state, gen=gen
        )
        total_ops += sg_res["ops"]
        new_subprims.extend(sg_res.get("new_subprimitives", []))
        if sg_res["solved"]:
            winning_prog = sg_res["program"]
            winning_val = sg_res["val_res"]
            winning_strategy = sg_res["strategy"]
            val_ops_acc += winning_val["val_ops"]

    # Final untouched held-out test verification
    test_passed = False
    false_positive = False
    if winning_prog is not None:
        test_passed = E.evaluate_on_test({"program": winning_prog}, task)
        if not test_passed:
            false_positive = True

    if mutate_state:
        t = state["totals"]
        t["search_ops"] += max(0, total_ops - val_ops_acc)
        t["val_ops"] += val_ops_acc
        t["cands_tested"] += cands_tested
        t["dups_skipped"] += dups_skipped
        t["subprimitives_invented"] += len(new_subprims)
        state["invented_subprimitives"].extend(new_subprims)
        if winning_prog is not None:
            t["inventions_admitted"] += 1
            t["strategy_wins"][winning_strategy] += 1
            if false_positive:
                t["false_positives"] += 1
            _record_admitted(state, task, winning_prog, winning_val, winning_strategy, total_ops, gen, test_passed)

    return {
        "solved": bool(winning_prog is not None and test_passed),
        "admitted": winning_prog is not None,
        "false_positive": false_positive,
        "total_ops": total_ops,
        "val_ops": val_ops_acc,
        "cands_tested": cands_tested,
        "dups_skipped": dups_skipped,
        "strategy": winning_strategy,
        "program": winning_prog,
        "new_subprimitives": new_subprims,
    }


def run_v2_for_seed(seed: int, mech: dict[str, Any], gens: int = 10,
                    base_budget: int = E.BASE_EVAL_BUDGET * 3,
                    arm_name: str = "STREAM_V2",
                    single_gen_only: bool = False) -> dict[str, Any]:
    """Run STREAM_V2 across the EXACT same KSR-81R curriculum, final evaluation (30 tasks),
    and unseen dynamic transfer domain (10 tasks) with 100% honest full-ledger op accounting."""
    t0 = time.perf_counter()
    state = fresh_v2_state()
    gen_rows = []

    active_gens = 1 if single_gen_only else gens
    for gen in range(1, gens + 1):
        cur = E.draw_generation_curriculum(seed, gen, gens)
        dev_solved = 0
        dev_ops = 0

        if gen <= active_gens:
            for task in cur["dev"]:
                m, r_ops = E.try_solve_with_existing(task, state["library"])
                dev_ops += r_ops
                state["totals"]["full_ops"] += r_ops
                state["totals"]["dev_ops"] += r_ops
                if m is not None and E.evaluate_on_test(m, task):
                    dev_solved += 1
                    continue
                r = attempt_discovery_v2(
                    task, state, mech, base_budget,
                    random.Random(f"v2|inv|{seed}|{arm_name}|g{gen}|{task['task_id']}"),
                    mutate_state=True, gen=gen,
                )
                dev_ops += r["total_ops"]
                state["totals"]["full_ops"] += r["total_ops"]
                state["totals"]["dev_ops"] += r["total_ops"]
                if r["solved"]:
                    dev_solved += 1

        # Fresh tasks (non-mutating evaluation, charged to full_ops!)
        fresh_solved = 0
        fresh_ops = 0
        for task in cur["fresh"]:
            m, r_ops = E.try_solve_with_existing(task, state["library"])
            fresh_ops += r_ops
            state["totals"]["full_ops"] += r_ops
            state["totals"]["fresh_ops"] += r_ops
            if m is not None and E.evaluate_on_test(m, task):
                fresh_solved += 1
                continue
            r = attempt_discovery_v2(
                task, state, mech, base_budget,
                random.Random(f"v2|fresh|{seed}|{arm_name}|g{gen}|{task['task_id']}"),
                mutate_state=False, gen=gen,
            )
            fresh_ops += r["total_ops"]
            state["totals"]["full_ops"] += r["total_ops"]
            state["totals"]["fresh_ops"] += r["total_ops"]
            if r["solved"]:
                fresh_solved += 1

        gen_rows.append({
            "gen": gen,
            "dev_solve_rate": dev_solved / max(1, len(cur["dev"])),
            "fresh_solve_rate": fresh_solved / max(1, len(cur["fresh"])),
            "library_size": len(state["library"]),
            "promoted_reducers": len(state["promoted_reducers"]),
            "dev_ops": dev_ops,
            "fresh_ops": fresh_ops,
        })

    # Final untouched evaluation on ALL 30 train-domain tasks (exact same seeds/instances as KSR-81R!)
    final_solved = 0
    final_t34_solved = 0
    final_t34_n = 0
    final_ops = 0
    final_task_map = {}

    for dom in E.TRAIN_DOMAINS:
        for spec in D.TASKS_BY_DOMAIN[dom]:
            inst = D.build_task_instance(spec["id"], seed + 70000, "final_eval")
            m, r_ops = E.try_solve_with_existing(inst, state["library"])
            final_ops += r_ops
            state["totals"]["full_ops"] += r_ops
            state["totals"]["final_ops"] += r_ops
            solved = False
            if m is not None and E.evaluate_on_test(m, inst):
                solved = True
            else:
                r2 = attempt_discovery_v2(
                    inst, state, mech, base_budget,
                    random.Random(f"v2|final|{seed}|{arm_name}|{spec['id']}"),
                    mutate_state=False, gen=gens,
                )
                final_ops += r2["total_ops"]
                state["totals"]["full_ops"] += r2["total_ops"]
                state["totals"]["final_ops"] += r2["total_ops"]
                solved = r2["solved"]
            final_task_map[spec["id"]] = solved
            if solved:
                final_solved += 1
            if spec["tier"] in (3, 4):
                final_t34_n += 1
                if solved:
                    final_t34_solved += 1

    # Unseen 4th-domain transfer (`dynamic`, 10 tasks — starts with EMPTY dynamic library!)
    t_state = fresh_v2_state()
    t_state["promoted_reducers"] = copy.deepcopy(state["promoted_reducers"])
    t_state["promoted_hashes"] = set(state["promoted_hashes"])
    t_state["lifted_schemas"] = copy.deepcopy(state["lifted_schemas"])
    t_state["schema_keys"] = set(state["schema_keys"])

    dyn = D.TASKS_BY_DOMAIN[E.TRANSFER_DOMAIN]
    t_solved = 0
    t_ops = 0
    transfer_task_map = {}
    for spec in [s for s in dyn if s["tier"] in (1, 2)] + [s for s in dyn if s["tier"] in (3, 4)]:
        inst = D.build_task_instance(spec["id"], seed + 90000, "transfer_dyn")
        m, r_ops = E.try_solve_with_existing(inst, t_state["library"])
        t_ops += r_ops
        state["totals"]["full_ops"] += r_ops
        state["totals"]["transfer_ops"] += r_ops
        solved = False
        if m is not None and E.evaluate_on_test(m, inst):
            solved = True
        else:
            r2 = attempt_discovery_v2(
                inst, t_state, mech, base_budget,
                random.Random(f"v2|transfer|{seed}|{arm_name}|{spec['id']}"),
                mutate_state=True, gen=gens + 1,
            )
            t_ops += r2["total_ops"]
            state["totals"]["full_ops"] += r2["total_ops"]
            state["totals"]["transfer_ops"] += r2["total_ops"]
            solved = r2["solved"]
        transfer_task_map[spec["id"]] = solved
        if solved:
            t_solved += 1

    wall_s = round(time.perf_counter() - t0, 3)
    all_rate = final_solved / 30.0
    t34_rate = final_t34_solved / max(1, final_t34_n)
    tr_rate = t_solved / len(dyn)
    tot = state["totals"]
    return {
        "name": arm_name,
        "seed": seed,
        "final_all_solve_rate": round(all_rate, 6),
        "final_tier34_solve_rate": round(t34_rate, 6),
        "transfer_dynamic_rate": round(tr_rate, 6),
        "full_ops": tot["full_ops"],
        "dev_ops": tot["dev_ops"],
        "fresh_ops": tot["fresh_ops"],
        "final_ops": tot["final_ops"],
        "transfer_ops": tot["transfer_ops"],
        "cands_tested": tot["cands_tested"],
        "dups_skipped": tot["dups_skipped"],
        "inventions_admitted": tot["inventions_admitted"],
        "subprimitives_invented": tot["subprimitives_invented"] + t_state["totals"]["subprimitives_invented"],
        "false_positives": tot["false_positives"] + t_state["totals"]["false_positives"],
        "strategy_wins": dict(tot["strategy_wins"]),
        "wall_seconds": wall_s,
        "final_task_map": final_task_map,
        "transfer_task_map": transfer_task_map,
        "gen_rows": gen_rows,
        "invented_subprimitives": state["invented_subprimitives"] + t_state["invented_subprimitives"],
        "library_size": len(state["library"]),
    }


if __name__ == "__main__":
    # Quick smoke test on 2 dev seeds
    for sd in (100001, 100002):
        r = run_v2_for_seed(sd, STREAM_V2_FULL, gens=10, base_budget=E.BASE_EVAL_BUDGET * 3)
        print(
            f"seed={sd} solve={r['final_all_solve_rate']:.4f} t34={r['final_tier34_solve_rate']:.4f} "
            f"tr={r['transfer_dynamic_rate']:.4f} full_ops={r['full_ops']} "
            f"eff={r['final_all_solve_rate']/(r['full_ops']/1000):.4f}/1k "
            f"subprims={r['subprimitives_invented']} fp={r['false_positives']} wall={r['wall_seconds']}s"
        )
        missed = [k for k, v in r["final_task_map"].items() if not v]
        missed_tr = [k for k, v in r["transfer_task_map"].items() if not v]
        print("  missed train:", missed, "missed transfer:", missed_tr, "wins:", r["strategy_wins"])
