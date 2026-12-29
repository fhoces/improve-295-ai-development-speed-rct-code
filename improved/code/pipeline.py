"""From per-participant records, shaped as the paper describes them, to Table III of Paradis et al. (2024)."""
import csv
import math
import os
import sys
from datetime import datetime

import numpy as np
from scipy import stats

import settings as S

NEEDED = ["assignment.csv", "telemetry_events.csv", "pretask_questionnaire.csv", "levels.csv"]


def read_csv(folder, name):
    path = os.path.join(folder, name)
    if not os.path.exists(path):
        sys.exit(f"STOP: input file missing: {name} (looked in the inputs folder given as argument)")
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def time_on_task(events):
    """events: list of (timestamp, event) for one participant. Returns (minutes, completed)."""
    events = sorted(events)
    starts = [t for t, e in events if e == "workspace_created"]
    if not starts:
        return None, False
    t0 = min(starts)
    after = [t for t, e in events if t >= t0]
    completed = any(e == "all_tests_passed" for t, e in events)
    if S.IDLE_TIME == "span":
        secs = (max(after) - t0).total_seconds()
    elif S.IDLE_TIME == "active":
        cap = S.IDLE_CAP_MINUTES * 60
        secs = sum(min((b - a).total_seconds(), cap) for a, b in zip(after[:-1], after[1:]))
    else:
        raise ValueError(S.IDLE_TIME)
    return secs / 60.0, completed


def build(folder):
    assign = {r["participant_id"]: r["condition"] for r in read_csv(folder, "assignment.csv")}
    levels = {r["participant_id"]: r["level"] for r in read_csv(folder, "levels.csv")}
    qrows = read_csv(folder, "pretask_questionnaire.csv")
    quest = {r["participant_id"]: r for r in qrows}
    areas_cols = [c for c in qrows[0] if c.startswith("ai_freq_")]
    if len(areas_cols) != S.N_AREAS:
        sys.exit(f"STOP: {len(areas_cols)} ai_freq_ columns in the questionnaire, the paper names {S.N_AREAS}")
    ev = {}
    for r in read_csv(folder, "telemetry_events.csv"):
        ev.setdefault(r["participant_id"], []).append((datetime.fromisoformat(r["timestamp"]), r["event"]))

    rows, log = [], []
    for pid in sorted(assign):
        minutes, completed = time_on_task(ev.get(pid, []))
        if minutes is None:
            log.append(f"{pid}: no workspace_created event, not in the analysis")
            continue
        if not completed and S.NONCOMPLETERS == "drop":
            log.append(f"{pid}: did not complete, dropped by switch NONCOMPLETERS")
            continue
        q = quest[pid]
        hours = q["coding_hours_per_day"].strip()
        hours = 8 if hours.startswith("8") else int(hours)
        areas = []
        for col in areas_cols:
            ans = q[col].strip()
            if ans == "":
                areas.append(0 if S.BLANK_AREA == "zero" else None)
            else:
                areas.append(1 if ans in S.HIGH_FREQ else 0)
        nhfa = None if None in areas else sum(areas)
        langs = q["top_languages"].strip()
        toplang = None if langs == "" else int("C++" in [x.strip() for x in langs.split(";")])
        lb = math.e if S.LOG_BASE == "e" else 10.0
        rows.append({
            "participant_id": pid, "minutes": minutes, "completed": int(completed),
            "LogToT": math.log(minutes, lb),
            "ExpCon": int(assign[pid] == S.AI_ARM),
            "AvgProgHrsDay": int(hours >= S.HOURS_CUT),
            "Level": int(levels[pid]),
            "NbrHighFreqAreas": nhfa,
            "TopLangCpp": toplang,
            "DataLogExp": S.EXPERTISE_CODES[q["datalog_expertise"].strip()],
        })
    return rows, log


def ols(y, X, names, se_type=None, ci_type=None):
    """OLS with a constant first in X. Returns a dict of results."""
    se_type = se_type or S.SE_TYPE
    ci_type = ci_type or S.CI_TYPE
    n, k = X.shape
    XtX_inv = np.linalg.inv(X.T @ X)
    b = XtX_inv @ X.T @ y
    e = y - X @ b
    df = n - k
    if se_type == "classical":
        V = XtX_inv * (e @ e) / df
    else:
        h = np.einsum("ij,jk,ik->i", X, XtX_inv, X)
        w = e ** 2 * (n / df if se_type == "HC1" else 1.0)
        if se_type == "HC3":
            w = e ** 2 / (1 - h) ** 2
        V = XtX_inv @ (X.T * w) @ X @ XtX_inv
    se = np.sqrt(np.diag(V))
    t = b / se
    p = 2 * stats.t.sf(np.abs(t), df)
    crit = stats.t.ppf(0.975, df) if ci_type == "t" else 1.959963984540054
    tss = ((y - y.mean()) ** 2).sum()
    r2 = 1 - (e @ e) / tss
    adj = 1 - (1 - r2) * (n - 1) / df
    F = (r2 / (k - 1)) / ((1 - r2) / df)
    return {"names": names, "b": b, "se": se, "p": p, "lo": b - crit * se, "hi": b + crit * se,
            "n": n, "df": df, "r2": r2, "adj_r2": adj, "F": F, "model_p": stats.f.sf(F, k - 1, df)}


def fit(rows, covars):
    use = [r for r in rows if all(r[c] is not None for c in covars)]
    y = np.array([r["LogToT"] for r in use], float)
    X = np.array([[r[c] for c in covars] for r in use], float)
    names = list(covars)
    if S.CONSTANT:
        X = np.column_stack([np.ones(len(use)), X])
        names = ["Constant"] + names
    return ols(y, X, names), len(rows) - len(use)


def welch(rows):
    use = [r for r in rows if r["completed"] or S.TTEST_SAMPLE == "all"]
    a = [r["LogToT"] for r in use if r["ExpCon"] == 0]
    b = [r["LogToT"] for r in use if r["ExpCon"] == 1]
    t, p = stats.ttest_ind(a, b, equal_var=False)
    va, vb = np.var(a, ddof=1) / len(a), np.var(b, ddof=1) / len(b)
    df = (va + vb) ** 2 / (va ** 2 / (len(a) - 1) + vb ** 2 / (len(b) - 1))
    mins = lambda arm: [r["minutes"] for r in use if r["ExpCon"] == arm]
    return {"t": t, "p": p, "df": df, "n_noAI": len(a), "n_AI": len(b),
            "mean_min_noAI": np.mean(mins(0)), "mean_min_AI": np.mean(mins(1))}
