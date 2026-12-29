"""MADE-UP files in the shape the paper describes (96 participants, 48 per arm, 3 non-completers, one blank top-language answer,
a few blank area answers). They are not the authors' data and say nothing about the study's result.
usage: python3 test/make_fake.py <out folder> [seed]"""
import csv
import os
import sys
from datetime import datetime, timedelta, timezone

import numpy as np

AREAS = ["writing_code", "commenting_code", "debugging", "code_explanation", "learning_codebase", "testing_code",
         "preparing_changelists", "reviewing_code", "deploying_changes", "monitoring_changes", "planning",
         "writing_documents", "collaborating"]
FREQ = ["Never", "Less than once a month", "About once a month", "About once a week", "A few times a week", "Daily",
        "Several times a day"]
LANGS = ["C++", "Java", "Python", "Go", "TypeScript", "Kotlin", "Rust"]
EXPERT = ["Learner", "Practitioner", "Advanced", "Expert"]


def main():
    out = sys.argv[1]
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 295
    rng = np.random.default_rng(seed)
    os.makedirs(out, exist_ok=True)
    n = 96
    pids = [f"p{i:03d}" for i in range(1, n + 1)]
    arm = np.array([1] * 48 + [0] * 48)
    rng.shuffle(arm)
    hours = rng.choice([1, 2, 3, 4, 5, 6, 7, 8], size=n, p=[.08, .14, .2, .22, .16, .1, .06, .04])
    level = rng.choice([3, 4, 5, 6, 7], size=n, p=[.14, .40, .32, .11, .03])
    use_rate = rng.beta(1.2, 3, size=n)
    freq = [[FREQ[min(6, int(rng.binomial(6, u)))] for _ in AREAS] for u in use_rate]
    for i, j in [(5, 2), (40, 11), (77, 7), (77, 8)]:
        freq[i][j] = ""
    expert = rng.choice(4, size=n, p=[.2, .35, .35, .1])
    logt = (5.4 - 0.24 * arm - 0.38 * (hours >= 5) - 0.16 * level + 0.0 * 0 + rng.normal(0, 0.62, n)) + 0.17
    minutes = np.clip(np.exp(logt), 4.4, 271.1)
    noncomp = set(rng.choice(n, size=3, replace=False))
    # Added at the second check (28 Dec 2026): a separate stream, so the draws above are unchanged. The level table and the
    # questionnaire come in an order of their own (real files from separate systems need not share one), and about a third
    # of completers keep working in the IDE after the tests pass (p. 5: time ends at the last interaction, not at completion).
    rng2 = np.random.default_rng(seed + 1)
    order_lv, order_q = rng2.permutation(n), rng2.permutation(n)
    after_pass = {i: sorted(rng2.uniform(0.5, 12, size=int(rng2.integers(1, 4)))) for i in range(n)
                  if i not in noncomp and rng2.random() < 0.33}

    with open(os.path.join(out, "assignment.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["participant_id", "condition"])
        for p, a in zip(pids, arm):
            w.writerow([p, "AI" if a else "noAI"])
    with open(os.path.join(out, "levels.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["participant_id", "level"])
        for j in order_lv:
            w.writerow([pids[j], level[j]])
    with open(os.path.join(out, "pretask_questionnaire.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["participant_id", "coding_hours_per_day"] + [f"ai_freq_{a}" for a in AREAS] + ["top_languages", "datalog_expertise"])
        qrows = []
        for i, p in enumerate(pids):
            top = list(rng.choice(LANGS[1:], size=3, replace=False))
            if rng.random() < 0.62:
                top[rng.integers(3)] = "C++"
            tl = "" if i == 30 else ";".join(top)
            h = "8 or more" if hours[i] == 8 else str(hours[i])
            qrows.append([p, h] + freq[i] + [tl, EXPERT[expert[i]]])
        for j in order_q:
            w.writerow(qrows[j])
    start0 = datetime(2024, 6, 3, 16, 0, tzinfo=timezone.utc)
    with open(os.path.join(out, "telemetry_events.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["participant_id", "timestamp", "surface", "event"])
        for i, p in enumerate(pids):
            t0 = start0 + timedelta(days=int(i // 4), minutes=int(rng.integers(0, 300)))
            k = int(rng.integers(30, 200))
            offs = np.sort(rng.uniform(0, minutes[i], size=k))
            offs[-1] = minutes[i]
            w.writerow([p, t0.isoformat(), "workspace", "workspace_created"])
            for o in offs[:-1]:
                surf = rng.choice(["workspace", "code_search", "debugger", "build"], p=[.7, .15, .05, .1])
                ev = {"workspace": "edit", "code_search": "search", "debugger": "debug_step", "build": "build"}[surf]
                w.writerow([p, (t0 + timedelta(minutes=float(o))).isoformat(), surf, ev])
            last = "all_tests_passed" if i not in noncomp else "edit"
            w.writerow([p, (t0 + timedelta(minutes=float(offs[-1]))).isoformat(), "build" if i not in noncomp else "workspace", last])
            for extra in after_pass.get(i, []):
                w.writerow([p, (t0 + timedelta(minutes=float(offs[-1] + extra))).isoformat(), "workspace", "edit"])
    print(f"made-up files written to {out}: {n} participants, non-completers {sorted(pids[i] for i in noncomp)}")


if __name__ == "__main__":
    main()
