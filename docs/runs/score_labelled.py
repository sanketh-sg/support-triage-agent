"""Runs the labelled tickets and compares with the approved labels. Args: output folder."""
import csv, json, sys, time
from pathlib import Path
sys.path.insert(0, "code")
sys.stdout.reconfigure(encoding="utf-8")
from agent import Gemini, run_ticket
from main import load_tickets
from search import open_index
out = Path(sys.argv[1]); out.mkdir(exist_ok=True)
with open("code/tests/expected_articles.csv", encoding="utf-8-sig", newline="") as f:
    rows = [{k.strip(): (v or "").strip() for k, v in r.items()} for r in csv.DictReader(f, skipinitialspace=True)]
bad = [r["ticket"] for r in rows if r["status"] not in ("", "replied", "escalated", "unsure")]
if bad: sys.exit(f"The labels file is damaged at tickets {bad}. Nothing was run.")
labels = {int(r["ticket"]): r for r in rows if r["status"] in ("replied", "escalated")}
tickets, db, gemini = load_tickets(), open_index(), Gemini()
total = dict.fromkeys(("status", "request_type", "product_area"), 0); turns = fallbacks = 0
for n, label in labels.items():
    path = out / f"{n}.json"
    if path.exists():
        trace = json.loads(path.read_text(encoding="utf-8"))
    else:
        start = time.time(); _, trace = run_ticket(tickets[n - 1], db, gemini.ask); trace["seconds"] = round(time.time() - start)
        path.write_text(json.dumps(trace, ensure_ascii=False, indent=1), encoding="utf-8")
    row, marks = trace["row"], []
    for k in total:
        ok = row[k] == label[k]; total[k] += ok
        marks.append(("ok " if ok else "X  ") + row[k] + ("" if ok else f" (want {label[k]})"))
    used = [s["tool"] for s in trace["steps"]]
    ran = lambda t: sum(s["tool"] == t and "Not run" not in str(s.get("output")) for s in trace["steps"])
    requests = max((s["turn"] for s in trace["steps"]), default=0); turns += requests; fallbacks += trace["fallback"]
    print(n, *marks, f"search {ran('search_articles')} read {ran('read_section')} submit {ran('submit')} translate {ran('translate')} requests {requests} {trace['seconds']}s fallback {trace['fallback']}", sep=" | ", flush=True)
print(len(labels), total, "requests", turns, "fallbacks", fallbacks)
