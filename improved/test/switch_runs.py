"""Each switch alternative runs on the made-up files (they say nothing about the study). usage: python3 test/switch_runs.py <inputs>"""
import os, sys, importlib
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "code"))
import settings as S, pipeline as P
ALTS = [("LOG_BASE", "10"), ("IDLE_TIME", "active"), ("NONCOMPLETERS", "drop"), ("SE_TYPE", "HC1"), ("SE_TYPE", "HC3"),
        ("CI_TYPE", "normal"), ("BLANK_AREA", "missing"), ("CONSTANT", False), ("TTEST_SAMPLE", "all")]
for k, v in [(None, None)] + ALTS:
    importlib.reload(S); importlib.reload(P)
    if k: setattr(S, k, v)
    rows, _ = P.build(sys.argv[1]); res, _ = P.fit(rows, S.MODELS[S.MAIN_MODEL]); j = res["names"].index("ExpCon")
    tt = P.welch(rows)
    print(f"RUNS\t{k or 'defaults'}={v}\tN {res['n']}\tExpCon {res['b'][j]:.4f} se {res['se'][j]:.4f}\tWelch N {tt['n_AI']+tt['n_noAI']}")
