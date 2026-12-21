"""Saves the current full run and compares its status with the labels and an earlier run.

Args: new folder, earlier folder. Run after: python code/main.py --fresh
"""
import csv
import json
import shutil
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
new, old = Path(sys.argv[1]), Path(sys.argv[2])
new.mkdir(exist_ok=True)
for path in [*Path("data/answers/support_tickets").glob("*.json"), Path("support_tickets/output.csv")]:
    shutil.copy(path, new)
shutil.copy("code/tests/expected_articles.csv", new / "labels.csv")


def traces(folder):
    return {int(p.name[:3]): json.loads(p.read_text(encoding="utf-8")) for p in folder.glob("[0-9]*.json")}


with open(new / "labels.csv", encoding="utf-8-sig", newline="") as file:
    labels = {int(r["ticket"]): r for r in csv.DictReader(file)}
a, b = traces(old), traces(new)
assert len(a) == len(b) == len(labels) == 29
for run in (a, b):
    right = [n for n in run if run[n]["row"]["status"] == labels[n]["status"]]
    fallback = [n for n in run if run[n]["fallback"]]
    print("status right", len(right), "| without fallback rows", len(set(right) - set(fallback)), "| fallback", fallback,
          "| requests", sum(max(s["turn"] for s in t["steps"]) for t in run.values()))
for n in sorted(b):
    x, y, want = a[n]["row"], b[n]["row"], labels[n]["status"]
    changed = [f"{k}: {x[k]} -> {y[k]}" for k in ("status", "request_type", "product_area") if x[k] != y[k]]
    if changed or y["status"] != want:
        print(f"{n}: {y['status']} (label {want}) reason {(b[n]['draft'] or {}).get('deciding_reason')}", *changed, sep=" | ")
    for s in b[n]["steps"]:
        if s["tool"] == "submit" and s["output"].get("problems"):
            print("     rejected:", [p[:170] for p in s["output"]["problems"]])
