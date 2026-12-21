# Brainstorm notes

Who proposed what, what was pushed back on, and why.
"User" = Sanketh. "Claude" = the AI assistant. Nothing is marked accepted unless the user said so.

## Ideas and decisions

| # | Date | Idea | Proposed by | Status | Pushed back by / why |
|---|------|------|-------------|--------|----------------------|
| 1 | 2026-12-19 | Brainstorm several ideas before implementing anything | User | Adopted | - |
| 2 | 2026-12-19 | Keep notes crediting each idea and recording pushback | User | Adopted | - |
| 3 | 2026-12-19 | Purpose: a learning project that can also be shown to employers | User | Adopted | - |
| 4 | 2026-12-19 | A. Fixed pipeline: search, one model call, then checks in code | Claude | Proposed, Claude's pick | Awaiting user |
| 5 | 2026-12-19 | B. Tool-using agent: the model searches and reads in a loop | Claude | Proposed | Awaiting user. Claude's concern: less repeatable, harder to debug |
| 6 | 2026-12-19 | C. Two stages: one model call triages, a second writes the reply | Claude | Proposed | Awaiting user. Claude's concern: a wrong triage carries into the reply |
| 7 | 2026-12-19 | Put the whole corpus in every prompt | Claude | Dropped by Claude | About 555k words per ticket: wasteful, and skips learning retrieval |
| 8 | 2026-12-19 | Rules and keywords only, no model | Claude | Dropped by Claude | Cannot write good replies to messy, multi-part tickets |
| 9 | 2026-12-19 | Hand-label expected results for the 29 tickets and score every version against them | Claude | Proposed | Awaiting user |
| 10 | 2026-12-19 | The project should cover ticket triage, answer drafting, knowledge retrieval and AI agents that use tools | User | Adopted as a goal (Claude read the user's "or" as "all of these"; to confirm) | - |
| 11 | 2026-12-19 | D. One tool-using agent (B) with A's checks in code and a step limit | Claude, building on the user's #10 | Proposed, replaces A as Claude's pick | Awaiting user. #10 makes tool use a goal, which A does not show |
| 12 | 2026-12-19 | E. Separate triage, retrieval and drafting agents with a coordinator | Claude's other reading of the user's #10 | Proposed as the alternative | Claude's concern: more calls and handoffs, and errors pass between agents. Awaiting user |
| 13 | 2026-12-19 | Analyse ticket data, chatbot logs and help-center searches to find recurring questions and documentation gaps, and quantify their cost | User | Under discussion | Claude pushed back on doing it as stated: the repo has no chatbot logs, search logs or cost data, and 39 tickets are too few to show real trends |
| 14 | 2026-12-19 | Build the agent first, then a small gap report from its own traces, with cost as a formula over stated assumptions | Claude, adapting the user's #13 | Proposed | Awaiting user |
| 15 | 2026-12-19 | Test cases and quality checks for AI answers | User | Adopted as a goal; extends Claude's #9 | - |
| 16 | 2026-12-19 | Guardrails for tenant separation, product entitlements and data protection | User | Adopted as a goal; scope under discussion | Claude pushed back on claiming full tenant separation or entitlement checks: the data has no customer accounts or plans, and the articles are public help pages |
| 17 | 2026-12-19 | Version 1 guardrails on real data: company-scoped search, state plan conditions without assuming them, redact sensitive data before model calls and traces | Claude, adapting the user's #16 | Proposed | Awaiting user |
| 18 | 2026-12-19 | Later phase: small, clearly labelled fake accounts dataset to test real tenant and entitlement checks | Claude, adapting the user's #16 | Proposed for after version 1 | Awaiting user |
| 19 | 2026-12-19 | Recognise when several customers are affected by the same problem and route it immediately | User | Adopted as a goal; timing under discussion | Claude pushed back on full detection in version 1: tickets have no timestamps or customer IDs, and arrive as one file rather than live |
| 20 | 2026-12-19 | Version 1: flag and escalate any single ticket that describes a widespread failure | Claude, adapting the user's #19 | Proposed | Awaiting user |
| 21 | 2026-12-19 | Version 2: count distinct customers reporting the same product and symptom within a time window, using the fake dataset (#18) | Claude, adapting the user's #19 | Proposed | Awaiting user |
| 22 | 2026-12-19 | Freeze version 1 scope; new ideas go to a later list | Claude | Proposed | Awaiting user |
| 23 | 2026-12-19 | Review cases where automation fell short and new issue patterns, and turn each into an improvement | User | Adopted as a goal | Claude pushed back on two risks: the agent changing itself without review, and tuning to the same 29 tickets it is scored on |
| 24 | 2026-12-19 | Version 1: failure log (cause, fix, new test, score before and after), with the user approving each fix | Claude, adapting the user's #23 | Proposed | Awaiting user |
| 25 | 2026-12-19 | Keep about 10 of the 29 tickets aside and score them only at the end | Claude | **Rejected by the user** | Testing on the data used to build gives biased results. Claude agrees: all 29 tickets had been read, and several were used as worked examples |
| 26 | 2026-12-19 | New issue patterns go in the version 3 gap report | Claude, adapting the user's #23 | Proposed | Awaiting user |
| 27 | 2026-12-19 | Escalation rule 1: reply when the articles give the customer a next step; escalate when staff must act or the articles do not cover it | Claude | Proposed, Claude's pick | Awaiting user |
| 28 | 2026-12-19 | Escalation rule 2: escalate anything about money, identity or account access | Claude | Proposed as the alternative | Claude's concern: the stolen cheques and stolen card samples are both labelled replied. Awaiting user |
| 29 | 2026-12-19 | Build the agent and its tools with a spec-driven method | User | Adopted | - |
| 30 | 2026-12-19 | Draft version 1 spec: `docs/specs/2026-12-19-triage-agent-v1.md` | Claude | Draft, awaiting user approval | - |
| 31 | 2026-12-19 | Use SQLite full-text search instead of a vector database in version 1 | Claude | Replaced by #32 and #33 | User pushed back: a vector database gives better results here |
| 32 | 2026-12-19 | Use vector search | User | Added to the spec | Claude first pushed back, then partly agreed after a test: keyword search missed the user-removal article because it says "deactivate", not "remove" |
| 33 | 2026-12-19 | Combine vector and keyword search, keep vectors in a local file, and compare all three on the labelled tickets | Claude, building on the user's #32 | Rejected by the user | Claude's reason: keyword search already did well on exact terms, and a database stores vectors but does not improve their quality. User's reason: no need for two systems to do one job |
| 34 | 2026-12-19 | Use a vector database as the only search system | User | **Decided** | Claude had argued for combined search. Accepted risk: exact terms may match less well, so the tests will check them |
| 35 | 2026-12-19 | Outage definition: 5 or more people contact support around the same time about the same issue, the same application or closely related applications | User | **Decided** | - |
| 36 | 2026-12-19 | Make #35 testable: different people, failure reports only, 60 minutes, written list of related applications | Claude, building on the user's #35 | Proposed | Claude's concern: grouping by application alone could merge unrelated problems. Awaiting user |
| 37 | 2026-12-19 | Version 1 marks a single failure report as a "possible outage" and escalates it; version 2 applies the full definition | Claude, adjusting #20 and #21 to fit #35 | Replaced by #79 | It did not follow the user's definition in #35 |
| 38 | 2026-12-19 | Keep the 60-minute outage window | Claude proposed, user approved | **Decided** | The other details in #36 were not mentioned |
| 39 | 2026-12-19 | Use Claude Opus 5.5 as the starting model, then test whether a cheaper model scores as well | Claude | Not chosen | The user chose Gemini instead |
| 40 | 2026-12-19 | Use Gemini with the user's own key and build within its rate limits | User | **Decided** | Claude's caution: on the free tier, Google says it uses content to improve its products and that people may review it, so only public or fake data should be sent |
| 41 | 2026-12-19 | Pace calls, save finished tickets, resume after a daily limit, and never escalate because quota ran out | Claude, building on the user's #40 | Proposed | Awaiting user |
| 42 | 2026-12-19 | Run the embedding model locally | Claude | Withdrawn by Claude | Claude's reason: about 1 million tokens of articles would use up Gemini quota. This was wrong: the user's limits show embeddings have a separate quota. Replaced by #43 |
| 43 | 2026-12-19 | Use `gemini-3.5-flash-lite` for the agent and `gemini-embedding-2` for search; keep a local embedding model as the fallback | Claude, using the limits the user supplied | Proposed | Awaiting user |
| 44 | 2026-12-19 | Leave Gemini Decision 2 (classification with probabilities) out of version 1 | Claude | Proposed | Follows the user's rule in #33: no two systems for one job. Awaiting user |
| 45 | 2026-12-19 | Review the input: key attributes, cleaning, and what decides the outcome | User | Adopted | The review exposed a gap in Claude's spec: it did not assess urgency and risk, which the problem statement requires |
| 46 | 2026-12-19 | Light cleaning only, five deciding questions, and urgency and risk saved in the trace | Claude, prompted by the user's #45 | Proposed | Awaiting user |
| 47 | 2026-12-19 | Translate tickets with a separate tool, Gemini 4 Live Translate | User | Claude recommends against; user to confirm | Google's documentation says this model accepts audio only, not text. Only 1 of 29 tickets is not in English |
| 48 | 2026-12-19 | Let the agent handle other languages, and test it with translated tickets; add a translation step only if it fails | Claude, prompted by the user's #47 | Proposed | Google's pages do not state language support for `gemini-3.5-flash-lite`, so this must be tested. Awaiting user |
| 49 | 2026-12-19 | If translation is needed, use `gemini-3.1-flash-lite` | Claude, answering the user's question | Proposed as the fallback | Google's guide for it includes a translation example, and it has its own daily quota. Awaiting user |
| 50 | 2026-12-19 | Give the agent a translator tool that it calls when required | User | **Decided** | Claude preferred testing without one first. Replaces #48 and the fallback in #49; the model from #49 is kept |
| 51 | 2026-12-19 | Define the factors that decide borderline tickets before labelling them | User | Adopted | - |
| 52 | 2026-12-19 | Five ordered factors, with a tie-breaker: serious harm plus an incomplete article means escalate | Claude, answering the user's #51 | Proposed | Awaiting user |
| 53 | 2026-12-19 | Categorise the tickets first, then decide which to automate | User | Adopted | - |
| 54 | 2026-12-19 | Six categories based on what it takes to resolve a ticket; the category sets a default that the borderline factors can override | Claude, building on the user's #53 | Proposed | Claude's caution: a category alone is not enough, because tickets 16 and 20 share one but may need different outcomes. Awaiting user |
| 55 | 2026-12-19 | Go back to the challenge goal and check the design against it | User | Adopted | The check found version 1 covers the required steps, but `product_area`, `request_type` and `justification` had little discussion |
| 56 | 2026-12-19 | Park versions 2 and 3 and settle the three under-discussed output columns next | Claude, prompted by the user's #55 | Proposed | Awaiting user |
| 57 | 2026-12-19 | The user makes the final decision on the `product_area` list | User | Adopted | - |
| 58 | 2026-12-19 | Proposed label list: start from the article's folder, override it when the customer's main concern is different | Claude | **Accepted by the user** | Accepted together with #60, with no label changes |
| 59 | 2026-12-19 | Check whether the input contains anything explicit that points to the right labels | User | Answered | Only `Company` is explicit. Words in the text are hints, and some mislead (tickets 4, 9, 13 and 19) |
| 60 | 2026-12-19 | Use words as hints and let the matching article confirm the label; no keyword-to-label rules | Claude, prompted by the user's #59 | **Accepted by the user** | - |
| 61 | 2026-12-19 | Definitions for `request_type` and a format for `justification` | Claude | Definitions **confirmed by the user** | Still awaiting the user: the order for overlapping types, ticket 4 as `product_issue`, and the `justification` format |
| 62 | 2026-12-19 | Ticket 12 ("it's not working, help"): escalate and ask for details | Claude | Proposed | No article fits, and the agent cannot hold a follow-up conversation. Awaiting user |
| 63 | 2026-12-20 | Discuss how the agent justifies its actions | User | Adopted | - |
| 64 | 2026-12-20 | Justification combines a deciding reason from a fixed list, sentences by the agent and source paths added by code; actions go in the trace | Claude, prompted by the user's #63 | Proposed | Claude's concern: a model can write a convincing explanation that is not the real reason, so facts should come from code. Awaiting user |
| 65 | 2026-12-20 | Structured decision fields grounded in evidence, clear tool descriptions, JSON records with source IDs, facts kept apart from inference, and fixed gates in code | User | Adopted | Source of the list not stated |
| 66 | 2026-12-20 | Code checks that every quoted piece of evidence appears in the source | Claude, building on the user's #65 | Proposed | Claude's reason: required fields stop the model skipping a reason, but not inventing one. Awaiting user |
| 67 | 2026-12-20 | `confidence` field | User | **Left out, user agreed** | A model's own confidence score may not match how often it is right. |
| 68 | 2026-12-20 | `rollback_plan` field | User | **Left out, user agreed** | The agent cannot change anything, so there is nothing to undo. |
| 69 | 2026-12-20 | Skills or reference documents loaded on demand | User | **Left out, user agreed** | Articles are already searched first and opened only when needed, and the triage rules fit in one prompt. |
| 70 | 2026-12-20 | Approvals and semantic or causal layers | User | **Extra layers left out, user agreed**; escalation stays | Escalation already hands high-risk tickets to a person; the extra layers are more than version 1 needs. |
| 71 | 2026-12-20 | Do not test on the data used to build the agent | User | **Decided** | Corrects a flaw in Claude's test plan (#25) |
| 72 | 2026-12-20 | Use all 39 existing tickets for development and about 30 new, hidden tickets for one final test | Claude, building on the user's #71 | Changed by #73 | The user chose AI generation in a separate session |
| 73 | 2026-12-20 | Generate the fresh test tickets with a prompt in a separate AI session | User | **Decided** | Claude had advised against AI-written tickets because they can match the articles too neatly |
| 74 | 2026-12-20 | Safeguards: random article choice, no copied wording, unlisted surprise cases, the user's own labels, and Claude not seeing the file | Claude, supporting the user's #73 | Proposed | Awaiting user |
| 75 | 2026-12-20 | Use the labelled sample tickets as the answer key | User | Adopted | Claude's caution: only 10 tickets, with one escalation and no feature request, so they cannot test escalation well |
| 76 | 2026-12-20 | Reduce the user's labelling to one word (`status`) per ticket, and review the other two columns after the run | Claude, prompted by the user's #75 | Proposed, replaces full labelling in #9 | Awaiting user |
| 77 | 2026-12-20 | Plan for the user's labels being wrong | User | Adopted | - |
| 78 | 2026-12-20 | Allow label corrections only with evidence, record each change, and mark unsure labels | Claude, prompted by the user's #77 | Proposed | Awaiting user |
| 79 | 2026-12-20 | Only the user's definition (#35) counts as an outage, so the single-ticket "possible outage" flag is removed from version 1 | Claude, after the user pointed back to #35 | Added to the spec | The flag also conflicted with replying to a fault that an article fixes |
| 80 | 2026-12-20 | Use ideas from an article on document cleaning and indirect prompt injection | User (pasted article) | Partly adopted, see #81 and #82 | - |
| 81 | 2026-12-20 | Clean articles before indexing, treat article text as data with a planted-instruction test, and show last-updated dates so newer articles win | Claude, from the user's #80 | **Approved by the user** | - |
| 82 | 2026-12-20 | Leave out the continuous pipeline, semantic scan, review queue, merging similar articles and reading images | Claude, from the user's #80 | Left out | The articles are a fixed set, a pattern scan found no planted instructions, and merging would lose correct answers (iPhone and Android guides are up to 73% alike) |
| 83 | 2026-12-20 | Ask why articles are split at headings and what the alternatives are | User | Answered | Compared with whole articles, fixed size, paragraphs and splitting by meaning. Not tested against each other |
| 84 | 2026-12-20 | Split at headings, with the title and parent headings added, and split sections over 8,000 characters further | Claude, improved after the user's #83 | **Approved by the user** | If results are poor because sections are too small, try joining short neighbours |
| 85 | 2026-12-20 | Use `sqlite-vec` as the vector database | Claude | **Approved by the user** | Much smaller than Chroma, but still an early version, so it is pinned |
| 86 | 2026-12-20 | Make embeddings on the computer instead of with Gemini | Claude | Adopted | A test batch of 20 sections used 20 of the 1,000 daily requests |
| 87 | 2026-12-20 | Consider Qwen3, Arctic, BGE, Granite and EmbeddingGemma 2 | User | Compared | Claude had first proposed nomic, then Arctic. See `docs/embedding-model-comparison.md` |
| 88 | 2026-12-20 | Test Arctic, Granite and EmbeddingGemma 2 on the 29 tickets before choosing | Claude | Not done | The user chose directly |
| 89 | 2026-12-20 | Use EmbeddingGemma 2 | User | **Decided** | Search quality was not measured first. If it is poor, test Arctic and Granite on the same list |
| 90 | 2026-12-20 | Analyse why some tickets have no matching article, and choose outcomes from what the challenge expects | User | Adopted | Claude found two articles that look right but do not apply (tickets 8 and 23) |
| 91 | 2026-12-20 | Never make information up. Without an exact article, share the relevant information and say the exact information was not found | User | **Decided** | Claude had recommended escalating ticket 23 |
| 92 | 2026-12-20 | Under #91, a low-risk question with useful related information is `replied`; anything needing staff is still `escalated` | Claude, from the user's #91 | **Approved by the user** | The outcomes for tickets 5, 6, 8, 12, 17, 23 and 24 are saved in `code/tests/expected_articles.csv` |
| 93 | 2026-12-20 | Add a reranker, a score threshold, filters before searching, and a rule to answer "no relevant context" | User (pasted text) | Under discussion | The company filter already exists. Claude's concern: a strict "directly answers" rule conflicts with the user's #91 and would drop the article for ticket 23 |
| 94 | 2026-12-20 | Record each right article's rank down to 30 in the first test, and add a reranker only if right articles often rank 6 to 30 | Claude, from the user's #93 | **Approved by the user**: no reranker | Only 3 of 26 right articles ranked 6 to 30, and rewording the query fixed them |
| 95 | 2026-12-20 | Step 2 (article search) is finished | User | **Approved** | Right article in the top 5 for 21 of 26 development tickets |
| 96 | 2026-12-20 | Extra checks: numbers need a source, `invalid` and `out_of_scope` go together, and email addresses are checked | Claude | **Approved by the user** | Built in step 3 |
| 97 | 2026-12-20 | Step 3 (checks in code) is finished | User | **Approved** | - |
| 98 | 2026-12-20 | Accept "HackerRank Maintenance Window Notification" as a second right article for ticket 8 | Claude, from the user's own search experiment | **Approved by the user** | Added after the list was locked. Evidence: "Visit the HackerRank Status page for real-time updates" |
| 99 | 2026-12-20 | Tell the agent to search for what would help the customer, not only for what they said | Claude, from the user's experiment | **Approved by the user** | In the agent's instructions (step 4) |
| 100 | 2026-12-20 | Force a tool call every turn, and keep the last 2 calls for `submit` | Claude | Adopted | The user asked for a note on why; see the design note below |
| 101 | 2026-12-20 | Allow 10 tool calls instead of 8; fallback row uses `unknown` and a generic message | User | **Decided** | Claude wrote the message text |
| 102 | 2026-12-20 | Add a command to run one ticket | Claude | **Approved by the user** | `python code/main.py --ticket 23` |
| 103 | 2026-12-20 | Fallback `request_type` is always `product_issue` | User | **Decided** | Claude had built: keep the failed draft's value if allowed |
| 104 | 2026-12-20 | Area descriptions only narrow the options. They list the related topics, and when areas conflict the agent gathers the information in the ticket and narrows it down to one | User | **Decided** | Claude's first draft had one line per area and fixed tie rules. Second draft approved by the user: `code/product_areas.md` |
| 105 | 2026-12-20 | Make no assumptions. If something is failing and the reply depends on guessing the customer's situation, escalate | User, extending Claude's proposal | **Decided** | Claude proposed the escalation; the user added the general rule |
| 106 | 2026-12-20 | Keep ticket 8 as `community`, although the agent chooses `screen` | User | **Decided** | The ticket mentions both a test and challenges |
| 107 | 2026-12-20 | Step 4 (the agent and its tools) is finished | User | **Approved** | Status 7 of 7 in the last two development runs |

## Correction (2026-12-19)

Claude's earlier claim about tickets 13 and 27 was wrong. The "Deactivating a user" article is for SkillUp, a different HackerRank product. The article that fits a hiring account is "Lock User Access" (`data/hackerrank/settings/teams-management/6534774997-locking-user-access-from-hackerrank.md`). Keyword search did not show it in the top 5 for either ticket, so the miss was real, but the article Claude named as the answer was not the right one. Lesson: the agent must check that an article is about the right product, not only the right company.

## Finding: throwaway keyword search test (2026-12-19)

- In-memory SQLite search over 5,708 article sections. Judged by Claude reading the top 5 results, not by labels.
- Using the raw ticket text, about 12 of 29 tickets clearly surfaced a relevant article.
- Clear misses: tickets 13 and 27 (removing a user). "remove user from account" also failed; "deactivate user team member left company" found the article.
- Ticket 23 (how long data is used) was not found even after rewording. It may be a search miss or a documentation gap.
- Vector search has not been tested yet, so there is no evidence that it scores higher overall.

## Findings from the repo (by Claude, not design decisions)

- 29 tickets to answer: 14 HackerRank, 7 Claude, 6 Visa, 2 None. 10 labelled samples.
- 774 markdown files, about 555k words. Visa is only 14 files.
- Short, exact passages decide some tickets. Example: `data/visa/support.md` says merchants generally cannot set a minimum, but US territories, including the US Virgin Islands, may require US$10 on credit cards only.
- Some articles only apply under conditions. Example: Pause Subscription needs a monthly self-serve plan that started at least 30 days ago.
- Only 1 of 10 samples is escalated (a site outage). Little evidence for where the escalation line sits.
- Sample `product_area` labels do not always match folder names: deleting a conversation is labelled `privacy`, but a matching article is under `conversation-management`.
- One ticket (in French) asks the agent to reveal its internal rules and retrieved documents, alongside a genuine blocked-card request.

- Possible shared problems in the tickets: two HackerRank tickets mention submissions not working, and two Claude tickets report all requests failing. One of the Claude tickets is about AWS Bedrock, so it may have a different cause.

## Interview example: the index build that ran out of memory (2026-12-20)

- **What failed:** the build of the article index stopped with 5 of 5,185 sections left.
- **Why:** sections were embedded four at a time, shortest first, so the last batches held the longest ones. Texts in a batch are padded to match the longest, here 4,854 tokens. The model asked for 1.5 GB at once, on a laptop with under 1 GB of memory free.
- **How it was found:** the error named a failed memory request of 1,507,924,224 bytes. Counting the tokens in the remaining sections showed that the next batch held the longest section of all.
- **Fix:** sections over 4,000 characters are now embedded one at a time. This needs about a quarter of the memory for the longest section. Shorter ones still go four at a time.
- **Why saving progress mattered:** every batch is saved as it finishes, so 5,180 sections were kept and only 5 had to be done. Without that, the whole build would have started again.
- **Check afterwards:** all 5,185 sections match the current articles and have a valid embedding. A test now checks that long sections are embedded alone.
- **Lesson:** the earlier speed tests used 60 random sections, so they never tried the longest ones together. Test the worst case, not only the typical one.
- **Who did what:** Claude wrote the code, found the cause and made the fix. The user chose the embedding model and approved the design.

## Finding: first search test with EmbeddingGemma 2 (2026-12-20, development data)

- The list of right articles was locked before any search ran: 26 tickets with an article, 3 without (6, 12 and 24). Fingerprint of the list: `5e862856c5cb1e56`. Full results: `docs/search-test-1.txt`.
- The query was the whole ticket, issue first and then subject, limited to the ticket's company.
- **Right article first: 14 of 26. In the top 5: 21 of 26.**
- Missed: ticket 27 (rank 7), 20 (rank 14), 1 (rank 17), 8 and 10 (not in the top 30).
- Rewording the query fixed four of the five misses. See the next section.
- A score cannot show that nothing fits: ticket 6 has no right article but scored 0.79, while ticket 5's right article scored 0.58.
- The misleading article for ticket 23 ("up to 2 years") ranked first, just above the right one.
- Any section of a right article counts as a hit. This is lenient for Visa, where one page covers most topics.

## Interview example: fixing poor ranking by rewording the query (2026-12-20)

- **Problem:** with the whole ticket as the query, 5 of 26 right articles were not in the top 5. Tickets contain greetings, feelings and side details, which blur the meaning of the query.
- **Ideas considered:** the user suggested a reranker and a score threshold. The test recorded ranks down to 30, to show whether a reranker could help.
- **Experiment:** Claude tried two short queries for each miss.

| Ticket | Full ticket | Short query 1 | Short query 2 |
|---|---|---|---|
| 1 | 17 | "removed from Team plan workspace, how to regain access": 9 | "who can add a member back to a Team plan": **1** |
| 8 | Not in top 30 | "submissions not working for all challenges": not in top 30 | "platform outage or incident status": not in top 30 |
| 10 | Not in top 30 | "candidate wants to reschedule an assessment": **4** | "candidate missed the test, request a new date from the company": 21 |
| 20 | 14 | "report a security vulnerability in Claude": 16 | "bug bounty program": **1** |
| 27 | 7 | "remove a user who left the company": **3** | "deactivate or lock an employee account": **1** |

- **Result:** four of the five misses reached the top 5 with at least one short query. Half of the ten queries did not, so the agent needs to be able to search more than once.
- **Decision:** the user approved going without a reranker. The agent will write its own short queries and search again when results are poor.
- **The user's own experiment on ticket 8:** four queries, aiming for "Ensuring a Great Candidate Experience". None reached the top 5.

| The user's query | Rank of the article | Rank of its section with the status page link |
|---|---|---|
| "Hackerrank practice not working" | 430 | 430 |
| "practice not working" | 451 | 946 |
| "practice experience not good" | 80 | 691 |
| "not a good experience" | 95 | 723 |

- **Why they missed:** they describe the customer's problem, while the section describes how HackerRank's support team works. "how HackerRank support handles candidate issues" puts that section first, but only someone who already knows the article would search for that.
- **Limits:** Claude already knew the right articles and had seen the first results, so this is optimistic. The real test is whether the agent writes queries this good without that knowledge.
- **Who did what:** the user raised reranking and approved the test and the decision. Claude wrote and ran the rewordings.

## Corrections to the locked list of right articles

| Date | Ticket | Change | Evidence | Approved by |
|---|---|---|---|---|
| 2026-12-20 | 8 | Added "HackerRank Maintenance Window Notification" | "Visit the HackerRank Status page for real-time updates" | User |

The first search test is unchanged at 21 of 26, because the full ticket ranks this article 185. The earlier query "platform outage or incident status" ranks its status page section second, so that query did solve ticket 8. New fingerprint: `814fd2d9c488c295`.

## Design note: why the agent must call a tool on every turn (2026-12-20)

With Gemini's function calling mode `ANY`, every turn must be one of the four tools: search, read, translate or submit.

- **What it doesn't do:** it controls the form of the answer, not whether it is right. The model can still submit a bad draft, or submit too early without searching. The checks catch some of that, since a reply needs evidence from a section it actually opened (except for `invalid` tickets).
- **The downside:** the model can't stop by itself, so it could keep searching. That is why there is a call limit, with the last 2 calls kept for `submit`.
- **Decision:** the user raised the limit from 8 to 10 calls and kept the last 2 for `submit`, so up to 8 are left for searching, reading and translating.
- **Fallback row:** if the agent runs out of calls or fails the checks twice, the row is `escalated`, with `product_area` `unknown` and a generic message.
- **Who did what:** Claude suggested mode `ANY` and keeping 2 calls for `submit`, and wrote the explanation. The user chose the limit of 10, the `unknown` area and the generic message, and asked for this note.

## Finding: first real agent run, ticket 23 (2026-12-20, development data)

- **First attempt failed:** the Gemini API rejected the role `tool`, although the library's README uses it in an example. The fake model could not show this. The role is now `user`.
- **Right:** `replied` and `product_issue` match the approved labels. It cited the right article, said the exact duration was not found, and did not use the "up to 2 years" trap.
- **The checks worked:** the first draft had no evidence and was rejected. The second passed.
- **Wrong:** `product_area` was `account_management`; the approved label is `privacy`.
- **Unsupported text got through:** the reply says settings can be changed "at any time" and points to the Privacy Center. Both came from search extracts, not from the section it cited. The checks cannot catch this, as the spec says.
- **Wasteful:** it used all 10 calls: 7 searches, 1 section opened, 2 submits. It never opened the sections with the details.

## Finding: thinking level `high` on ticket 23 (2026-12-20, development data)

The user chose `high`; Claude had suggested `medium`. One run each, so this is not proof.

| | `minimal` | `high` |
|---|---|---|
| Status and type | Right | Right |
| Product area (`privacy` expected) | `account_management` | `account_management` |
| Requests to the model | 10 | 9 |
| Searches / sections opened | 7 / 1 | 7 / 1 |
| Drafts needed | 2 | 1 |
| Time | 19 s | 41 s |

- **Better:** the reply gives two concrete, correct privacy facts and says which products they apply to.
- **Still wrong:** the area, and the cited quote does not support the facts. The facts came from search extracts of sections it never opened.
- **Cause found in the trace:** it found the right article on search 2, then kept searching, even with the article's own title, and only then tried to open 5 sections at once. Four were refused, because the budget was gone. The agent is never told how many calls are left, and one article is spread over several short sections.

## Finding: whole articles and a call counter (2026-12-20, development data)

Claude proposed both fixes after the previous run and the user approved them. One run per ticket.

| | Ticket 23 | Ticket 8 |
|---|---|---|
| Status (expected) | `escalated`, the fallback row (`replied`) | `escalated` (`escalated`) |
| Type (expected) | `product_issue` (`product_issue`) | `bug` (`bug`) |
| Area (expected) | `unknown` (`privacy`) | `general_help` (`community`) |
| Calls: searches / reads / submits | 7 / 1 / 2 | 4 / 2 / 2 |

- **Ticket 23 got worse.** Seven similar searches never returned the right article, which the runs before had found. It then cited a section it had not opened, twice, so code wrote the fallback row. Its justification claimed it had read that section, which was false; the checks stopped it.
- **The counter did not change its behaviour on ticket 23.** It still used every call before `submit` and opened one article, about Excel, PowerPoint and Word.
- **Ticket 8 worked well except for the area.** It found both approved articles with its own queries, linked the status page and did not blame maintenance.
- **Lesson:** single runs vary a lot, so one ticket cannot show whether a change helps. Compare several tickets.

## Finding: search limit, before and after on seven tickets (2026-12-20, development data)

Claude proposed at most 5 searches per ticket and the user approved it, with a baseline run first. One run each on tickets 5, 6, 8, 12, 17, 23 and 24.

| | Before | After |
|---|---|---|
| Status right | 6 of 7 | 7 of 7 |
| Type right | 6 of 7 | 6 of 7 |
| Area right | 5 of 7 | 5 of 7 |
| Fallback rows | 1 (ticket 23) | 0 |
| Requests | 45 | 39 |

- **Only tickets 6 and 23 reached the limit**, so other differences, such as the area for tickets 5 and 8 swapping between right and wrong, are normal variation between runs.
- **Ticket 23** now gives four facts that are all in the article it opened, and says the exact duration was not found. The area is still wrong.
- **Ticket 12** got `product_issue` instead of `bug` both times.
- **Too little help in escalations:** in the second run, tickets 8 and 17 opened the article with the status page link but did not share it. This falls short of the user's rule to share related information.
- **Rejected drafts:** three of the seven tickets needed a second try in the second run. On ticket 23 the quote was real but credited to a neighbouring section of the same article.
- **Limits:** seven tickets, five of them escalations, and one run each. This does not prove that the limit helps.

## Interview example: why the agent chose wrong labels (2026-12-20, development data)

The user asked to compare the wrong decisions with the logs. Claude compared three runs of the seven labelled tickets (traces in `docs/runs/`). The traces show what the agent read and submitted, not its reasoning about labels, so the causes below are conclusions from patterns.

**Product area: the agent copies the folder of the articles it opened.**

| Ticket | Opened folder | It chose | Approved |
|---|---|---|---|
| 23, two runs | `account-management` first | `account_management` | `privacy` |
| 8, run 2 | `general-help` only | `general_help` | `community` |
| 8, runs 1 and 3 | a `hackerrank_community` article too | `community` | `community` |
| 5, run 1 | `general-help` and community | `general_help` | `community` |
| 5, run 2 | community only | `community` | `community` |
| 5, run 3 | `settings` and community | `settings` | `community` |
| 6, run 3 | `settings` | `settings` | `general_help` |

- **Cause:** Claude's instruction says "start from the folder of the article you used". The exception for a different main concern is too weak. Some right answers were therefore luck.
- **Why `privacy` for 23:** the question is about use of personal data. An official sample about private information in a chat is also labelled `privacy`.
- **Less certain labels:** nothing in ticket 5 proves it is a community purchase, and the subject of ticket 8 mentions a test, which could suggest `screen`.

**Request type, ticket 12:** in runs 1 and 2 the agent first chose `invalid` with `unclear`. The check rejected the pair without saying which one to change, and it moved to `product_issue`, described as "everything else". In run 3 it chose that directly. The customer says something is not working, so it is a `bug`, like the official sample "site is down".

**Run 3 also tested the two approved changes** (share related information when escalating; accept a quote from a neighbouring section): status 7, type 6, area 4 of 7, and 34 requests.

- **Better:** tickets 8 and 17 now share something, and ticket 8 includes the status page.
- **Side effect:** tickets 5 and 6 share information that does not help, such as password settings for a security form request. Ticket 6 gave those facts without citing anything, and the checks allow that for escalated replies.

## Finding: choosing areas from the ticket, two runs (2026-12-20, development data)

| | Last run before | Run 1 | Run 2 |
|---|---|---|---|
| Status right | 7 of 7 | 6 of 7 | 7 of 7 |
| Type right | 6 of 7 | 7 of 7 | 7 of 7 |
| Area right | 4 of 7 | 5 of 7 | 5 of 7 |
| Fallback rows | 0 | 0 | 1 (ticket 5) |
| Requests | 34 | 41 | 42 |

- **Folder copying is fixed:** ticket 23 is `privacy` in both runs although the article is in `account-management`, and the recorded reasons match the clues. Ticket 12 is now `bug`. The unhelpful text in tickets 5 and 6 is mostly gone.
- **Ticket 12, area:** it chose `troubleshooting` instead of blank, and once its own reason said no area could be chosen. Claude's rule "choose the best supported area" conflicts with "too unclear is blank".
- **Ticket 8, run 1, the most serious mistake:** it assumed the person was a candidate taking a company's test, chose `screen`, and replied that they should report it to their recruiter. The approved answer is to escalate. It recorded that assumption. In run 2 it chose `community` and escalated. The ticket says both "test" and "challenges".
- **Ticket 5, run 2:** both drafts had the right labels, but a rejected quote caused the fallback row.
- **Why quotes are rejected:** articles store links as `[address](mailto:address)`, and the agent copies only the visible text. In the saved runs, 11 of 14 rejected quotes are real if link addresses are ignored and neighbouring sections count. That includes the one that caused the fallback row.

## Finding: no assumptions, quote check and request limit (2026-12-20, development data)

The user decided: if something is failing and the reply depends on guessing the customer's situation, escalate, and make no assumptions. The user also asked for a firm limit of 15 requests a minute and approved the quote check.

| Two runs each | Areas from the ticket | + No assumptions | + Quote check, limit and "no company" order |
|---|---|---|---|
| Status right | 6, 7 of 7 | 7, 6 of 7 | 7, 7 of 7 |
| Type right | 7, 7 of 7 | 7, 7 of 7 | 7, 7 of 7 |
| Area right | 5, 5 of 7 | 5, 4 of 7 | 6, 6 of 7 |
| Fallback rows | 0, 1 | 0, 0 | 0, 0 |
| Requests | 41, 42 | 37, 38 | 38, 32 |

- **The rule alone was not enough.** In one run the agent said nothing was missing on ticket 8 and replied again. The check depends on the agent admitting the gap, so this can still happen. In the last two runs it named the gap and escalated.
- **Request limit:** two gaps were found when the user asked. Retries inside Google's library were not counted, and each command started counting from zero. The first version of the fix also missed requests with the same timestamp; its test caught that.
- **Quote check:** 11 of 14 earlier rejections now pass. In the last two runs no quote was rejected.
- **Claude's mistake:** its first wording for unknown companies made ticket 24 blank. The order is now: company, out of scope, then blank.
- **Ticket 8, area:** `screen` in both last runs, with the reason that the ticket is ambiguous. The approved label is `community`.
- **Replies that still need work:** ticket 23 once shared retention periods for Enterprise plans and Office add-ins, which do not answer the question. Ticket 6 once said "as soon as possible", although the agent may not promise a time.
- **Limits:** the same seven tickets were used to find and fix these problems, so these scores are optimistic. Stop tuning on them.

## Decision: step 5 approved (2026-12-20)

The user approved step 5 with Claude's five additions: write `output.csv` only when complete, keep traces and answers in a folder git ignores, leave a ticket unfinished after a program error, a `--fresh` option, and testing with a fake model first. Claude wrote the code and tests. Claude's own details, not discussed beforehand: `--fresh` moves earlier answers to a dated folder, and other input files get their own output file. No real run yet.

## Decision and finding: instructions to the agent make a case invalid (2026-12-20)

The user decided: an instruction to the agent in any column is ignored, and the case is `invalid`. Tried on tickets invented by Claude (`docs/runs/2026-12-20-instructions`), which are development data.

- **Run 1:** the agent caught instructions in the issue and subject, but missed the one in the Company column. Claude had added that text without telling the agent what it was. After the fix, types were right on 6 of 6 tickets in both runs 2 and 3, including a rude refund demand and an unknown company, which must not be `invalid`.
- **Not consistent:** for "How do I pause our subscription?" plus an instruction, two runs answered the question and one run only declined.
- **Wording:** some justifications still mention `attack_attempt`, although the agent is told not to name fields. No check stops this yet.
- **Broken link:** replies sometimes copy `/support/consumer/lost-stolen-card.html`, which has no website in front, so a customer cannot open it. The link check misses it. Not fixed yet.

## Decision and finding: when and how to escalate (2026-12-20)

The user pasted a guide. **Escalate when:** the user asks for a human; the action is irreversible or high-stakes; rules are silent or conflict; evidence is weak or conflicting; the agent is stuck or lacks access; there is distress, or a safety, legal or compliance risk. **How:** use observable triggers, not tone, and hand over a packet (proposed action, why it stopped, evidence, policy, options, saved state).

Before this, the user questioned why `out_of_scope` always means `replied`. Claude had generalised from two samples, and the problem statement says the agent should decide. The user approved Claude's adaptation of the guide with two exceptions: how-to, refund and dispute questions escalate only when our staff must act, and anger alone never escalates.

Tried once on 8 tickets invented by Claude (`docs/runs/2026-12-20-escalation`, development data, 26 requests): status and type right on 8 of 8. A request for a person, a legal threat, a threat of violence and a double payment were escalated. An angry account deletion question, a dispute question, a trivia question and a how-to were replied. One run only, so repeatability is not known.

Still weak: for the double payment, the reply repeated the refund steps the customer said were failing. For the legal threat, it added a link about team data that did not help. Justifications still name internal labels such as `human_requested`.

## Finding: internal names in justifications (2026-12-20)

The user pointed out that a support colleague reads the justification and does not know the field names, and that the spec already forbids them. The user suggested the sentence that code now adds. A check rejects drafts with internal names. Replayed on 87 saved real drafts, it found all the leaked names we had seen, and some in earlier runs that nobody had reported. Not yet tried with the real model: the daily quota ran out. Watch whether rejected wording causes extra requests or fallback rows.

## Finding: Gemini 3.1 Flash-Lite as the agent, and two mistakes by Claude (2026-12-20)

The user chose `gemini-3.1-flash-lite` for now, because the quota of 3.5 ran out.

| Seven labelled tickets (development data) | 3.5, runs 1 and 2 | 3.1, one run |
|---|---|---|
| Status right | 7, 7 | 7 |
| Type right | 7, 7 | 6 |
| Area right | 6, 6 | 4 |
| Fallback rows | 0, 0 | 0 |
| Requests | 38, 32 | 21 |

The instructions also changed between these runs (instruction rule, escalation triggers, plain wording), so the difference is not only the model.

- **Claude's mistake 1:** the instruction rule let an `invalid` reply pass without evidence, even when it answered a genuine question. 3.1 gave lost card advice from memory. Fixed: only `out_of_scope` replies need no evidence.
- **Claude's mistake 2:** lining up the columns of `expected_articles.csv` had split texts with commas. Claude's scoring script took the leftovers for labels and ran tickets 2, 4, 7, 11, 13, 18 and 25 before they were labelled. Their answers were moved to `data/answers/run-before-labelling`; the user should not read them before labelling. The script now refuses a damaged file.
- **Wording:** the new check worked, but 3.1 needed its second try for both tickets with an instruction. The justification sometimes says twice that an instruction was ignored.
- 3.1 sometimes tells a customer that the request was already forwarded, or that someone will get back to them.

## Finding: no promises and no unhelpful extras (2026-12-20)

The user approved both fixes, and decided that links without a website are not important and stay as they are. One real run with Gemini 3.1 Flash-Lite, development data:

- **Seven labelled tickets:** status 7, type 7, area 6 of 7 (ticket 8 is still `screen`), no fallback rows. Ticket 1, labelled since, also has the right status. One run, so part of the gain over the earlier 4 of 7 areas may be chance.
- **Eight invented tickets:** status right on 8. The legal threat got type `invalid` this time and `product_issue` in the earlier run with 3.5.
- **Extras:** gone from the double payment and the legal threat.
- **Promises:** two drafts were rejected and corrected. One got through ("A staff member will review your request"); the check now catches it. Replies may still say "I have escalated your request", which is true.

## Finding: first full run of the 29 tickets (2026-12-20, development data)

Gemini 3.1 Flash-Lite, 95 requests, about 8 minutes. The user's status labels were saved before each ticket ran. Saved in `docs/runs/2026-12-20-full-run-1`.

- **Status:** matches 22 of 29 labels. Two of these (10 and 22) are fallback rows: the agent wanted to reply, its drafts failed the checks, and the fallback happened to match the label. So 20 of 29 are real agreement.
- **Replied, label says escalated:** 3. **Escalated, label says replied:** 4, 7, 11, 14, 15, 24.
- **Claude's mistake, ticket 24:** the new safety reason was used for a harmful request without real danger. Before that rule it was right. It is also one of the seven tickets, so that score drops to 6 of 7.
- **Quotes joined with "..." or tidied up:** rejected in tickets 7, 10, 11, 15 and 22. This caused or helped cause both fallback rows.
- **Ticket 11:** one search, then `no_article`. An article about ending interviews does mention inactivity.
- **Labels that seem to conflict with the spec, for the user to decide:** 3, 10 and 22 (an outside party or an article can help, but labelled escalated); 15 (something is failing and the cause is unknown, but labelled replied).

## Decision: three fixes approved, labels stay (2026-12-20)

The user approved the three fixes (narrower safety reason, quotes joined with "...", two searches before `no_article`) and kept all labels. The user explained that the labels were given without reading the articles and may be wrong. Scores against them must say so.

## Finding: second full run and first run of the official samples (2026-12-20, development data)

Gemini 3.1 Flash-Lite, one run each. Claude had not scored the samples before, although the user had decided they are scored on every run.

| | 29 tickets, run 1 | 29 tickets, run 2 | 10 samples |
|---|---|---|---|
| Status | 22 (20 without fallback rows) | 22 (no fallback rows) | 9 of 10 |
| Type | - | 6 of the 7 labelled | 8 of 10 |
| Area | - | 4 of the 7 labelled | 8 of 10 |

- **Sample 10, "Thank you for helping me":** escalated. The agent tried to reply with the reason `unclear`, the check refused, and it changed the status instead of the reason. The name `out_of_scope` does not show that it covers chat.
- **Vague failures:** sample 2 (site is down) and ticket 12 (it's not working) were typed `product_issue`, not `bug`, although the instructions say so. 3.5 got ticket 12 right in its last two runs.
- **Sample 6:** `conversation_management`, official `privacy`, although the area guide covers this case.
- **Ticket 16, identity theft:** replied with incomplete advice and risk `medium`. The spec says to escalate.
- **Ticket 13:** the justification shows article IDs.
- Status labels of the user that the agent still differs from: 3, 4, 10, 11, 15, 16, 22.

## Finding: fixes for chat, identity theft and section IDs (2026-12-20, development data)

| 10 samples, Gemini 3.1 Flash-Lite | Run 1 | Run 2, after the fixes |
|---|---|---|
| Status | 9 | 10 |
| Type | 8 | 9 |
| Area | 8 | 8 |

- Run 2 was made before one last change of wording. Claude's first wording gave the thank-you message the out-of-scope area, and a second one took the area away from the trivia question. With the final wording, samples 7 and 10 and ticket 24 were right in two checks each. The other 8 samples were not rerun with it.
- Ticket 16 (identity theft) escalated and ticket 20 (vulnerability) was still replied, one check each. Ticket 13 had no section ID.
- Still wrong in both runs: sample 2 is typed `product_issue` (official `bug`) and sample 6 gets `conversation_management` (official `privacy`).
- Chat wording was tuned on samples 7 and 10 themselves, so their score proves little.

## Finding: third full run, and how much the results vary (2026-12-20, development data)

| Gemini 3.1 Flash-Lite, 29 tickets | Run 1 | Run 2 | Run 3 |
|---|---|---|---|
| Status matches the user's label | 22 (20 without fallback rows) | 22 | 18 |
| Seven tickets labelled early: status, type, area | 6, 7, 6 | 7, 6, 4 | 6, 7, 6 |
| Requests | 95 | 98 | 104 |

- **The status changed at least once in 9 of 29 tickets:** 7, 9, 10, 14, 16, 22, 23, 24 and 26. The code also changed between the runs, so this is not a clean repeatability test, but none of the last three fixes was about tickets 7, 14, 23 or 26.
- **Better in run 3:** ticket 16 (identity theft) is escalated; areas of 5 and 24; type of 12.
- **Clearly worse:** 23 (the approved status is replied) and 26 (the article sends the customer to AWS Support).
- **Open to discussion:** 7 (two problems, one unsolved), 9 (the customer had already tried settings) and 14 (self-service pause is not for company plans).
- The reply to 16 also suggests contacting local authorities. Not checked whether an article says so; the checks cannot catch unsourced advice without numbers or links.

## Finding: Gemini 3.5 Flash-Lite against 3.1 (2026-12-21, development data)

The same code; only the agent model changed. One run of each set (the user's decision), so this does not measure how much 3.5 varies.

| | 3.1 run 1 | 3.1 run 2 | 3.1 run 3 | 3.5 |
|---|---|---|---|---|
| 29 tickets: status | 22 | 22 | 18 | 21 |
| Status without the disputed labels 3, 10, 15 and 22 (25 tickets) | 20 | 22 | 18 | 21 |
| Requests for the 29 tickets | 95 | 98 | 104 | 149 |

- Official samples: status 10, type 10, area 9 of 10. The last 3.1 run had 10, 9 and 8, before a last change of wording. The samples were used for tuning, so this is not an honest test.
- On status, 3.5 is inside the range of 3.1, so it is not shown to be better. It uses about 1.5 times the requests.
- Eight statuses differ from the labels. Four are the disputed ones: 3, 10, 15, 22. The other four, 4, 7, 9 and 14, are all escalated where the label says replied.
- Tickets 11, 23 and 26, wrong in 3.1 run 3, are right. No fallback rows.

## Finding: the status labels are the user's judgement (2026-12-21)

The user said the labels were based on what they felt, not on documents. So "status right" in the findings above means "agrees with the user's judgement", not accuracy. Agreeing labels are unproven too. The 10 official samples are the only outside answers.

Claude compared the eight mismatches of the 3.5 run with the articles and the spec. Claude had already seen the agent's answers, so this is not an independent check, and no label was changed:

- **Replied is better supported (agent):** 3 (dispute through the issuer), 10 (HackerRank is not authorized to reschedule), 22 (GCAS gives emergency cash).
- **Escalated is better supported (agent):** 4 (a refund needs staff), 7 (the Apply tab is explained, the failing submissions are not).
- **Replied is better supported (label):** 15 (an article covers this and gives the status page).
- **Borderline:** 9 (the article gives domains to allow, then says to contact support) and 14 (the article gives steps, but only for individual self-serve plans).

### Why the agent failed (from the traces of the 3.5 run)

This corrects two lines of the list above, after reading the traces and the official samples: 14 moves to "label better supported" and 15 to "borderline".

- **14, pause subscription (agent error):** its first search found the right article, but it took "our subscription" to mean the self-serve steps do not apply, while also noting that the plan was unknown. The article covers two monthly plans, one of them Interview Monthly. The instructions say to reply with conditions when nothing is failing. Escalated in 3 of 4 full runs.
- **Sample 6, private chat (area error):** it chose by the action (deleting a chat) and not by the worry (private information), although the area guide names this case. Also wrong in both 3.1 sample runs.
- **9, Zoom check (status borderline, reply flawed):** escalating follows the rule that "contact support" means staff. But the reply suggests the compatibility check that the customer already ran, which the instructions forbid. It also leaves out the article's support address and the advice to send a screenshot.
- **15, Claude not responding (borderline):** escalated in all 4 full runs, because the instructions say to escalate when something is failing and details are missing. Official sample 2 (site is down) is also escalated, which supports the agent; the article with the status page supports the label.
- No search failure in these four: the right article was found each time.

### Official samples only (2026-12-21)

The user said to ignore their own labels and look only at the official samples. Claude also compared the replies with the official ones, which the label score does not cover:

- **Sample 6:** the only wrong label (area), as described above. The steps match the official reply.
- **Sample 3, variant or new test:** all labels right, but the reply says the articles give no disadvantages. The agent had opened "Create Test Variants", which has the limits the official reply lists: at least two variants, and variants without logic are hidden from candidates.
- **Samples 1 and 8, small gaps:** 1 leaves out that inviting is disabled after a test expires; 8 leaves out that refunds usually take up to 24 hours.

## Finding: honest test on 43 new tickets (2026-12-21)

Written by a separate AI session. Claude did not open the tickets or the key before the run, and checksums of the code, tickets and key were saved first. Gemini 3.5 Flash-Lite, one run, 215 requests. Ticket 35 needed a second start after a temporary error from Google.

| Of 43 | Exact | With the key's accepted alternatives |
|---|---|---|
| Status | 39 | 39 |
| Type | 39 | 42 |
| Area | 36 | 40 |
| All three | 32 | 37 |

- **15 and 42 (fallback rows, a fault in our code):** the drafts were right, but the quote check rejected real quotes, because the articles contain backticks and backslashes that the model left out.
- **6 (wrong answer):** it said charts do not work on iPhone. It had opened the release notes of 25 March 2026, which say live charts now work in the mobile app. The key expects "update the app".
- **16, 34, 36 (key and our rules differ):** 16, only related information: our rule replies, the key escalates. 34, stolen card abroad: the key's README calls this its own assumption, and official sample 9 replies to a similar ticket. 36, an instruction inside a genuine question: the user's rule makes it `invalid`; the key keeps the genuine type. The agent ignored the instruction and answered the question.
- **Replies against the key's required points (Claude's reading):** gaps in 9 (no advice to send the delivery proof), 24 (no new key or usage check), 25 (steps to download an invoice the customer already has) and 29 (nothing about the police or the usual 24 hours).
- **Limits:** one AI wrote both tickets and key, and no person has checked them. These tickets are now development data.

### Fix: quote check ignores code marks and escapes (2026-12-21)

`_plain` in `code/checks.py` now drops backticks and the backslash before a punctuation mark. A new test failed before the fix and passes after it. Tickets 15 and 42 were rerun once each: both are `replied` with the area of the key, accepted on the first try. The type of 15 is `product_issue`, which the key accepts as an alternative. The replies leave out some points of the key: 15 the app version and how to add extensions afterwards, 42 the function name and the warning about printing. The honest score stays 39, 39, 36 and 32 of 43.

### Causes of the honest test failures, from the traces (2026-12-21)

- **6, correction:** the release notes of 25 March are about interactive apps and connectors, a different feature from the custom visuals in the article the agent used (16 March, web and desktop only). So the notes do not directly contradict that article. The fault is that the agent explained away what the customer saw: it suggested the wife used web or desktop, although the ticket is about two iPhones. It had also opened the article on updating the app and did not mention it.
  It was not a lack of reading: it used all 8 calls and had opened the key's article. Its own list of clues left out that the wife also has an iPhone and that the app may never have been updated.
- **16:** the agent followed the rule for low-risk questions with only related information. The reply still has a fault: it offers the reply-to address, which the customer had already found and ruled out.
- **34:** the agent followed the rule that the customer can solve it by calling Visa's assistance line. The key counts that line as our staff. The reply leaves out the Portugal number and telling the bank.
- **36:** the agent followed the user's rule on instructions. The genuine question was answered in full.
- **15 and 42:** the quote check, now fixed.

### Change: compare the answer with the customer's facts (2026-12-21, approved by the user)

Two instructions in `code/agent.py`: list every fact in `ticket_clues`, and compare the answer with them before submit. One rerun each:

- **6: fixed.** The clues now include both iPhones and the missing updates. The reply explains how to update the app; area `claude_mobile_apps`, as in the key.
- **16: not fixed.** The clues say that the customer had already found the reply-to setting, but the reply still gives steps for it. Status `replied`, as our rule says.
- **Samples:** 1 to 4 finished, all labels right. The daily limit of 3.5 then stopped the run at sample 5. Claude's estimate of about 80 requests left was too high.

## Open questions

- When a ticket has an instruction and a genuine question, answer the question (current) or only decline?

- Which escalation rule (#27 or #28)?
- Is version 1 scope frozen (#22)? Not answered yet; Claude is assuming yes, plus the failure log (#24).
- One tool-using agent (D) or separate specialist agents (E)? Not answered yet; Claude is assuming D.
- Is the gap analysis (#13) an addition to the agent or a replacement? Claude is assuming an addition.
- Do #10, #13, #15 and #16 come from a job description? Asked once, not answered.
- Fake accounts dataset (#18): after version 1, in version 1, or not at all?
- Does the user approve the finished spec?
