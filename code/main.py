"""Runs the agent on support tickets and writes output.csv.

Run or continue all tickets:  python code/main.py
Ignore the saved answers:     python code/main.py --fresh   (if it stops, continue without --fresh)
Show one ticket's trace:      python code/main.py --ticket 23
"""
import argparse
import csv
import hashlib
import io
import json
import re
import sys
import traceback
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from checks import redact

ROOT = Path(__file__).resolve().parent.parent
TICKETS = ROOT / "support_tickets" / "support_tickets.csv"
ANSWERS = ROOT / "data" / "answers"  # traces of finished tickets; ignored by git, as names may slip through
# A change in any of these can change an answer, so saved answers are then not reused.
# ponytail: a changed comment counts too. That costs requests, but never mixes old and new answers.
ANSWER_FILES = [Path(__file__).resolve().parent / name
                for name in ("agent.py", "checks.py", "search.py", "product_areas.md")]
COLUMNS = ["issue", "subject", "company", "response", "product_area", "status", "request_type", "justification"]
COMPANIES = {"hackerrank": "HackerRank", "claude": "Claude", "visa": "Visa"}


@dataclass(frozen=True)
class Ticket:
    number: int     # position in the file, starting at 1
    original: dict  # untouched Issue, Subject and Company, only for output.csv
    issue: str      # cleaned and redacted, safe for the model and traces
    subject: str
    company: str    # HackerRank, Claude, Visa or None (as text)
    company_text: str = ""  # cleaned Company text that names none of them; it may hide an instruction

    @property
    def is_blank(self) -> bool:
        """Nothing to read: escalate without calling the model."""
        return not (self.issue or self.subject or self.company_text)


def clean(text: str) -> str:
    """Join lines broken mid-sentence, keep blank lines between paragraphs, hide sensitive data."""
    paragraphs = re.split(r"\n\s*\n", text.replace("\r\n", "\n"))
    return redact("\n\n".join(" ".join(p.split()) for p in paragraphs if p.strip()))


def load_tickets(path: Path = TICKETS) -> list[Ticket]:
    with open(path, encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        missing = {"Issue", "Subject", "Company"} - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"{path} is missing columns: {', '.join(sorted(missing))}")
        tickets = []
        for number, row in enumerate(reader, start=1):
            original = {name: row[name] or "" for name in ("Issue", "Subject", "Company")}
            company = original["Company"].strip().lower()
            tickets.append(Ticket(
                number=number,
                original=original,
                issue=clean(original["Issue"]),
                subject=clean(original["Subject"]),
                company=COMPANIES.get(company, "None"),
                company_text="" if company in (*COMPANIES, "none") else clean(original["Company"]),
            ))
        return tickets


# --- Running all tickets ---

def output_path(tickets_file: Path) -> Path:
    """Only the real ticket file writes to output.csv."""
    name = "output.csv" if tickets_file.resolve() == TICKETS else f"{tickets_file.stem}_output.csv"
    return tickets_file.with_name(name)


def write_whole(path: Path, text: str) -> None:
    """Writes to a temporary file first, so a stopped run never leaves half a file."""
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(text, encoding="utf-8", newline="")
    temporary.replace(path)


def shared_fingerprint(db) -> bytes:
    """Covers the model, instructions, checks and articles. Section IDs change when their text does."""
    ids = [row["id"] for row in db.execute("select id from sections order by id")]
    if not ids:
        raise SystemExit("The article index is empty. Build it first: python code/search.py")
    return hashlib.sha256(b"".join(path.read_bytes() for path in ANSWER_FILES) + "".join(ids).encode()).digest()


def run_all(tickets: list[Ticket], db, ask, answers: Path, output: Path, fresh: bool = False) -> bool:
    """Runs the unfinished tickets. Writes the output and returns True only if every ticket is finished."""
    from agent import QuotaExhausted, run_ticket  # here, because it loads the model libraries
    shared = shared_fingerprint(db)
    if fresh and answers.exists():  # moved, not deleted: the repeatability test compares runs
        answers.rename(answers.with_name(f"{answers.name}-until-{datetime.now():%Y%m%d-%H%M%S}"))
    answers.mkdir(parents=True, exist_ok=True)

    rows, unfinished = [], []
    for ticket in tickets:
        content = json.dumps([ticket.company, ticket.company_text, ticket.subject, ticket.issue]).encode()
        saved = answers / f"{ticket.number:03}-{hashlib.sha256(shared + content).hexdigest()[:12]}.json"
        if saved.exists():
            trace, note = json.loads(saved.read_text(encoding="utf-8")), "saved answer"
        else:
            try:
                _, trace = run_ticket(ticket, db, ask)
            except QuotaExhausted as error:
                print(f"Stopped at ticket {ticket.number}: {error}\n{output.name} was not written. "
                      "Run the same command again later, without --fresh, to continue.")
                return False
            except Exception:  # a fault in the program is never an escalation
                traceback.print_exc()
                print(f"{ticket.number}: ERROR, left unfinished", flush=True)
                unfinished.append(ticket.number)
                continue
            write_whole(saved, json.dumps(trace, ensure_ascii=False, indent=1))
            note = "fallback row" if trace["fallback"] else "done"
        row = trace["row"]
        rows.append({**{name.lower(): value for name, value in ticket.original.items()}, **row})
        print(f"{ticket.number}: {row['status']}, {row['request_type']}, {row['product_area'] or '(blank)'} ({note})",
              flush=True)
    if unfinished:
        print(f"Unfinished tickets: {', '.join(map(str, unfinished))}\n{output.name} was not written. "
              "Run the same command again, without --fresh, to retry them.")
        return False

    text = io.StringIO()
    writer = csv.DictWriter(text, COLUMNS)
    writer.writeheader()
    writer.writerows(rows)
    try:
        write_whole(output, text.getvalue())
    except PermissionError:
        raise SystemExit(f"Could not write {output}. Close it if it is open in another program, then run the same "
                         "command again, without --fresh. All answers are saved.")
    print(f"Wrote {len(rows)} rows to {output}")
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("file", nargs="?", type=Path, default=TICKETS)
    parser.add_argument("--ticket", type=int, help="run the agent on this ticket only and show its trace")
    parser.add_argument("--fresh", action="store_true", help="answer every ticket again instead of using saved answers")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    tickets = load_tickets(args.file)
    if args.ticket is not None and not 1 <= args.ticket <= len(tickets):
        parser.error(f"--ticket must be from 1 to {len(tickets)}")
    from agent import Gemini, run_ticket  # here, because they load the model libraries
    from search import open_index
    if args.ticket is not None:
        _, trace = run_ticket(tickets[args.ticket - 1], open_index(), Gemini().ask)
        print(json.dumps(trace, ensure_ascii=False, indent=2))
    elif not run_all(tickets, open_index(), Gemini().ask, ANSWERS / args.file.stem, output_path(args.file), args.fresh):
        sys.exit(1)


if __name__ == "__main__":
    main()
