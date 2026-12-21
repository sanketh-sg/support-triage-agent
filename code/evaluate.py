"""Scores the article search against tests/expected_articles.csv.

Run with: python code/evaluate.py
"""
import csv
import re
import sys
from pathlib import Path

from main import load_tickets
from search import DATA, open_index, read_section, search_articles

EXPECTED = Path(__file__).resolve().parent / "tests" / "expected_articles.csv"
DEPTH = 30  # deeper than the 5 results the agent sees, to show near misses


def article_url(path: str) -> str:
    return re.search(r'^source_url: "(.*)"$', (DATA / path).read_text(encoding="utf-8"), re.M)[1]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    with open(EXPECTED, encoding="utf-8-sig", newline="") as file:
        rows = [{k.strip(): (v or "").strip() for k, v in row.items()} for row in csv.DictReader(file, skipinitialspace=True)]
    expected = {int(r["ticket"]): {article_url(a.strip()) for a in r["articles"].split("|") if a.strip()} for r in rows}
    db = open_index()
    ranks = {}
    for ticket in load_tickets():
        # A simple starting point: the whole ticket is the query. The agent will write its own.
        results = search_articles(db, f"{ticket.issue}\n{ticket.subject}".strip(), ticket.company, limit=DEPTH)
        right = expected[ticket.number]
        hits = [read_section(db, r["id"], "None")["url"] in right for r in results]
        rank = hits.index(True) + 1 if True in hits else None
        if right:
            ranks[ticket.number] = rank
        print(f"\n{ticket.number}. [{ticket.company}] {ticket.subject or '(no subject)'}: {ticket.issue[:110]}")
        print(f"   Right article: {'none exists' if not right else f'rank {rank}' if rank else f'NOT in top {DEPTH}'}")
        for n, (result, hit) in enumerate(zip(results[:5], hits), start=1):
            print(f"   {'*' if hit else ' '} {n}. {result['score']:.2f} {result['title']} > {result['heading']}  [{result['folder']}]")

    found = [r for r in ranks.values() if r]
    print(f"\nTickets scored: {len(ranks)}")
    print(f"Rank 1:         {sum(r == 1 for r in found)}")
    print(f"Top 5:          {sum(r <= 5 for r in found)}")
    print(f"Rank 6 to {DEPTH}:   {[n for n, r in ranks.items() if r and r > 5]}")
    print(f"Not in top {DEPTH}:  {[n for n, r in ranks.items() if not r]}")


if __name__ == "__main__":
    main()
