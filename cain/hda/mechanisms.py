"""AI-designed candidate-stream mechanisms for HDA-1 (Claude-designed, 2026-12-11).

Diagnosis (artifacts/hda/dev): the human-designed procedure almost never fails at its
eval budget; it fails because its candidate stream ends first (hard cap 500, only 280
sampled two-stage compositions) while budget is left unspent.

BUDGET_FILLED stream: same diagnosis-weighted priority, same lifted-first slice, same
compose interleave, but (1) no 500 cap, (2) the full single-stage space, (3) up to
`two_cap` two-stage compositions instead of 280. The search loop in the frozen engine
still stops at the same eval-op budget and charges every evaluation identically.
It never reads task['test'], task['val'] or task['adv'] to build or order candidates.
"""
from __future__ import annotations
import random
from cain.ksr81r import engine as E, micro_ir as IR

_ORIG_STREAM = E.build_candidate_stream


def budget_filled_stream(task, state, proc, hyp, rng: random.Random):
    if proc.get("stream_mode") != "budget_filled":
        return _ORIG_STREAM(task, state, proc, hyp, rng)
    dom, out_type = task["domain"], task["out_type"]
    ds = float(proc["diag_prior_strength"])
    mem = set(hyp.get("memory_templates", []))
    single = IR.enumerate_single_stage_space(dom, out_type)
    two = IR.enumerate_two_stage_space(dom, out_type, state["library"], rng, cap=int(proc.get("two_cap", 2000)))
    virt = []
    if proc.get("virtual_stage1"):
        # Sub-goal composition: candidate first stages also come from the single-stage
        # list space (not only already-invented library primitives). Ranked by the same
        # diagnosis prior; non-graph domains keep only the top `virt_k` first stages.
        have = {IR.program_hash(e["program"]) for e in state["library"]}
        s1l = [p for p in IR.enumerate_single_stage_space(dom, "list") if IR.program_hash(p) not in have]
        s1l.sort(key=lambda p: -E._candidate_priority(p, hyp, ds, mem, rng))
        if dom != "graph":
            s1l = s1l[: int(proc.get("virt_k", 8))]
        pseudo = [{"program": p, "domain": dom, "out_type": "list"} for p in s1l]
        vv = IR.enumerate_two_stage_space(dom, out_type, pseudo, rng, cap=10 ** 6)
        rank = {IR.program_hash(p): i for i, p in enumerate(s1l)}
        vv.sort(key=lambda c: (rank.get(IR.program_hash(c["stage1"]), 10 ** 6), -E._candidate_priority(c, hyp, ds, mem, rng)))
        virt = vv
    lifted = []
    if proc.get("use_lifted_schemas") and state["lifted_schemas"]:
        for sc in state["lifted_schemas"][-12:]:
            lifted.extend(IR.instantiate_from_lifted_schema(sc, dom, out_type, state["library"], rng))
    pr = lambda p: -E._candidate_priority(p, hyp, ds, mem, rng)
    s1, s2, sl = sorted(single, key=pr), sorted(two, key=pr), sorted(lifted, key=pr)
    frac = float(proc["compose_budget_frac"]) if s2 else 0.0
    s2 = s2 + virt
    if s2 and not frac:
        frac = float(proc["compose_budget_frac"])
    out = list(sl[:40]); i = j = 0
    while i < len(s1) or j < len(s2):
        if j < len(s2) and (i >= len(s1) or rng.random() < frac):
            out.append(s2[j]); j += 1
        else:
            out.append(s1[i]); i += 1
    return out


def install():
    E.build_candidate_stream = budget_filled_stream
