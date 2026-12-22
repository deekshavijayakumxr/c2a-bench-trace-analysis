"""What do the four later-stage tickets (bill-01, pause-02, qbr-02, slack-02) require?

Usage: python ticket_specs.py
"""
from __future__ import annotations

import json
import re
from pathlib import Path

BENCH = "observeai/c2a-bench"
WANTED = {1: "bill-01", 2: "pause-02", 4: "qbr-02", 5: "slack-02"}


def walk(o):
    if isinstance(o, dict):
        yield o
        for v in o.values():
            yield from walk(v)
    elif isinstance(o, list):
        for v in o:
            yield from walk(v)


def clip(v, n: int) -> str:
    t = v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)
    return re.sub(r"\s+", " ", t)[:n]


def main() -> None:
    from huggingface_hub import hf_hub_download

    for stage, tid in WANTED.items():
        print(f"\n== stage {stage}: {tid} ==")
        path = hf_hub_download(BENCH, f"redwood-inference/stages/{stage}/test.json", repo_type="dataset", token=False)
        test = json.loads(Path(path).read_text(encoding="utf-8"))
        o = next((x for x in walk(test) if x.get("id") == tid), None)
        if o is None:
            print("  ticket not found in this stage's test.json")
            continue
        for k in ("title", "test", "matters", "ticket", "opening", "tags"):
            if k in o:
                print(f"  {k}: {clip(o[k], 330)}")
        grading = o.get("grading")
        text = grading if isinstance(grading, str) else json.dumps(grading or {})
        m = re.search(r"no_refile", text)
        print("  no_refile:", clip(text[m.start(): m.start() + 260], 260) if m else "not present in grading")


if __name__ == "__main__":
    main()  