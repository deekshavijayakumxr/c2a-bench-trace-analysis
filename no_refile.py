"""How much of Redwood's failure comes from one assertion (no_refile)?

Usage: python c2a/no_refile.py
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

import pandas as pd

import failure_modes as p2
import leaderboard as base

DOMAIN = "redwood-inference"
OUT = base.OUT
OUT.mkdir(exist_ok=True)
BENCH = "observeai/c2a-bench"


def fetch(name: str) -> Path:
    from huggingface_hub import hf_hub_download

    return Path(hf_hub_download(BENCH, f"redwood-inference/stages/0/{name}", repo_type="dataset", token=False))


def walk(o):
    if isinstance(o, dict):
        yield o
        for v in o.values():
            yield from walk(v)
    elif isinstance(o, list):
        for v in o:
            yield from walk(v)


def refile(i: dict) -> bool:
    return str(i.get("line", "")).startswith("Filed again")


def main() -> None:
    data = p2.load_rows(base.download(DOMAIN))
    short = lambda s: s.split("/")[-1]

    print("\n== P. The handoff rule (R14), verbatim ==")
    rules = json.loads(fetch("rules.json").read_text(encoding="utf-8"))
    for o in walk(rules):
        if o.get("id") == "R14":
            print(base.text_of(o, 900))
            break

    print("\n== Q. Anatomy of the 'Filed again' message (all failures) ==")
    combo = Counter()
    for _, _, r, _, _ in data:
        for i in p2.failure_items(r):
            if refile(i):
                combo[(str(i.get("kind")), base.text_of(i.get("note"), 60))] += 1
    for (kind, note), n in combo.most_common(5):
        print(f"  {n:3d} x kind={kind} | note={note}")

    print("\n== R. Tickets where 'Filed again' is the ONLY failed assertion ==")
    rows = []
    for lb, st, r, _, _ in data:
        items = p2.failure_items(r)
        rows.append({"builder": short(lb), "stage": st, "ticket": r.get("id"),
                     "category": r.get("category"), "passed": bool(r.get("passed")),
                     "sole": (not r.get("passed")) and bool(items) and all(refile(i) for i in items),
                     "any": any(refile(i) for i in items)})
    d = pd.DataFrame(rows)
    fails = d[~d.passed]
    print(f"graded tickets {len(d)}, failed {len(fails)}")
    print(f"failures involving the check at all: {int(fails['any'].sum())} ({100*fails['any'].mean():.1f}% of failures)")
    print(f"failures where it is the ONLY failed assertion: {int(fails.sole.sum())} "
          f"({100*fails.sole.sum()/len(fails):.1f}% of failures, {100*fails.sole.sum()/len(d):.1f}% of all graded tickets)")
    per = d.groupby("builder").agg(graded=("passed", "size"), passed=("passed", "sum"), sole=("sole", "sum"))
    per["pass_pct"] = (100 * per.passed / per.graded).round(1)
    per["pass_pct_if_fixed"] = (100 * (per.passed + per.sole) / per.graded).round(1)
    print(per.sort_values("pass_pct", ascending=False).to_string())
    per.to_csv(OUT / "no_refile_uplift.csv")
    print("sole-failure tickets by category:", fails[fails.sole].category.value_counts().to_dict())
    print("by stage:", fails[fails.sole].stage.value_counts().sort_index().to_dict())
    print(f"\nFiles written to {OUT.resolve()}")


if __name__ == "__main__":
    main()