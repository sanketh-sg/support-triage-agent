"""Scores the saved sample run against the official answers. Arg: output folder.
Run after: python code/main.py support_tickets/sample_support_tickets.csv
"""
import csv
import shutil
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
out = Path(sys.argv[1])
out.mkdir(exist_ok=True)
for path in Path("data/answers/sample_support_tickets").glob("*.json"):
    shutil.copy(path, out)
shutil.move("support_tickets/sample_support_tickets_output.csv", out / "output.csv")


def read(path):
    with open(path, encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


want, got = read("support_tickets/sample_support_tickets.csv"), read(out / "output.csv")
assert len(want) == len(got) == 10
columns = {"status": "Status", "request_type": "Request Type", "product_area": "Product Area"}
right = dict.fromkeys(columns, 0)
for n, (w, g) in enumerate(zip(want, got), start=1):
    print(f"\n## {n}", g["issue"][:90].replace("\n", " "))
    for mine, official in columns.items():
        ok = g[mine].strip().lower() == w[official].strip().lower()
        right[mine] += ok
        print("  ok" if ok else "  X ", mine, repr(g[mine]), "" if ok else f"official {w[official]!r}")
    print("  agent:   ", " ".join(g["response"].split())[:350], "\n  official:", " ".join(w["Response"].split())[:350])
print("\nright out of 10:", right)
