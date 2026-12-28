#!/usr/bin/env python3
"""Exploratory contrast: learner choice (and random help) against FIXED worked examples.

    python -m tutor.choice_vs_fixed

Post hoc: added 2026-12-28 after a review of the paper pointed out that learner choice had
only been compared with the mastery rule. Same simulator, seeds and class pairing as the
published runs; no parameter was tuned. Two independent draws of classes are used: the
held-out seed (scenarios A-C) and the fresh replication seed (the twelve key cells).
"""
import json
import os

from tutor.sensitivity import REPLICATION_SEED
from tutor.simulate import SCENARIOS, boot_ci, run_class

HELDOUT_SEED = 20270101
N_CLASSES, N_LEARNERS = 20, 25
CELLS = [(s, r, t) for t in (30, 60) for s, r in
         ((0.0, 0.9), (0.6, -0.5), (0.6, 0.9), (1.0, -0.5), (1.0, 0.5), (1.0, 0.9))]
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results", "choice_vs_fixed.json")


def contrasts(scen, seed, T):
    per = {p: [run_class(p, scen, seed + c, N_LEARNERS, T)["mastered"] for c in range(N_CLASSES)]
           for p in ("fixed_example", "random", "rule_by_mastery", "learner_choice")}
    out = {"means": {p: round(sum(v) / len(v), 4) for p, v in per.items()}}
    for name, a, b in (("choice_minus_fixed", "learner_choice", "fixed_example"),
                       ("choice_minus_random", "learner_choice", "random"),
                       ("random_minus_fixed", "random", "fixed_example"),
                       ("choice_minus_rule", "learner_choice", "rule_by_mastery")):
        d = [x - y for x, y in zip(per[a], per[b])]
        out[name] = {"diff": round(sum(d) / len(d), 4), "ci95": [round(c, 4) for c in boot_ci(d)]}
    return out


def main():
    res = {"status": "exploratory, post hoc (added after review of the paper)",
           "heldout": {"seed": HELDOUT_SEED, "T": 30,
                       "scenarios": {k: contrasts(v, HELDOUT_SEED, 30) for k, v in SCENARIOS.items()}},
           "fresh": {"seed": REPLICATION_SEED,
                     "cells": [{"sigma": s, "rho": r, "T": t, **contrasts({"sigma": s, "rho": r}, REPLICATION_SEED, t)}
                               for s, r, t in CELLS]}}
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=1)
        fh.write("\n")
    for k, v in res["heldout"]["scenarios"].items():
        print(k, v)
    for c in res["fresh"]["cells"]:
        print(c["sigma"], c["rho"], c["T"], {k: c[k] for k in c if "minus" in k})


if __name__ == "__main__":
    main()
