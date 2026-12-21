# Handoff: where the project stands (2026-12-20)

Read this first in a new session, then the spec. Update it when a step finishes.

- **Design and rules:** `docs/specs/2026-12-19-triage-agent-v1.md`
- **Who decided what, findings and interview examples:** `docs/brainstorm-notes.md`
- **Embedding models compared:** `docs/embedding-model-comparison.md`

**This is a personal learning project, not a HackerRank submission** (the user, 2026-12-21). Ignore the submission and interview deadlines. The README credits HackerRank Orchestrate for the problem statement and data.

## How the user wants to work

- One step at a time. Before building, say what will be built, whether it matches the spec, and which parts are Claude's additions. Then wait for approval.
- Never make information up. Say plainly when something was missed, not tested or not found.
- Credit ideas and work correctly in the notes and `log.txt`: the judges read the log, and the interview covers honesty about AI help.
- Log every turn, as `AGENTS.md` requires.

## Steps

| Step | Status |
|---|---|
| 1. Read and clean tickets: `code/main.py`, `redact` in `code/checks.py` | Built. The user moved on without an explicit "approved" |
| 2. Article search: `code/search.py`, `code/evaluate.py` | **Approved** |
| 3. Checks in code: `check_draft` in `code/checks.py` | **Approved** |
| 4. Agent and tools: `code/agent.py` | **Approved** |
| 5. Run all tickets: `output.csv`, traces, resume after a daily limit | Plan and five additions **approved**. Built. First full run done on 2026-12-20 with Gemini 3.1 Flash-Lite |
| 6. Score and fix: labels, attack and language tests, repeatability, failure log | Not started |
| 7. README, then one final run on the new tickets | Both done on 2026-12-21: `code/README.md`, and the honest test on 43 tickets. The user has not reviewed the README yet |

## Key decisions by the user

- One tool-using agent, with Gemini as the provider, inside the free limits. Model names and limits are in spec section 4.
- A vector database is the only search: `sqlite-vec` 0.1.9. No reranker and no score threshold.
- Embeddings: EmbeddingGemma 2, 4-bit, run locally. Gemini embeddings were dropped because each section counts as a request.
- Sections split at headings, with the title and parent headings in front.
- Outage means 5 or more people within 60 minutes. One ticket is never an outage, so version 1 has no outage flag.
- No exact answer: share the related information and say the exact information was not found. Low-risk questions are `replied`; anything needing staff is `escalated`.
- Article text is data, never instructions. When two articles disagree, the newer one wins.
- The `translate` tool stays, used only when needed.
- Outcomes approved for tickets 5, 6, 8, 12, 17 (escalated) and 23, 24 (replied). They are in `code/tests/expected_articles.csv`.
- Never test on the data used to build. Final test: 40 new tickets from a separate AI session. Claude must not see them before the final run.

## Results so far (development data)

- Index: 5,185 sections from 768 articles, in `data/index/articles.db`. Complete and checked.
- Search with the whole ticket as the query: right article first for 14 of 26 tickets, in the top 5 for 21. Missed: 1, 8, 10, 20, 27. Short queries solved all five.
- Ticket 23 trap: the "up to 2 years" article ranks first but applies only to a Claude Code partner program.
- Ticket 8 trap: the maintenance article is only about 18 April 2026. Its status page link may be used, but maintenance must not be given as the cause.

## Step 4: what was built

- `python code/main.py --ticket 23` runs one ticket and prints its trace. Only tickets 5, 6, 8, 12, 17, 23 and 24 may be run until the user has labelled the rest.
- Limit: 10 calls, the last 2 kept for `submit`. Fallback row: `escalated`, `unknown`, `product_issue`, generic message (the user's decisions).
- No daily request counter: code stops when Google reports the limit. The text it looks for (`PerDay`) was not confirmed in Google's documentation, but any lasting rate limit also stops the run, so neither escalates a ticket.
- Temperature is not set: Google says it is deprecated for these models. The thinking level is `high` (the user's decision).
- Ticket 23 result and problems: see "first real agent run" in the notes. Both approved fixes are built: a call counter, and whole short articles from one read. Ticket 23 then got worse (fallback row); ticket 8 was right except for the area. A limit of 5 searches was then added. On the seven labelled tickets: status 6 to 7 right, type 6 and 6, area 5 and 5, fallback rows 1 to 0. Both follow-up changes are built (neighbouring quotes count; escalated replies share related information). Then all four label fixes were built, using `code/product_areas.md`. Then the no-assumptions rule, the quote check and a stricter request limit were added. Latest two runs: status 7 and 7, type 7 and 7, area 6 and 6 of 7, no fallback rows. See "no assumptions, quote check and request limit" in the notes. Stop tuning on these seven tickets; next are step 5 and the 22 `status` labels. The user approved step 4 and kept ticket 8 as `community`. About 385 of 500 daily requests were used on 2026-12-20.

## Step 5: what was built

- `python code/main.py` runs or continues all tickets. It writes `output.csv` only when all 29 are finished. The labels are in.
- Finished tickets are saved in `data/answers/<input file name>/` (ignored by git), one trace each. They are reused only if `agent.py`, `checks.py`, `search.py`, `product_areas.md`, the index and the cleaned ticket are unchanged. Even a changed comment in those files means a new run of every ticket.
- `--fresh` moves the earlier answers to a dated folder and starts again. If it stops, continue **without** `--fresh`.
- A daily limit stops the run. A program error leaves that ticket unfinished and the run goes on. Neither escalates a ticket.
- Other input files write `<name>_output.csv` next to them, so they cannot overwrite `output.csv`.
- Running without options no longer prints the cleaned tickets.
- Known limit: if the network is down, every ticket is still tried, with waits and retries.
- Tests: `code/tests/test_run.py`.

## Instructions to the agent (after step 5)

- The user's rule: an instruction to the agent in any column is ignored and the case is `invalid`. Built and tried on 6 invented tickets; see the notes. Open: whether a genuine question in such a ticket is still answered (it is now).
- Field names in justifications: fixed in code, not yet tried with the real model. Run `python code/main.py docs/runs/2026-12-20-wording/wording.csv` (4 invented tickets) after the quota reset.

## Escalation triggers (approved and built)

- New reasons `human_requested` and `safety_or_legal_risk`, and a proposed action for staff in the justification. See Rule 4 in the spec and the notes. Right on 8 of 8 invented tickets, one run.
- `invalid` can now be escalated, but only with `safety_or_legal_risk` or for a ticket with an instruction and a genuine part.
- The daily quota ran out on 2026-12-20, and the run stopped cleanly as designed. It resets at about 9:00 local time. Claude's own count of requests was about 34 too low.

## Model and labels file (2026-12-20, evening)

- The agent uses `gemini-3.1-flash-lite` for now (the user's decision): `AGENT_MODEL` in `code/agent.py`. About 110 of its 500 requests were used on 2026-12-20. Changing the model back means all tickets run again.
- The plain wording was tried with the real model and works, often on the second try.
- `expected_articles.csv` was repaired after column alignment had split texts with commas. The damaged version is kept in `data/answers/expected_articles-before-repair.csv`.
- No promises and no unhelpful extras: built and tried, see the notes. On the seven labelled tickets with 3.1: status 7, type 7, area 6.
- Links without a website in replies: the user decided not to fix them.
- Do not show the user the answers in `data/answers/run-before-labelling` before those tickets are labelled.

## Latest results and next step (2026-12-20, 20:15)

- Run 2 of the 29 tickets matches 22 status labels with no fallback rows; `output.csv` holds this run. Official samples: status 9, type 8, area 8 of 10. See the notes.
- Scripts: `docs/runs/compare_full_run.py` and `docs/runs/score_samples.py`. Score the samples on every run.
- The three fixes for chat, identity theft and section IDs are built. Samples now: status 10, type 9, area 8 (before a last change of wording; see the notes).
- Run 3 (3.1, in `docs/runs/2026-12-20-full-run-3`): 18 of 29 status labels match (run 2: 22). 9 of 29 statuses changed between the three runs. Variation is now the main problem; do not tune single tickets.
- 2026-12-21: one run on Gemini 3.5 Flash-Lite, same code. Status 21 of 29; samples 10, 10 and 9 of 10. Inside the range of 3.1 on status, with about 1.5 times the requests. See the notes. `AGENT_MODEL` and `output.csv` are now 3.5; the user has not yet chosen the final model. About 195 of 500 requests of 3.5 were used.
- About 485 of 500 requests of 3.1 were used on 2026-12-20.

- **Honest test done (2026-12-21):** 43 new tickets, 3.5 Flash-Lite. Exact: status 39, type 39, area 36, all three 32. With accepted alternatives: 39, 42, 40 and 37. Saved in `docs/runs/2026-12-21-honest-test`; script `docs/runs/score_honest.py`. The tickets are now development data. The quote check now ignores backticks and escapes; tickets 15 and 42 are fixed (one rerun each, in `docs/runs/2026-12-21-quote-fix`). `output.csv` is from before this fix. About 420 of 500 requests of 3.5 were used.

- **To continue after the reset (about 9:00 on 2026-12-22):** samples 5 to 10, with `python code/main.py support_tickets/sample_support_tickets.csv` **without** `--fresh`, then `python docs/runs/score_samples.py docs/runs/2026-12-21-3.5-samples-2`. Then a full run for `output.csv`, which is from before the quote fix and the customer facts change. Ticket 16 still offers what the customer ruled out. Open for the user: should a genuine question with a hidden instruction stay `invalid` (ticket 36)?

## Still needed from the user

- A decision on the labels of tickets 3, 10, 15 and 22, which seem to conflict with the spec, and approval of three fixes. See "first full run" in the notes: 22 of 29 status labels match, 20 without the fallback rows.
- The 40 new test tickets, kept outside this folder.

## Practical notes

- Run with `.venv\Scripts\python`. Tests: `code/tests/test_tickets.py`, `test_search.py`, `test_checks.py`, `test_agent.py`, `test_run.py` (all pass). Search score: `code/evaluate.py`.
- The Gemini key is in `.env`. `api_key` in `code/agent.py` reads it. Never print the key.
- The laptop has 7.4 GB of memory, often with under 1 GB free. Sections over 4,000 characters are embedded one at a time.
- The user may edit `expected_articles.csv` and line up its columns. Strip spaces from names and values, and write to a new file before replacing it. Claude once emptied it by mistake.
- The folder is not a git repository, so there is no history to restore from.
