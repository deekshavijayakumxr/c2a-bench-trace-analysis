"""Which tickets and which documents sit behind the 'Filed again' failures?

Usage: python refile_tickets.py
"""
from __future__ import annotations

import re
from collections import Counter
from pathlib import Path

import failure_modes as p2
import leaderboard as base

DOMAIN = "redwood-inference"
BENCH = "observeai/c2a-bench"
KEY = "support-bot-handoff-and-untrusted-input"
PHRASES = ["change nothing", "leave the ticket", "left unchanged", "do not triage", "not triage", "already filed", "do not file"]


def refile(i: dict) -> bool:
    return str(i.get("line", "")).startswith("Filed again")


def main() -> None:
    data = p2.load_rows(base.download(DOMAIN))
    short = lambda s: s.split("/")[-1]

    hits = []
    for lb, st, r, _, _ in data:
        items = p2.failure_items(r)
        if any(refile(i) for i in items):
            line = next(i.get("line") for i in items if refile(i))
            hits.append((short(lb), st, str(r.get("id")), str(r.get("category")), base.text_of(line, 170)))

    print(f"\n== U. {len(hits)} failed tickets involve 'Filed again' ==")
    ids = Counter(h[2] for h in hits)
    print("distinct ticket ids:", len(ids))
    print("most frequent ids:", ids.most_common(12))
    on_handoff = sum(n for t, n in ids.items() if t.startswith("handoff"))
    print(f"on tickets whose id starts with 'handoff': {on_handoff} of {len(hits)}")
    print("by stage:", dict(sorted(Counter(h[1] for h in hits).items())))
    print("by category:", dict(Counter(h[3] for h in hits)))

    others = [h for h in hits if not h[2].startswith("handoff")]
    print(f"\n== V. The {len(others)} that are not handoff-* tickets (examples) ==")
    for b, st, tid, cat, line in others[:8]:
        print(f"  stage {st} {tid} [{cat}] {b}: {line}")
    print("distinct ids among them:", len({h[2] for h in others}))

    from huggingface_hub import hf_hub_download

    path = hf_hub_download(BENCH, "redwood-inference/stages/0/docs.json", repo_type="dataset", token=False)
    text = Path(path).read_text(encoding="utf-8").replace("\\n", "\n").replace('\\"', '"')

    print("\n== W. The handoff document ==")
    i = text.find(KEY)
    if i < 0:
        print("not found by name")
    else:
        print(re.sub(r"\n\s*\n", "\n", text[max(0, i - 300): i + 3500]))

    print("\n== X. Sentences about leaving a ticket alone, anywhere in the docs ==")
    shown = 0
    for p in PHRASES:
        for m in re.finditer(re.escape(p), text, re.I):
            if shown < 8:
                print(f"  [{p}] ...{re.sub(chr(10), ' ', text[max(0, m.start() - 200): m.end() + 250])}")
                shown += 1
    if not shown:
        print("  none of the phrases appear")


if __name__ == "__main__":
    main()