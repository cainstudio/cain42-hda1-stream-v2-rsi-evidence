"""HDA-1 confirmatory run: does an AI-designed procedure beat the human-designed one?

freeze : draw two independent seed sets from drand (public randomness, two different
         rounds), write the preregistration (arms, hypotheses, thresholds, engine and
         mechanism hashes), and get an RFC 3161 timestamp on it BEFORE any run.
run    : refuse unless the timestamp verifies and every hashed file is unchanged; run
         every (arm, seed) exactly once; no optional stopping, no exclusions.
analyze: apply the frozen decision rule to both seed sets.
"""
from __future__ import annotations
import hashlib, json, math, pathlib, statistics as st, subprocess, sys, time, urllib.request
import multiprocessing as mp
sys.path.insert(0, "/root/cain-studio-platform")
from cain.hda import core as C

REPO = pathlib.Path("/root/cain-studio-platform")
ART = REPO / "artifacts/hda"
PRE = ART / "HDA1_PREREGISTRATION.json"
HASHED = ["cain/ksr81r/engine.py", "cain/ksr81r/meta.py", "cain/ksr81r/diagnosis.py",
          "cain/ksr81r/micro_ir.py", "cain/ksr81r/domains.py",
          "cain/hda/core.py", "cain/hda/mechanisms.py", "cain/hda/confirm.py"]
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED"


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def drand(rnd=None):
    u = "https://api.drand.sh/public/latest" if rnd is None else f"https://api.drand.sh/public/{rnd}"
    with urllib.request.urlopen(u, timeout=20) as r:
        return json.loads(r.read())


def seeds_from(randomness, n, lo):
    out, i = [], 0
    b = bytes.fromhex(randomness)
    while len(out) < n:
        s = int.from_bytes(hashlib.sha256(b + i.to_bytes(4, "big")).digest()[:4], "big") % 90000 + lo
        if s not in out: out.append(s)
        i += 1
    return out


def tsr(path):
    q, out = path.with_suffix(".tsq"), path.with_suffix(".tsr")
    subprocess.run(["openssl", "ts", "-query", "-data", str(path), "-sha256", "-cert", "-out", str(q)], check=True)
    for tsa in ("https://timestamp.sectigo.com", "https://timestamp.digicert.com"):
        subprocess.run(["curl", "-sS", "--max-time", "30", "-H", "Content-Type: application/timestamp-query",
                        "--data-binary", f"@{q}", tsa, "-o", str(out)])
        if verify_tsr(path):
            return tsa
    return None


def verify_tsr(path):
    out = path.with_suffix(".tsr")
    if not out.exists():
        return False
    v = subprocess.run(["openssl", "ts", "-verify", "-data", str(path), "-in", str(out),
                        "-CAfile", "/etc/ssl/certs/ca-certificates.crt"], capture_output=True, text=True)
    return "Verification: OK" in v.stdout + v.stderr


def freeze(design_path, n_per_salt):
    design = json.loads(pathlib.Path(design_path).read_text())
    d1 = drand(); time.sleep(31); d2 = drand()
    assert d2["round"] != d1["round"]
    pre = {
        "schema": "cain42.hda1.preregistration.v1", "status_line": STATUS,
        "study": "HDA-1: why the human-designed improver wins, and whether an AI-designed procedure beats it",
        "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "designer_disclosure": ("The challenger procedure was designed by Claude (an AI model) from diagnostics on "
                                "development seeds only. It is a better-designed static procedure, not evidence of "
                                "recursive self-improvement: no CAIN component improved itself in this study."),
        "development_disclosure": design["development"],
        "budget_multiplier": design["budget_multiplier"],
        "arms": design["arms"],
        "primary": design["primary"],
        "secondary": design["secondary"],
        "decision_rule": design["decision_rule"],
        "salts": {
            "A": {"drand_round": d1["round"], "randomness": d1["randomness"], "seeds": seeds_from(d1["randomness"], n_per_salt, 300000)},
            "B": {"drand_round": d2["round"], "randomness": d2["randomness"], "seeds": seeds_from(d2["randomness"], n_per_salt, 400000)},
        },
        "seed_derivation": "SHA256(drand_randomness || uint32_be(i))[:4] mod 90000 + offset (A: 300000, B: 400000)",
        "stopping_rule": "every (arm, seed) runs exactly once; no optional stopping",
        "exclusion_rule": "none",
        "hashed_files": {f: sha(REPO / f) for f in HASHED},
    }
    PRE.write_text(json.dumps(pre, indent=1) + "\n")
    tsa = tsr(PRE)
    (ART / "HDA1_TSA.txt").write_text(f"{tsa}\n")
    print("frozen", sha(PRE), "tsa", tsa)


def job(a):
    name, proc, seed = a
    C.MULT = json.loads(PRE.read_text())["budget_multiplier"]
    return C.run_static((name, proc, seed))


def run():
    pre = json.loads(PRE.read_text())
    if not verify_tsr(PRE):
        raise SystemExit("preregistration timestamp does not verify")
    for f, h in pre["hashed_files"].items():
        if sha(REPO / f) != h:
            raise SystemExit(f"file changed after freeze: {f}")
    t = time.time(); out = {}
    for salt, sd in pre["salts"].items():
        jobs = [(n, a["proc"], s) for n, a in pre["arms"].items() for s in sd["seeds"]]
        with mp.get_context("fork").Pool(6, maxtasksperchild=30) as pool:
            out[salt] = pool.map(job, jobs, chunksize=1)
        print("salt", salt, "done", round(time.time() - t), "s", flush=True)
    (ART / "HDA1_RAW_RESULTS.json").write_text(json.dumps(
        {"schema": "cain42.hda1.raw.v1", "prereg_sha256": sha(PRE), "wall_seconds": round(time.time() - t, 1),
         "rows": out}, indent=1) + "\n")


def tq975(df):
    # two-sided 95% t quantile (one-sided 97.5%); exact table for the dfs we use, else normal
    table = {19: 2.093, 29: 2.045, 39: 2.023, 49: 2.010, 59: 2.001}
    return table.get(df, 1.96)


def paired(a, b):
    d = [x - y for x, y in zip(a, b)]; n = len(d); m = st.fmean(d)
    sd = st.stdev(d); se = sd / math.sqrt(n)
    t = m / se if se else (math.inf if m > 0 else 0.0)
    p1 = 0.5 * math.erfc(t / math.sqrt(2)) if se else (0.0 if m > 0 else 1.0)
    q = tq975(n - 1)
    return {"n": n, "mean": round(m, 6), "sd": round(sd, 6), "se": round(se, 6), "t": round(t, 4),
            "p_one_sided_normal_approx": p1, "ci95": [round(m - q * se, 6), round(m + q * se, 6)]}


def analyze():
    pre = json.loads(PRE.read_text()); raw = json.loads((ART / "HDA1_RAW_RESULTS.json").read_text())
    rule = pre["decision_rule"]; res = {"schema": "cain42.hda1.results.v1", "status_line": STATUS,
                                        "prereg_sha256": sha(PRE), "salts": {}}
    for salt, rows in raw["rows"].items():
        by = {}
        for r in rows: by.setdefault(r["name"], {})[r["seed"]] = r
        seeds = pre["salts"][salt]["seeds"]
        def v(arm, k): return [by[arm][s][k] for s in seeds]
        arms = {a: {"solve": round(st.fmean(v(a, "final_all_solve_rate")), 6),
                    "ops": round(st.fmean(v(a, "eval_ops_total")), 1),
                    "transfer": round(st.fmean(v(a, "transfer_dynamic_rate")), 6),
                    "false_positives": sum(v(a, "false_positives"))} for a in by}
        p = pre["primary"]
        prim = paired(v(p["treatment"], p["metric"]), v(p["control"], p["metric"]))
        ops_ratio = arms[p["treatment"]]["ops"] / arms[p["control"]]["ops"]
        prim["ops_ratio"] = round(ops_ratio, 4)
        prim["pass"] = bool(prim["mean"] >= rule["sesoi"] and prim["ci95"][0] > 0
                            and ops_ratio <= rule["max_ops_ratio"] and arms[p["treatment"]]["false_positives"] == 0)
        sec = []
        for s2 in pre["secondary"]:
            c = paired(v(s2["treatment"], s2["metric"]), v(s2["control"], s2["metric"]))
            c.update({"id": s2["id"], "treatment": s2["treatment"], "control": s2["control"], "metric": s2["metric"]})
            sec.append(c)
        res["salts"][salt] = {"arms": arms, "primary": prim, "secondary": sec}
    res["primary_pass_both_salts"] = all(res["salts"][s]["primary"]["pass"] for s in res["salts"])
    res["verdict"] = rule["pass_verdict"] if res["primary_pass_both_salts"] else rule["fail_verdict"]
    (ART / "HDA1_RESULTS.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps({s: res["salts"][s]["primary"] for s in res["salts"]}, indent=1)); print(res["verdict"])


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "freeze": freeze(sys.argv[2], int(sys.argv[3]))
    elif cmd == "run": run()
    elif cmd == "analyze": analyze()
