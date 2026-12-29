"""One command: python3 code/run_all.py <inputs folder> [<out folder>]
Builds the variables of Paradis et al. (2024) from per-participant records and writes Table III (Models 1 to 3),
the percent effect of AI and the Welch t-test of p. 8. Our code; never run on the authors' data, which are internal to Google."""
import csv
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import settings as S  # noqa: E402
import pipeline as P  # noqa: E402


def main():
    if len(sys.argv) < 2:
        sys.exit("usage: python3 code/run_all.py <inputs folder> [<out folder>]")
    inp = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "out")
    os.makedirs(out, exist_ok=True)
    rows, log = P.build(inp)

    cols = ["participant_id", "minutes", "completed", "LogToT", "ExpCon", "AvgProgHrsDay", "Level",
            "NbrHighFreqAreas", "TopLangCpp", "DataLogExp"]
    with open(os.path.join(out, "analysis_file.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in rows:
            w.writerow({c: ("" if r[c] is None else r[c]) for c in cols})

    lines = []
    with open(os.path.join(out, "table3.tsv"), "w") as f:
        f.write("model\tterm\testimate\tse\tp\tci_low\tci_high\tn\tadj_r2\tmodel_p\n")
        for name, covars in S.MODELS.items():
            res, dropped = P.fit(rows, covars)
            for i, term in enumerate(res["names"]):
                f.write(f"{name}\t{term}\t{res['b'][i]:.10f}\t{res['se'][i]:.10f}\t{res['p'][i]:.6f}\t"
                        f"{res['lo'][i]:.6f}\t{res['hi'][i]:.6f}\t{res['n']}\t{res['adj_r2']:.10f}\t{res['model_p']:.6f}\n")
            lines.append(f"{name}: N = {res['n']} ({dropped} rows dropped for a blank), adj R2 {res['adj_r2']:.3f}, model p {res['model_p']:.3f}")
            if name == S.MAIN_MODEL:
                j = res["names"].index("ExpCon")
                b = res["b"][j]
                main = (f"MAIN ({name}): ExpCon {b:.4f} (se {res['se'][j]:.4f}, p {res['p'][j]:.4f}, 95% CI "
                        f"{res['lo'][j]:.3f} to {res['hi'][j]:.3f}); effect (1-exp(b))*100 = {(1 - math.exp(b)) * 100:.1f} percent less time")
    tt = P.welch(rows)
    lines.append(f"Welch t-test on log time ({S.TTEST_SAMPLE}): t({tt['df']:.1f}) = {tt['t']:.2f}, p = {tt['p']:.3f}; "
                 f"N {tt['n_AI']} AI, {tt['n_noAI']} no AI; mean minutes {tt['mean_min_AI']:.1f} AI, {tt['mean_min_noAI']:.1f} no AI")
    lines.append(f"rows in analysis file: {len(rows)}; notes: {len(log)}")
    lines += ["  " + l for l in log]
    with open(os.path.join(out, "results.txt"), "w") as f:
        f.write("Our code, never run on the authors' data.\n" + main + "\n" + "\n".join(lines) + "\n")
    print(main)
    print("\n".join(lines))


if __name__ == "__main__":
    main()
