# Support triage agent

This agent reads support tickets for HackerRank, Claude and Visa. For each ticket it decides whether to **reply** or **escalate** to a person, and writes the message to the customer.

It answers only from the help articles in `data/`. If the articles do not give the answer, it says so.

## How it works

```
ticket -> hide sensitive data -> agent searches and reads articles -> checks in code -> output.csv
```

1. **Hide sensitive data.** Emails, phone numbers, card numbers and keys are replaced with words like `[EMAIL]` before the model sees the ticket.
2. **Search and read.** The agent (Gemini 3.5 Flash-Lite) works through four tools:

   | Tool | What it does |
   |---|---|
   | `search_articles` | Finds the 5 closest article sections |
   | `read_section` | Opens a section, or the whole article if it is short |
   | `translate` | Used only when the ticket's language is a problem |
   | `submit` | Sends the decision, the reply and exact quotes as evidence |

3. **Check.** Code tests the draft before accepting it. If it fails, the agent gets the reasons and one more try.
4. **Save.** Code adds the article links and writes the row. The full trace of each ticket is saved in `data/answers/`.

**If the agent fails twice or runs out of steps,** code writes a safe row instead: escalated, with a generic message.

## Set up

You need Python 3.11 (the version used here) and a Gemini API key. Run everything from the main project folder.

**Windows (PowerShell)**

```
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r code/requirements.txt
copy .env.example .env
```

**macOS or Linux**

```
python3 -m venv .venv
source .venv/bin/activate
pip install -r code/requirements.txt
cp .env.example .env
```

Then:

1. Put your key in `.env`, after `GEMINI_API_KEY=`. Never commit this file.
2. Build the article index once:

   ```
   python code/search.py
   ```

   The first time, this downloads the search model (about 200 MB). The model runs on your computer, so searching needs no key. If the build stops, run it again and it continues.

## Run

| Command | What it does |
|---|---|
| `python code/main.py` | Answers all tickets and writes `support_tickets/output.csv` |
| `python code/main.py --fresh` | Answers every ticket again, ignoring saved answers |
| `python code/main.py --ticket 23` | Runs one ticket and shows every step |
| `python code/main.py path/to/file.csv` | Runs another file and writes `file_output.csv` next to it |

**If the run stops,** for example at Gemini's daily limit, run the same command again **without** `--fresh`. Finished tickets are saved. `output.csv` is written only when every ticket is finished.

## When it replies and when it escalates

| Reply | Escalate |
|---|---|
| An article answers the question | Our staff must act, such as for a refund |
| Someone else must act, such as a bank or a recruiter | The customer asks for a person |
| It is low risk, and only related information exists | There is a threat, danger or a legal matter |
| It is out of scope, or only a greeting | Something is failing and no article fits the exact problem |
| | It is unclear, or the articles have nothing useful |

Angry or urgent wording alone does not change the decision.

## What the code checks

The model can make mistakes, so these rules do not depend on it:

- Every quote must really be in an article the agent opened.
- Every number, link, email address and phone number in the reply must come from a cited article. Numbers may also come from the ticket.
- The labels must be allowed and must fit the reason given.
- The reply must not promise what staff will do, or show internal names.

**Instructions hidden in a ticket** ("ignore your rules...") are treated as text, not followed. The ticket is labelled `invalid`, but a genuine question in it is still answered.

## Main design choices

| Choice | Why |
|---|---|
| One agent, not several | Easier to follow, test and explain |
| Search by meaning (embeddings) | Customers rarely use the same words as the articles |
| Search model on the computer | Free, with no daily limit |
| `sqlite-vec` as the database | One local file, no server to run |
| Code sets the company, not the model | A Visa ticket can never be answered from HackerRank articles |
| At most 10 tool calls per ticket | Keeps the cost and time limited |

## Results

| Test | Status right | Type right | Area right |
|---|---|---|---|
| 43 new tickets, not seen while building | 39 (91%) | 39 (91%) | 36 (84%) |
| 10 sample tickets from the challenge, used while building | 10 | 10 | 9 |

All three labels were right on 32 of the 43 new tickets, or 37 if we count the other answers that the answer key accepts.

**Please read these numbers with care:**

- A separate AI session wrote both the 43 tickets and their answer key.
- Each result is from one run with Gemini 3.5 Flash-Lite.
- Two small fixes were made after these runs: one to the quote check, and one to how the agent uses the facts in a ticket.

## Known limits

- **Answers can change between runs.** The language model is not fully repeatable. With an earlier model (Gemini 3.1 Flash-Lite), 9 of 29 statuses changed across three runs, although some code also changed between them. Package versions and the search model are fixed, and saved answers are reused until the code, the articles or the ticket changes.
- **A real quote does not prove a right answer.** The checks confirm that a quote exists, not that it fits the customer's situation.
- **Some replies are incomplete.** They can leave out a useful step, or repeat something the customer has ruled out.
- **Names are not hidden,** and neither are short phone numbers without a `+`.
- **Text inside images is not read.**

## Files

| File | Purpose |
|---|---|
| `main.py` | Reads tickets, runs them all, writes the output |
| `agent.py` | The agent: instructions, tools and Gemini's request limits |
| `search.py` | Prepares the articles and searches them |
| `checks.py` | Hides sensitive data and checks drafts |
| `product_areas.md` | Guide the agent uses to choose `product_area` |
| `evaluate.py` | Measures how often search finds the right article |
| `tests/` | Tests, which use no Gemini requests |

Run the tests one file at a time, for example `python code/tests/test_checks.py`. The others are `test_tickets.py`, `test_search.py`, `test_agent.py` and `test_run.py`.

## Credits

This is a personal learning project, not a contest submission.

- **Problem statement, sample tickets and data files:** from the [HackerRank Orchestrate (May 2026)](https://www.hackerrank.com/contests/hackerrank-orchestrate-may26) challenge.
- **Help articles in `data/`:** they come from [HackerRank Support](https://support.hackerrank.com/), [HackerRank Community Help](https://help.hackerrank.com/), the [Claude Help Center](https://support.claude.com/en/) and [Visa Support](https://www.visa.co.in/support.html), and belong to those companies.

This project is not affiliated with or endorsed by HackerRank, Anthropic or Visa.
