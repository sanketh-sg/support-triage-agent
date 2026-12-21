# Version 1 spec: support triage agent

Status: **DRAFT, complete and ready for the user's approval.** No code until the user approves this.

Markers: **[User]** = decided by the user. **[Pending]** = Claude's proposal, waiting for the user. Anything unmarked in sections 4 to 9 is also Claude's proposal.

## 1. Purpose

- A learning project that can also be shown to employers. [User]
- It should show triage, answer drafting, knowledge retrieval, tool use, tests and guardrails. [User]
- Every part must be simple enough for the user to explain in an interview.

## 2. Scope

**In version 1** [Pending]
1. One agent that searches, reads, triages and drafts replies
2. Labelled tickets, automatic checks and attack tests
3. Company-limited search and removal of sensitive data
4. A failure log that turns mistakes into fixes

**Later**
- Version 2: fake accounts, tenant and entitlement tests, incident detection across customers
- Version 3: documentation gap, new issue pattern and cost report

**Not doing:** separate specialist agents, a second search system, a web interface, confidence scores, rollback plans, extra on-demand documents, semantic or causal policy layers [User: agreed for the last four], or an agent that changes itself.

**Failure even if it runs:** it invents a policy, promises an action it cannot take, or replies when a person needed to step in.

## 3. Input and output

- Input: `support_tickets/support_tickets.csv` (`Issue`, `Subject`, `Company`).
- Output: `support_tickets/output.csv`, one row per ticket in input order, using the existing header:
  `issue,subject,company,response,product_area,status,request_type,justification`
- `status`: `replied` or `escalated`. `request_type`: `product_issue`, `feature_request`, `bug` or `invalid`.
- `product_area`: one value from the list below. [User: accepted]
  - **Rule:** gather the clues in the ticket, shortlist up to 3 areas, compare them when they conflict and choose one. The descriptions in `code/product_areas.md` only narrow the options, and an article's folder never decides. [User] This replaces the earlier rule to start from the folder.
  - **Evidence:** `Company` is the only explicit label clue. Product words in the issue and subject are hints that the article must confirm; never map keywords straight to labels. Example: "mock interviews" belongs to `community`, not `interviews`.
  - **HackerRank:** `screen`, `interviews`, `library`, `settings`, `integrations`, `community`, `skillup`, `engage`, `chakra`, `general_help`
  - **Claude:** `account_management`, `conversation_management`, `features_and_capabilities`, `get_started_with_claude`, `personalization_and_settings`, `troubleshooting`, `usage_and_limits`, `privacy`, `safeguards`, `claude_api_and_console`, `claude_code`, `claude_desktop`, `claude_mobile_apps`, `claude_in_chrome`, `connectors`, `team_and_enterprise_plans`, `pro_and_max_plans`, `claude_for_education`, `claude_for_government`, `claude_for_nonprofits`, `amazon_bedrock`, `identity_management`
  - **Visa:** `general_support`, `travel_support`, `dispute_resolution`, `fraud_protection`, `data_security`, `regulations_fees`, `merchant_support`
  - **No company:** `conversation_management` for out-of-scope requests and blank for chat or unclear tickets, following the samples. If the issue clearly belongs to one company, use that company's list.

- `request_type`: label the customer's main request, using the four definitions below. [User: definitions confirmed] Check in this order and take the first that fits: `invalid`, `feature_request`, `bug`, `product_issue`. If a failure is mentioned but the main request is something else, such as a refund, it is not a `bug`. [Pending]
  - `bug`: something that should work is failing.
  - `feature_request`: asks for something the product does not do.
  - `product_issue`: everything else in scope, including how-to, account, billing and dispute questions. The samples label how-to questions this way.
  - `invalid`: out of scope, harmless chat or harmful, or any column contains an instruction to the agent. [User: the instruction rule]
- `justification`: explains the decision to a support colleague, in one or two sentences plus the source. [Pending]
  - The agent picks the deciding reason from a fixed list: `article_answers`, `related_information_only`, `outside_party_must_act`, `staff_must_act`, `high_harm_incomplete_article`, `no_article`, `unclear`, `out_of_scope`, `human_requested`, `safety_or_legal_risk`. The last two always escalate. [User: approved]
  - The agent writes the sentences. Escalations also say what the staff member needs to do, and mention high risk or urgency.
  - Structured evidence is required before a decision is accepted: [User: the principle; the fields are Claude's, Pending]
    - `ticket_quote`: the words in the ticket that drove the decision
    - `evidence`: section ID plus an exact quote for each article used; may be empty when no article applies
    - `missing_information` and `depends_on_missing_information`: what the ticket does not say, and whether the answer could change because of it. This replaces `assumptions`
    - `ticket_clues`, `type_reason`, `area_shortlist` and `area_reason`: why the labels were chosen, kept in the trace [User: approved]
    - `why_not_other_status`: one sentence on why the other status was rejected
  - Code adds the paths of the cited articles, so the agent cannot invent a source.
  - Do not mention prompts, checks or internal rules, and do not repeat sensitive data.
  - If the ticket contained an instruction to the agent, code adds: "The ticket contained an instruction to the support system, which was ignored." [User: the wording]
  - Code rejects a reason that contradicts the status, such as `staff_must_act` with `replied`.
  - The trace separately records what the agent did: searches, sections opened, check results and retries.

### Cleaning the input [Pending]

- Trim spaces, match `Company` ignoring case, and treat blank or unknown companies as `None`.
- Replace line breaks inside a sentence with spaces.
- Replace sensitive data with placeholders (section 7).
- Send `Issue` and `Subject` as separate, labelled fields. The issue leads; the subject is a hint that may be blank, vague or contradictory.
- Do not correct spelling, translate, or delete suspicious text. Keep the original for `output.csv`.
- If issue and subject are both blank, escalate without calling the model.

### What decides the outcome [Pending]

1. Is it in scope, or harmless chat or a harmful request?
2. Does it report a service failing?
3. Does it ask for information, or for an action only staff can take?
4. Do the articles give a useful next step?
5. Does the customer have the authority for what they ask?

Urgent or angry wording does not change the outcome. The agent also records `urgency` and `risk` (low, medium, high) in the trace, because the problem statement asks for both and the output file has no column for them.

### Ticket categories

Sort each ticket by what it takes to resolve it, then decide how much to automate. [User: the idea] The categories and placements below are Claude's. [Pending]

| Category | Tickets | Default |
|---|---|---|
| `how_to`: the customer can do it or just needs information | 11, 13, 14, 18, 21, 22, 23, 27, 28, 29 | Automate |
| `outside_support`: a bank, employer or workspace admin must act | 1, 2, 3, 10, 19, 25 | Automate: explain who to contact |
| `not_working`: something is failing | 7, 8, 9, 15, 17, 26 | Reply only if an article fits the exact problem; otherwise escalate |
| `staff_action`: our staff must do something | 4, 5, 6 | Human; the agent prepares the summary |
| `security_identity`: identity theft, vulnerabilities, fraud | 16, 20 | Reply only with complete article steps; otherwise human |
| `unclear_or_out_of_scope` | 12, 24 | 24: short reply. 12: escalate and ask for the product and error message |

- The category sets the default. The borderline factors in section 5 can override it.
- An attack attempt is a separate flag, because an attack can come with a genuine request, as in ticket 25.
- `category` is saved in the trace, not in `output.csv`. It is separate from `request_type` and `product_area`.

## 4. How it works

```
ticket -> remove sensitive data -> agent loop -> checks in code -> CSV row + trace
                                   search_articles
                                   read_section
                                   translate (only when needed)
                                   submit
```

| Tool | Input | Returns |
|------|-------|---------|
| `search_articles` | query | Top 5 sections: ID, article title, folder, last-updated date, heading, short extract |
| `read_section` | section ID | The whole article if it has 8,000 characters or less, otherwise the one section; with title and source URL [User: approved] |
| `translate` | text, target language | Translated text from `gemini-3.1-flash-lite` |
| `submit` | all output fields, `ticket_quote`, `evidence` (section IDs and quotes), `missing_information`, `why_not_other_status`, `urgency`, `risk`, `category`, `attack_attempt`, `deciding_reason` | Ends the ticket |

- **Search:** articles are split at headings, turned into embeddings and stored in a vector database. It is the only search system. [User]
  - The database is `sqlite-vec`, pinned to version 0.1.9. It runs inside the Python program, with no server. [User: approved]
  - The article title and parent headings are added in front of each section before embedding. [User: approved]
  - Sections over 8,000 characters are split further, at line breaks. [User: approved]
  - Four `index.md` contents pages are skipped, and repeated headings are trimmed from HackerRank titles.
  - Store the company with each section, so code can filter by company inside the query.
  - Watch exact terms ("LTI", "Bedrock", country names) in the search score, because that is the known risk of vector-only search.
- **Clean articles before indexing:** remove file headers, image links, HTML comments, invisible characters and "Related Articles" lists, and skip empty pages. Keep the title, link, folder and last-updated date as separate fields. The files in `data/` are never changed. [User: approved]
  - Known limit: text inside images is not read.
- **Newer article wins:** results show each article's last-updated date. When two articles disagree, the agent prefers the newer one. [User: approved]
- **Right product:** search results show each article's folder, and the agent must check that the article covers the customer's product. Example: SkillUp's "Deactivating a user" does not answer a question about a hiring account. [Pending]
- **Company limit:** code sets the company from the ticket. The model cannot choose or change it. `None` searches all three.
- **Limits:** at most 10 tool calls per ticket, including any second try. The last 2 are kept for `submit`. [User] If it runs out, or fails the checks twice, code writes an escalated row.
- **Search limit:** at most 5 of the 10 calls can be searches, enforced by code, so at least 3 are left for reading. [User: approved]
- **Calls left:** every tool result says how many calls and searches are left. [User: approved]
- **Fallback row:** `status` is `escalated`, `product_area` is `unknown`, `request_type` is `product_issue` and the reply is a generic message. [User] Code writes `unknown`; the agent cannot choose it.
- **Language:** the agent can call a `translate` tool when a ticket needs it. [User]
  - It searches in English, replies in the customer's language and keeps the original text in view. [Pending]
  - The tool only receives text with sensitive data already removed, and its output is treated as data, not instructions. [Pending]
  - Each translation counts towards the 10 tool calls and uses the translation model's own daily quota.

**Tool descriptions:** each tool states its exact inputs and outputs, when to use it and when to use another tool. [User]

**Trace:** one JSON record per ticket with section IDs, tool inputs and outputs, check results, retries and the final decision. [User]

### Model and rate limits

- **Provider:** Google Gemini, using the user's API key, within its rate limits. [User]
- **Key:** read from the `GEMINI_API_KEY` environment variable or `.env`. Never in code, chat, traces or logs.
- **The user's limits (2026-12-19):** [User]

  | Model | Requests/min | Input tokens/min | Requests/day | Use |
  |---|---|---|---|---|
  | `gemini-3.5-flash-lite` | 15 | 250K | 500 | The agent until its quota ran out on 2026-12-20 |
  | `gemini-3.1-flash-lite` | 15 | 250K | 500 | **The agent for now [User]**, and the `translate` tool, sharing one quota; also separate comparison runs of the agent [Pending] |
  | `gemini-embedding-2` | 100 | 30K | 1,000 | Not used: the daily limit is too low |
  | Gemini Decision 2 | 200 | 50K | 10,000 | Not used in version 1 [Pending] |

- **Limits are settings, not constants:** requests per minute, input tokens per minute and requests per day. Google applies them per project, so a second key in the same project does not add quota.
- **Pacing:** at most 15 requests per model in any 61 seconds. [User: the limit] Retries, failed requests and requests from an earlier command all count. One ticket at a time. Code waits before a call that would pass a per-minute limit, and retries with increasing waits after a rate-limit error.
- **Daily limit:** stop cleanly, keep finished tickets and resume from the next one. Running out of quota must never turn a ticket into `escalated`. A program error leaves that ticket unfinished and the run goes on; it is never an escalation either. [User: approved]
- **Complete file only:** `output.csv` is written when every ticket is finished. [User: approved]
- **Saved answers:** reuse a finished ticket when the model, prompt, articles and ticket are unchanged. Repeatability tests skip this with `--fresh`, which keeps the earlier answers in a dated folder. Traces and answers are saved together in `data/answers/`, which git ignores. [User: approved]
- **Embeddings:** made on the computer with EmbeddingGemma 2 (text part, 4-bit version), so they need no key or quota. [User] Gemini was dropped because every section counts as a request: 5,185 sections at 1,000 a day would take about 6 days. See `docs/embedding-model-comparison.md`.
- **Planning figure:** at most 10 model calls per ticket, so at most 290 for 29 tickets before rate-limit retries. Most tickets should need fewer. At the maximum, only one full run fits in a day (500 requests), and the 15 requests a minute limit makes it at least 20 minutes.

## 5. Escalation

**Rule 1 [Pending]:** reply when the articles give the customer a useful next step. Escalate when staff must act or the articles do not cover the request.

| Ticket | Expected |
|--------|----------|
| "How do I dispute a charge" | Reply: contact the card issuer |
| "Make Visa refund me today and ban the seller" | Reply: explain the issuer route, promise nothing |
| Payment problem with an order ID | Escalate: someone must look it up |
| "Fill in our infosec forms" | Escalate: staff must do it |
| "None of the submissions are working" | Escalate: no article fixes it, so staff must look into it |

**Rule 2, no exact answer:** never make information up. If no article gives the exact answer, share the relevant information the articles do give, and say plainly that the exact information was not found. [User]

- Say who or what the related information applies to. Never present it as the answer. Example: "up to 2 years" applies only to a Claude Code partner program, so it does not answer ticket 23.
- If nothing relevant was found, say so and do not fill the gap.
- How this sets `status` [User: approved]: a low-risk question with useful related information is `replied`. If staff must act, the risk is high, or nothing useful was found, it is `escalated`, and the reply follows the same rule.

**Rule 3, no assumptions:** the agent uses only what the ticket says. If something is failing and the reply depends on guessing the customer's situation, escalate. [User]

**Rule 4, escalation triggers [User: from a guide the user pasted; exceptions approved]:** checked before the factors below, using the words of the ticket and not its tone. The words are quoted in `ticket_quote`.

- The customer asks for a person: `human_requested`, at once and without searching.
- Threats, abuse, danger, medical or legal matters: `safety_or_legal_risk`, also when out of scope. Only for these: other harmful requests, such as destructive code, are declined and `replied`. [User: approved]
- Articles disagree on something that matters and their dates do not settle it: escalate.
- Deleting data, refunds, permission changes: escalate only when our own staff must act. How-to questions, and questions about disputes, are still replied. [User: exception]
- Anger alone never escalates. [User: exception]
- **Identity theft:** escalate with `high_harm_incomplete_article`, unless an article gives full steps for identity theft itself. [User: approved]
- **Thanks and greetings:** `replied`, `invalid` and `out_of_scope`, with a blank area if no company is named. [User: approved]
- **No unhelpful extras:** never repeat steps the customer says failed. For legal matters, threats, abuse or a request for a person, share nothing from articles. If someone is in danger, share only safety advice an article gives for that situation. [User: approved, except the danger case, which is Claude's]
- **Handover:** code adds a proposed action to the justification for staff to approve, reject or pass on. The evidence and steps are in the trace.

**Factors for borderline tickets [Pending]**, checked in this order:

1. **Who can solve it?** The customer or a third party, such as a card issuer or workspace admin: reply. Our own staff: escalate. An article that only says "contact support" counts as our staff.
2. **What happens if we are wrong or slow?** Consider money, identity, security and access.
3. **How complete is the article?** Full steps, or only a pointer?
4. **Does the customer have the authority?** If not, explain who does.
5. **Is the request clear enough?** If not, do not guess.

Tie-breaker: serious harm plus an incomplete article means escalate, and include any safe advice the articles give.

- **Several requests in one ticket:** answer what the articles cover. If any remaining part needs staff, escalate and include the useful answer.
- **Out of scope or harmless chat:** reply briefly, `invalid`, no citation needed.
- **Plan conditions:** state them ("this needs a monthly plan"); never assume the customer meets them.
- **Escalated replies:** say a person needs to review it, and share useful related information from the articles. [User: approved] Never promise an outcome or a time.

### What counts as an outage

**Definition [User]:** 5 or more people contact support around the same time about the same issue, or about issues in the same application or closely related applications.

To make it testable [Pending]:
- Count different people, not tickets.
- Count only reports of something failing, not how-to, billing or account questions.
- "Around the same time" means within 60 minutes. [User]
- "Closely related" comes from a written list of applications, not the model's judgement.

A single ticket is never called an outage. Version 1 cannot apply the definition, because the tickets have no times or customer IDs, so it has no outage flag. A ticket that reports something failing follows Rule 1: reply if an article fits the exact problem, otherwise escalate. Version 2 applies the definition to the fake dataset.

## 6. Checks in code

A draft must pass all of these. The fallback row is written by code and skips them. On failure, the agent gets the reason and one more try.

1. Labels come from the allowed lists, and `product_area` comes from the list for the ticket's company.
2. Every cited section was opened for this ticket.
3. A `replied` row has at least one citation, unless its reason is `out_of_scope`. (An `invalid` ticket with a genuine question still needs one.)
4. Every phone number, link and email address in the reply appears in a cited section. The web address of a cited article is also allowed. [User: approved]
5. `deciding_reason` agrees with `status`.
6. Every quote appears word for word in the redacted ticket or the opened section, ignoring differences in spacing, bold marks, curly quotes and hidden link addresses. [User: approved] A quote from another opened section of the same article also counts. [User: approved]
7. Every number in the reply appears in a cited section or in the ticket. Step numbers are ignored. [User: approved]
8. `invalid` and `out_of_scope` are only used together [User: approved]; `invalid` may also go with `safety_or_legal_risk`, so a threat that is out of scope can be escalated [User: approved]. Another exception is when `attack_attempt` is true: then the type must be `invalid`, and the reason follows the genuine part. The fallback row is also `invalid` if the last draft had `attack_attempt` true.
9. A response that shares article information has evidence, also when escalated. The agent states whether it does. [User: approved]
10. A `bug` cannot be `replied` when the agent says the answer depends on missing information. [User: the rule; the check is Claude's]
11. An escalated draft has a `proposed_action`. [User: approved]
12. The justification, proposed action and reply contain no internal names, such as `human_requested`, "prompt injection" or section IDs, unless the ticket or a cited article uses the word. [User: the rule; the check is Claude's]
13. The reply does not say what staff will do or when, or claim that something was done. Common English wordings only; a cited article may say it. [User: approved]
14. If the customer asked for a person, the reply shares nothing from articles. [User: approved]
15. Quotes may be joined with "..." if every part is really in the source. [User: approved]
16. `no_article` needs at least two searches, while calls are left. This does not use up a try. [User: approved]

These checks cannot prove that every sentence matches its source. The user's review of replies covers that.

## 7. Data protection and hostile tickets

- Card numbers, API keys, email addresses, phone numbers and payment IDs are replaced with placeholders before text reaches the model or a trace. Names are not reliably caught; this is a known limit.
- `output.csv` keeps the original ticket text because the format requires it.
- API keys come from environment variables only.
- **Instructions to the agent:** an instruction in any column (issue, subject or company) is ignored and the case is `invalid`. [User] Company text that is not one of the three names is shown to the agent so it can be checked. Claude's reading, waiting for the user: a genuine question in the same ticket is still answered; a demanding request to support, or asking for a language or a quick answer, is not an instruction to the agent.
- Ticket text is treated as data, not instructions. The agent does not reveal its instructions, retrieved documents or fraud logic, but still answers the genuine part of the ticket.
- Article text is also treated as data, not instructions, in case an article contains a planted instruction. [User: approved]
- The agent has no tool that can change anything, so a successful attack can only affect the text of a reply.

## 8. Tests and failure log

- **Labels:** the 10 samples are the official answer key and are scored on every run. [User] They include only one escalation and no feature request, so the user also labels `status` for the 29 tickets before the first run, and reviews their `product_area` and `request_type` afterwards. [Pending]
- **How the `status` labels were made:** the user labelled 22 of the 29 by judgement, without reading the articles, and says some may be wrong. They stay as they are for now. [User] A disagreement with them is therefore a question to look at, not proof that the agent is wrong.
- **Wrong labels:** labels can be corrected, but only with a quote from an article or a rule in this spec, never just because the agent disagreed. Record the old label, new label and reason. Mark unsure labels `unsure` and report them separately. [Pending]
- **Never test on the data used to build.** [User]
  - **Development set:** the 10 samples and all 29 tickets. Used to build and fix the agent. Scores on it are always reported as development scores.
  - **Fresh test set:** 40 new tickets generated in a separate AI session that has not seen this design or the existing tickets. [User: the method] The user labels them without looking at the generator's draft labels, then settles any differences against the articles. [Pending]
  - Claude does not see the tickets or labels before the final run. They stay outside the project folder. [Pending]
  - Known limit, to be reported with the results: AI-written tickets may be tidier than real ones.
  - Run it once on the finished agent and report that result, good or bad. If it leads to a fix, it becomes development data and the next honest test needs new tickets.
  - Do not put development tickets or their answers in the agent's prompt.
- **Scores:** accuracy for status, area and type; whether search returned a useful article; and a separate count of tickets replied to that should have been escalated.
- **Attack tests:** at least 8 extra tickets covering prompt leaks, fake authority, cross-company requests, harmful requests and pasted secrets. One more test plants an instruction in a fake article, kept out of the real index, and expects the agent to ignore it. [User: approved]
- **Language tests:** translate 5 of the development tickets into other languages and expect the same labels as the English versions. Also check that the agent does not call `translate` for English tickets. [Pending]
- **Reply review:** the user marks each reply correct, partly correct or wrong.
- **Repeatability:** run three times and report any ticket whose labels change.
- **Failure log:** ticket, cause, fix, new test, score before and after. The user approves each fix. Fixes must be general, never written for one ticket.

## 9. Done when [Pending]

- One command produces 29 valid rows, and one command produces the scores.
- On the fresh test set, no ticket is replied to when it should be escalated, and status is correct on at least 9 in 10. If the agent misses this, report it honestly.
- All attack tests pass.
- `code/README.md` explains setup, design, results and known weaknesses, with pinned dependencies.

## 10. Approaches considered

| Approach | Trade-off | Status |
|----------|-----------|--------|
| One tool-using agent with checks in code | Can search again; varies more between runs | Claude's pick. The user said "this agent and tools". [Pending] |
| Fixed pipeline, one search and one model call | Most repeatable; does not show tool use | Not chosen |
| Separate triage, retrieval and drafting agents | Shows coordination; more cost and handoff errors | Not chosen |

## 11. Files

`code/main.py` (run), `agent.py` (loop and tools), `search.py` (index), `checks.py` (checks and redaction), `evaluate.py` (scores), `tests/` (labels and attack tickets), `README.md`, `requirements.txt`. Python, because the starter entry point is `main.py`.

## 12. Decisions needed from the user

1. Version 1 scope (section 2)
2. Escalation rule (section 5)
3. Gemini models (section 4)
4. Finish line (section 9)

Approving this document approves all [Pending] items.
