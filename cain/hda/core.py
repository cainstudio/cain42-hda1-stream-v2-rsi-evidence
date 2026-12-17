"""HDA-1 core: run the frozen KSR-81R engine with a fixed (static) procedure.

A static arm is the HUMAN_DESIGNED_META engine arm with META.HUMAN_DESIGNED_PROC
replaced by the given procedure. No meta-improvement step runs for this arm, so the
only difference between static arms is the procedure. Budget multiplier is fixed at 3
for every static arm (same as the human arm in CAIN-43).
"""
from __future__ import annotations
import hashlib, itertools, json, sys
sys.path.insert(0, "/root/cain-studio-platform")
from cain.ksr81r import engine as E, meta as M
from cain.hda import mechanisms as MECH
MECH.install()

MULT = 3
LEVERS = {
    "screening_mode": ["full_eval", "fail_fast_1ex"],
    "dedup_semantics": [False, True],
    "diag_prior_strength": [0.25, 0.55, 0.65, 0.85],
    "memory_boost": [0.0, 0.25, 0.5, 1.0],
    "use_lifted_schemas": [False, True],
    "compose_budget_frac": [0.15, 0.35, 0.5],
    "adv_screen_first": [False, True],
}
HUMAN = dict(M.HUMAN_DESIGNED_PROC)
DEFAULT = dict(M.DEFAULT_META_PROC)


def proc_key(p):
    return "|".join(f"{k}={p[k]}" for k in sorted(LEVERS))


def grid():
    ks = sorted(LEVERS)
    for vals in itertools.product(*(LEVERS[k] for k in ks)):
        yield dict(zip(ks, vals))


def ablations():
    """Human design with exactly one lever reverted to the CAIN-42 default."""
    out = {"HUMAN": dict(HUMAN), "DEFAULT": dict(DEFAULT)}
    for k in LEVERS:
        if HUMAN[k] != DEFAULT[k]:
            p = dict(HUMAN); p[k] = DEFAULT[k]; out[f"HUMAN_minus_{k}"] = p
    return out


def dev_seeds(tag, n):
    out, i = [], 0
    while len(out) < n:
        s = int.from_bytes(hashlib.sha256(f"hda-dev|{tag}|{i}".encode()).digest()[:4], "big") % 90000 + 100000
        if s not in out: out.append(s)
        i += 1
    return out


# Full compute ledger. The engine's eval_ops_total omits the search spent on fresh
# tasks and on the final evaluation; this counter charges every evaluation in the run.
_FULL = {"ops": 0}
_ORIG_INV, _ORIG_EXIST = E.attempt_invention, E.try_solve_with_existing


def _inv(*a, **k):
    r = _ORIG_INV(*a, **k); _FULL["ops"] += r["total_ops"]; return r


def _exist(*a, **k):
    m, ops = _ORIG_EXIST(*a, **k); _FULL["ops"] += ops; return m, ops


E.attempt_invention, E.try_solve_with_existing = _inv, _exist


def run_static(args):
    name, proc, seed = args
    M.HUMAN_DESIGNED_PROC.clear(); M.HUMAN_DESIGNED_PROC.update(proc)
    _FULL["ops"] = 0
    r = E.run_arm_for_seed(seed, "HUMAN_DESIGNED_META", gens=10, base_budget=E.BASE_EVAL_BUDGET * MULT)
    s = r["summary"]
    return {"name": name, "seed": seed, "proc": proc,
            "final_all_solve_rate": s["final_all_solve_rate"], "eval_ops_total": s["eval_ops_total"],
            "transfer_dynamic_rate": s["transfer_dynamic_rate"], "full_ops": _FULL["ops"], "final_tier34_solve_rate": s["final_tier34_solve_rate"],
            "false_positives": s["false_positives"], "inventions_admitted": s["inventions_admitted"]}
