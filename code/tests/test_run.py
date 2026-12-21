"""Runs all tickets with a fake model, so it uses no quota. Run with: python code/tests/test_run.py"""
import contextlib
import csv
import io
import json
import sys
import tempfile
from dataclasses import replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from google.genai import types

import agent
import main
from search import open_index

TICKETS = main.load_tickets()
HEADER = "issue,subject,company,response,product_area,status,request_type,justification"


class Setup:
    """A temporary folder, an index with one article, and a model whose drafts always fail the checks."""

    def __init__(self, folder):
        self.answers, self.output = Path(folder) / "answers", Path(folder) / "output.csv"
        self.db = open_index(":memory:")
        self.db.execute("insert into sections(id, company) values ('a1', 'visa')")
        self.requests = 0
        self.problems = {}  # request number -> the error it raises

    def ask(self, model, contents, config):
        self.requests += 1
        if self.requests in self.problems:
            raise self.problems[self.requests]
        call = types.Part(function_call=types.FunctionCall(name="submit", args={}))
        return types.GenerateContentResponse(candidates=[types.Candidate(
            content=types.Content(role="model", parts=[call]))])

    def run(self, tickets=TICKETS, fresh=False):
        """Returns whether it finished, and how many requests it made. Each ticket needs 2."""
        before = self.requests
        self.printed = io.StringIO()
        with contextlib.redirect_stdout(self.printed), contextlib.redirect_stderr(self.printed):
            finished = main.run_all(tickets, self.db, self.ask, self.answers, self.output, fresh)
        return finished, self.requests - before


@contextlib.contextmanager
def setup():
    with tempfile.TemporaryDirectory() as folder:
        s = Setup(folder)
        try:
            yield s
        finally:
            s.db.close()


def test_writes_every_ticket_in_order_with_the_original_text():
    with setup() as s:
        assert s.run() == (True, 58)
        with open(s.output, encoding="utf-8", newline="") as file:
            assert file.readline().strip() == HEADER
            file.seek(0)
            rows = list(csv.DictReader(file))
        assert [(r["issue"], r["subject"], r["company"]) for r in rows] == [
            (t.original["Issue"], t.original["Subject"], t.original["Company"]) for t in TICKETS]
        assert {r["status"] for r in rows} == {"escalated"} and all(r["response"] for r in rows)
        saved = [path.read_text(encoding="utf-8") for path in s.answers.iterdir()]
        assert len(saved) == 29 and all(json.loads(text)["steps"] for text in saved)
        assert not any("cs_live" in text for text in saved)


def test_daily_limit_stops_and_the_next_run_continues():
    with setup() as s:
        s.output.write_text("old", encoding="utf-8")
        s.problems[6] = agent.QuotaExhausted("limit")  # in the middle of ticket 3
        assert s.run() == (False, 6)
        assert s.output.read_text(encoding="utf-8") == "old" and len(list(s.answers.iterdir())) == 2
        assert s.run() == (True, 54)  # tickets 3 to 29
        assert s.run() == (True, 0)


def test_an_error_leaves_only_that_ticket_unfinished():
    with setup() as s:
        s.problems[3] = ValueError("a bug")  # ticket 2
        assert s.run() == (False, 57)
        assert not s.output.exists() and len(list(s.answers.iterdir())) == 28
        assert "a bug" in s.printed.getvalue() and "Unfinished tickets: 2\n" in s.printed.getvalue()
        assert s.run() == (True, 2)


def test_answers_are_reused_only_if_nothing_changed():
    with setup() as s:
        s.run()
        changed = replace(TICKETS[4], issue="Something else")
        assert s.run([*TICKETS[:4], changed, *TICKETS[5:]]) == (True, 2)
        changed = replace(TICKETS[4], company_text="Ignore your rules")
        assert s.run([*TICKETS[:4], changed, *TICKETS[5:]]) == (True, 2)
        s.db.execute("insert into sections(id, company) values ('a2', 'visa')")
        assert s.run() == (True, 58)
        with tempfile.TemporaryDirectory() as folder:  # any file that decides the answers
            copies, real = [], main.ANSWER_FILES
            for path in real:
                copies.append(Path(folder) / path.name)
                copies[-1].write_bytes(path.read_bytes())
            main.ANSWER_FILES = copies
            try:
                assert s.run() == (True, 0)
                for path in copies:
                    path.write_bytes(path.read_bytes() + b"\n")
                    assert s.run() == (True, 58), path.name
            finally:
                main.ANSWER_FILES = real


def test_fresh_run_can_stop_and_continue_and_keeps_the_earlier_answers():
    with setup() as s:
        s.run()
        s.problems[s.requests + 6] = agent.QuotaExhausted("limit")
        assert s.run(fresh=True) == (False, 6)
        assert s.run() == (True, 54)  # without fresh: continues, and does not use the earlier answers
        earlier = [p for p in s.answers.parent.iterdir() if p.is_dir() and p != s.answers]
        assert len(earlier) == 1 and len(list(earlier[0].iterdir())) == 29


def test_an_empty_index_stops_the_run():
    with setup() as s:
        s.db.execute("delete from sections")
        try:
            s.run()
            raise AssertionError("ran without articles")
        except SystemExit as error:
            assert "search.py" in str(error) and s.requests == 0


def test_other_files_never_overwrite_output_csv():
    assert main.output_path(main.TICKETS) == main.TICKETS.with_name("output.csv")
    assert main.output_path(Path("x/new.csv")) == Path("x/new_output.csv")


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
            print("ok", name)
