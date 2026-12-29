"""Tests T1 to T4 of log/frozen.txt.  usage: python3 test/run_tests.py <made-up inputs folder> <scratch folder>
T1 counts; T2 an independent version (pandas + statsmodels, nothing imported from code/); T3 planted errors that must fail;
T4 the moments check: Model 2 from the means, SDs and correlations printed in Table I. Printed values live here only."""
import os
import shutil
import subprocess
import sys

import numpy as np
import pandas as pd
import statsmodels.api as sm

HERE = os.path.dirname(os.path.abspath(__file__))
CODE = os.path.join(os.path.dirname(HERE), "code")
CHECKS = []


def check(name, ours, target, ok):
    CHECKS.append(f"{'PASSED' if ok else 'FAILED'}\t{name}\tours={ours}\ttarget={target}")
    return ok


def independent(inp):
    """Rebuild the Model 2 variables from the frozen note alone and fit with statsmodels (classical s.e.)."""
    a = pd.read_csv(os.path.join(inp, "assignment.csv"))
    q = pd.read_csv(os.path.join(inp, "pretask_questionnaire.csv"), keep_default_na=False, dtype=str)
    lv = pd.read_csv(os.path.join(inp, "levels.csv"))
    ev = pd.read_csv(os.path.join(inp, "telemetry_events.csv"))
    ev["ts"] = pd.to_datetime(ev["timestamp"], format="ISO8601")
    start = ev[ev.event == "workspace_created"].groupby("participant_id").ts.min()
    end = ev.groupby("participant_id").ts.max()
    mins = ((end - start).dt.total_seconds() / 60).rename("minutes")
    high = {"A few times a week", "Daily", "Several times a day"}
    area_cols = [c for c in q.columns if c.startswith("ai_freq_")]
    q["NbrHighFreqAreas"] = q[area_cols].isin(high).sum(axis=1)
    q["AvgProgHrsDay"] = q.coding_hours_per_day.str.extract(r"(\d+)")[0].astype(int).ge(5).astype(int)
    q["TopLangCpp"] = q.top_languages.apply(lambda s: np.nan if s == "" else float("C++" in s.split(";")))
    d = a.merge(lv, on="participant_id").merge(q, on="participant_id").merge(mins, left_on="participant_id", right_index=True)
    d["ExpCon"] = (d.condition == "AI").astype(int)
    d["LogToT"] = np.log(d.minutes)
    X = sm.add_constant(d[["ExpCon", "AvgProgHrsDay", "level", "NbrHighFreqAreas"]].astype(float))
    return d, sm.OLS(d.LogToT, X).fit()


def run_ours(code_dir, inp, out):
    r = subprocess.run([sys.executable, "-I", os.path.join(code_dir, "run_all.py"), inp, out], capture_output=True, text=True)
    if r.returncode != 0:
        return None
    t = pd.read_csv(os.path.join(out, "table3.tsv"), sep="\t")
    af = pd.read_csv(os.path.join(out, "analysis_file.csv"))
    return t, af


def t1_t2(t, af, ref, tag=""):
    ok = True
    ok &= check(f"T1{tag} N in analysis file", len(af), 96, len(af) == 96)
    ok &= check(f"T1{tag} AI arm", int(af.ExpCon.sum()), 48, af.ExpCon.sum() == 48)
    ok &= check(f"T1{tag} non-completers kept", int((af.completed == 0).sum()), 3, (af.completed == 0).sum() == 3)
    ok &= check(f"T1{tag} TopLangCpp non-missing", int(af.TopLangCpp.notna().sum()), 95, af.TopLangCpp.notna().sum() == 95)
    ok &= check(f"T1{tag} Level range", (af.Level.min(), af.Level.max()), "within 3..7", af.Level.between(3, 7).all())
    ok &= check(f"T1{tag} NbrHighFreqAreas range", (af.NbrHighFreqAreas.min(), af.NbrHighFreqAreas.max()), "within 0..13",
                af.NbrHighFreqAreas.between(0, 13).all())
    m2 = t[t.model == "model2_dev"].set_index("term")
    for ours_name, ref_name in [("Constant", "const"), ("ExpCon", "ExpCon"), ("AvgProgHrsDay", "AvgProgHrsDay"),
                                ("Level", "level"), ("NbrHighFreqAreas", "NbrHighFreqAreas")]:
        ok &= check(f"T2{tag} Model 2 {ours_name} coef", round(m2.estimate[ours_name], 8), round(ref.params[ref_name], 8),
                    abs(m2.estimate[ours_name] - ref.params[ref_name]) < 1e-8)
        ok &= check(f"T2{tag} Model 2 {ours_name} se", round(m2.se[ours_name], 8), round(ref.bse[ref_name], 8),
                    abs(m2.se[ours_name] - ref.bse[ref_name]) < 1e-8)
    ok &= check(f"T2{tag} Model 2 adj R2", round(m2.adj_r2.iloc[0], 8), round(ref.rsquared_adj, 8), abs(m2.adj_r2.iloc[0] - ref.rsquared_adj) < 1e-8)
    return bool(ok)


MUTANTS = {
    "a_hours_cut_at_4": ("pipeline.py", "int(hours >= S.HOURS_CUT)", "int(hours >= S.HOURS_CUT - 1)"),
    "b_once_a_week_high": ("settings.py", 'HIGH_FREQ = ["A few times a week"', 'HIGH_FREQ = ["About once a week", "A few times a week"'),
    "c_arms_swapped": ("pipeline.py", "int(assign[pid] == S.AI_ARM)", "int(assign[pid] != S.AI_ARM)"),
    "d_log10": ("settings.py", 'LOG_BASE = "e"', 'LOG_BASE = "10"'),
    "e_noncompleters_dropped": ("pipeline.py", 'if not completed and S.NONCOMPLETERS == "drop":', "if not completed:"),
    # f and g added at the second check (28 Dec 2026); both passed unseen on the first made-up files.
    "f_time_ends_at_tests_passed": ("pipeline.py", "secs = (max(after) - t0).total_seconds()",
                                    'secs = (max([t for t, e in events if e == "all_tests_passed"] or after) - t0).total_seconds()'),
    "g_levels_merged_by_row_order": ("pipeline.py",
                                     'levels = {r["participant_id"]: r["level"] for r in read_csv(folder, "levels.csv")}',
                                     'levels = dict(zip(sorted(assign), [r["level"] for r in read_csv(folder, "levels.csv")]))'),
}


def moments_check():
    """T4: a 96-row matrix with exactly the Table I moments, through our estimator. Printed values of Tables I and III."""
    sys.path.insert(0, CODE)
    import pipeline as P
    names = ["LogToT", "ExpCon", "AvgProgHrsDay", "Level", "NbrHighFreqAreas"]
    mean = np.array([4.46, 0.50, 0.36, 4.38, 3.30])
    sd = np.array([0.69, 0.50, 0.48, 0.89, 2.73])
    R = np.array([[1, -.21, -.25, -.14, -.06],
                  [-.21, 1, .17, -.02, .12],
                  [-.25, .17, 1, -.21, .13],
                  [-.14, -.02, -.21, 1, .01],
                  [-.06, .12, .13, .01, 1]])
    S = R * np.outer(sd, sd)
    Z = np.random.default_rng(1).normal(size=(96, 5))
    Z -= Z.mean(0)
    Z = Z @ np.linalg.inv(np.linalg.cholesky(np.cov(Z, rowvar=False)).T)
    M = Z @ np.linalg.cholesky(S).T + mean
    assert np.allclose(np.cov(M, rowvar=False), S) and np.allclose(M.mean(0), mean)
    X = np.column_stack([np.ones(96), M[:, 1:]])
    res = P.ols(M[:, 0], X, ["Constant"] + names[1:], se_type="classical", ci_type="t")
    printed = {"Constant": (5.41, 0.37), "ExpCon": (-0.24, 0.14), "AvgProgHrsDay": (-0.38, 0.15), "Level": (-0.16, 0.08),
               "NbrHighFreqAreas": (0.00, 0.03)}
    lines = []
    for i, nm in enumerate(res["names"]):
        for what, val, tgt in [("coef", res["b"][i], printed[nm][0]), ("se", res["se"][i], printed[nm][1])]:
            r2 = round(val, 2) + 0.0
            status = "PASSED" if abs(r2 - tgt) < 1e-9 else ("OFF BY INPUT ROUNDING" if abs(r2 - tgt) < 0.0101 else "FAILED")
            lines.append(f"{status}\tT4 moments Model 2 {nm} {what}\tours={val:.4f}\ttarget={tgt:.2f}")
    for nm, val, tgt in [("adj R2", res["adj_r2"], 0.095), ("model p", res["model_p"], 0.011)]:
        lines.append(f"{'PASSED' if abs(val - tgt) <= 0.005 else 'FAILED'}\tT4 moments Model 2 {nm}\tours={val:.4f}\ttarget={tgt:.3f}")
    j = res["names"].index("ExpCon")
    lines.append(f"INFO\tT4 moments Model 2 ExpCon p and CI\tours=p {res['p'][j]:.3f}, CI {res['lo'][j]:.3f} to {res['hi'][j]:.3f}"
                 f"\ttarget=p 0.086, CI -0.51 to 0.03")
    for se_type in ["HC1", "HC3"]:
        r = P.ols(M[:, 0], X, res["names"], se_type=se_type)
        lines.append(f"INFO\tT4 diagnostic, {se_type} s.e. of ExpCon on the moment matrix (not meaningful for HC: depends on"
                     f" fourth moments of a made-up matrix)\tours={r['se'][j]:.4f}\ttarget=0.14")
    return lines


def main():
    inp, scratch = sys.argv[1], sys.argv[2]
    os.makedirs(scratch, exist_ok=True)
    d, ref = independent(inp)
    base = run_ours(CODE, inp, os.path.join(scratch, "base"))
    ok_base = t1_t2(*base, ref)
    check("T3 base run passes T1 and T2", ok_base, True, ok_base)
    for name, (fn, old, new) in MUTANTS.items():
        cdir = os.path.join(scratch, "mut_" + name, "code")
        shutil.rmtree(os.path.dirname(cdir), ignore_errors=True)
        shutil.copytree(CODE, cdir)
        p = os.path.join(cdir, fn)
        src = open(p).read()
        assert src.count(old) == 1, f"mutation {name} did not find its text"
        open(p, "w").write(src.replace(old, new))
        got = run_ours(cdir, inp, os.path.join(scratch, "mut_" + name, "out"))
        saved = len(CHECKS)
        caught = got is None or not t1_t2(*got, ref, tag=f"[{name}]")
        del CHECKS[saved:]
        check(f"T3 planted error {name} is caught", caught, True, caught)
    CHECKS.extend(moments_check())
    print("\n".join(CHECKS))
    return CHECKS


if __name__ == "__main__":
    main()
