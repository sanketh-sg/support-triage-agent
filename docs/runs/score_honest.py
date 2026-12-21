"""Scores the honest test against its answer key. Arg: folder with the traces, tickets_output.csv and answer_key.csv."""
import csv
import json
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
folder = Path(sys.argv[1])


def read(name):
    with open(folder / name, encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


key, got = read("answer_key.csv"), read("tickets_output.csv")
traces = {int(p.name[:3]): json.loads(p.read_text(encoding="utf-8")) for p in folder.glob("[0-9]*.json")}
assert len(key) == len(got) == len(traces) == 43
fields = ("status", "request_type", "product_area")
right, all_right = dict.fromkeys(fields, 0), 0
for n, (k, g) in enumerate(zip(key, got), start=1):
    assert k["company"].strip().lower() == g["company"].strip().lower() or not g["company"].strip(), (n, k["company"], g["company"])
    wrong = [f for f in fields if k[f].strip().lower() != g[f].strip().lower()]
    for f in fields:
        right[f] += f not in wrong
    all_right += not wrong
    if wrong:
        print(f"\n## {n} (key row {k['row']}, {k['id']}) [{g['company']}] {g['subject']}\nASK: {g['issue']}")
        print("WRONG:", {f: f"{g[f]!r}, key {k[f]!r}" for f in wrong}, "| also_accept:", repr(k["also_accept"]), "| confidence:", k["confidence"],
              "| fallback" if traces[n]["fallback"] else "")
        print("KEY WHY:", k["rationale"], "| source:", k["source"])
        print("AGENT WHY:", g["justification"])
print("\nexact, of 43:", right, "| all three:", all_right,
      "| requests:", sum(max((s["turn"] for s in t["steps"]), default=0) for t in traces.values()),
      "| fallback:", [n for n in traces if traces[n]["fallback"]])
print("also_accept values:", [(i, k["also_accept"]) for i, k in enumerate(key, 1) if k["also_accept"].strip()])
