# Choosing the product area

Approved by the user on 2026-12-20. The agent reads this file: it gets "How to decide" and the section for the ticket's company, so edits here take effect without code changes. Keep the headings as they are.

The user's principle: the descriptions help the agent narrow the options. They do not decide by themselves. When areas conflict, the agent gathers the information in the ticket and narrows it down to one.

The topics come from the titles of the articles in each folder and the 10 official samples. Claude has also seen the 29 tickets, so check that no line is written to fit one of them.

## How to decide

1. **Gather the clues in the ticket**, from both the issue and the subject:
   - Who is writing: an individual, a job candidate, an employee of a customer company, an admin, a merchant, a cardholder?
   - Which product, feature or page do they name or describe?
   - What were they trying to do, and what happened?
   - What do they want now?
2. **Shortlist** up to 3 areas whose topics match. A shared word is not a match: the topic must fit the problem.
3. **If more than one is left, compare them with the clues:**
   - Which area covers what the customer wants now, not just something they mention?
   - Which fits who they are and how they use the product?
   - Which one explains all the clues, not only one word?
   - A specific area beats a general one only if the ticket supports it.
4. **Use the articles to understand the problem better**, for example to learn which product a feature belongs to. The folder of an article is a clue, never the decision.
5. **Choose one.** Record the shortlist, the deciding clue and why the others lost. Use only what the ticket says. Never fill a gap with a guess about who the customer is or what they use. If the ticket does not settle it, choose the area that its own words support most and record what is missing.

## HackerRank

| Area | Related topics | Often confused with |
|---|---|---|
| `screen` | Tests a company uses to assess candidates: creating, cloning, variants, sections, test settings, start and end dates, invitations, reinviting, email templates, extra time, retakes, taking the test, proctoring, plagiarism, leaked questions, scores, candidate reports | `community` if the person practises for themselves; `library` if it is about writing a question; `interviews` if it is live |
| `interviews` | Live interviews: scheduling, joining, lobby, audio and video, whiteboard, interview questions and templates, ending an interview, inactivity, scorecards, interview reports | `screen` if there is no live interviewer; `community` for mock interviews; `chakra` if an AI interviews |
| `library` | Questions themselves: question types, creating, editing, tags, test cases, code stubs, project questions, scoring methods, question quality | `screen` if it is about the test that contains the question |
| `settings` | A company's account: users, teams, roles, permissions, locking or removing users, company billing and subscription, password, audit logs, security settings, reports on the account, API, GDPR, safelisting addresses | `community` for a personal account; `integrations` for single sign-on |
| `integrations` | Connecting HackerRank to hiring systems, calendars, scheduling tools, Slack; single sign-on and automatic user setup; integration logs | `settings` if no other system is involved; `skillup` or `chakra` for their own integrations |
| `community` | An individual's use of HackerRank: coding challenges, submissions in practice, prep kits, mock interviews and credits, certificates, contests, resume builder, job search, applying for jobs, profile, username, personal account, personal subscription and payments | `screen` if a company sent the test; `settings` if the person acts for a company |
| `skillup` | Training and certifying a company's own employees: licences, learning, custom certifications, progress dashboards, manager view | `community` for an individual's certificate; `screen` for candidates |
| `engage` | Hiring events: event pages, event emails, event challenge, leaderboard, event candidates and statistics | `community` for public contests |
| `chakra` | The AI interviewer: creating, cloning, inviting candidates, reports | `interviews` for human interviewers |
| `general_help` | HackerRank as a whole: contacting support, release notes, maintenance, deprecated features, AI features and add-on, hiring guides, fairness, campus events, questions before becoming a customer | Any area above, if the ticket points to one product |

## Claude

| Area | Related topics | Often confused with |
|---|---|---|
| `privacy` | Personal or confidential data: what is collected, who can see it, training use, retention, deletion for privacy reasons, website crawling, legal terms, data agreements, certifications, government data requests | `conversation_management` if it is only about organizing chats; `account_management` if it is only about the account |
| `safeguards` | Safety: usage policy, harmful content, warnings, bans and appeals, identity checks, crisis support, vulnerability reports, bug bounty | `privacy` for data use; `troubleshooting` for ordinary errors |
| `account_management` | An individual's account: login, email address, active sessions, deleting the account, exporting data, billing address, coupons, contacting support | `team_and_enterprise_plans` if an organization controls the account; `pro_and_max_plans` for the subscription |
| `conversation_management` | Chats: finding, renaming, deleting, sharing, chat search and memory, incognito chats. Also out-of-scope requests without a company | `privacy` if the worry is private information |
| `features_and_capabilities` | What a feature does and how to use it: projects, artifacts, files, web search, research, extended thinking, skills, plugins, Cowork, Design, Office add-ins, images | `troubleshooting` if it fails; a product area below if the feature belongs to that product |
| `get_started_with_claude` | First steps: what Claude can do, choosing a plan, countries and interfaces, phone verification, gift subscriptions, knowledge cutoff | `pro_and_max_plans` for an existing subscription |
| `personalization_and_settings` | Styles, appearance, language, choice of model, personal preferences | `features_and_capabilities` for what a feature does |
| `troubleshooting` | The Claude app itself failing: error messages, no response, wrong or invented answers, broken links | A product area such as `claude_code` or `amazon_bedrock` if the failure is there; `usage_and_limits` if a limit was reached |
| `usage_and_limits` | Message and length limits, resets, usage bundles | `claude_api_and_console` for API rate limits |
| `pro_and_max_plans` | An individual's paid plan: signing up, changing, cancelling, refunds, invoices, declined cards, extra usage | `team_and_enterprise_plans` for organization plans; `claude_mobile_apps` if bought in a phone app |
| `team_and_enterprise_plans` | An organization's plan: members, seats, owners, admins, roles, joining, losing access, spend limits, billing, analytics, audit logs, retention settings, compliance | `account_management` for a personal account; `identity_management` for single sign-on |
| `identity_management` | Single sign-on, automatic user setup (SCIM, JIT), changing identity provider | `account_management` for an ordinary login |
| `claude_api_and_console` | The API and Console: keys, workspaces, rate limits, connection errors, pricing, API billing, prompt design, research access | `amazon_bedrock` if the API is used through AWS; `claude_code` for that tool |
| `claude_code` | Claude Code: installing, signing in, models, limits, code review, usage reports | `claude_api_and_console` for the API itself |
| `claude_desktop` | The desktop app: installing, deploying, quick entry, desktop extensions, local servers | `connectors` for web connectors |
| `claude_mobile_apps` | The iOS and Android apps: installing, updating, widgets, voice, subscriptions bought in the app | `pro_and_max_plans` if bought on the web |
| `claude_in_chrome` | The Chrome extension: setup, permissions, safety, admin controls, problems | `features_and_capabilities` for web search |
| `connectors` | Connecting Claude to other services: Google Workspace, Microsoft 365, Slack, GitHub, custom connectors, the connector directory | `claude_desktop` for local extensions; `identity_management` for logins |
| `amazon_bedrock` | Claude used through Amazon Bedrock: access, regions, support, failures there | `claude_api_and_console` for Anthropic's own API |
| `claude_for_education` | Claude at universities: setup, students and teachers, learning systems, education accounts | `team_and_enterprise_plans` for ordinary organizations |
| `claude_for_government` | Claude for Government: setup, models, connectors, login | `team_and_enterprise_plans` for ordinary organizations |
| `claude_for_nonprofits` | Claude for Nonprofits: eligibility, setup, nonprofit connectors | `team_and_enterprise_plans` for ordinary organizations |

## Visa

| Area | Related topics | Often confused with |
|---|---|---|
| `travel_support` | Needs that come from being away from home: traveller's cheques, emergency cash, cards that fail or are damaged on a trip, cash machines abroad, exchange rates, preparing for a trip | `general_support` if travel does not matter to the problem |
| `dispute_resolution` | Disputing a charge, goods wrong or not received, refunds from a merchant, how a merchant answers a dispute | `fraud_protection` if the customer did not make the payment |
| `fraud_protection` | Payments the customer did not make, scams, people pretending to be Visa, identity theft, secure online payment checks, fraud prevention | `general_support` for a lost or stolen card; `data_security` for a merchant's data breach |
| `data_security` | Protecting stored card data, a business whose data was exposed, incident reports | `fraud_protection` for a single person's problem |
| `regulations_fees` | Visa rules, minimum or maximum purchase amounts, surcharges, checkout fees, interchange | `merchant_support` if the business needs help accepting cards |
| `merchant_support` | Businesses that accept Visa: accepting cards and cheques, tools, getting started | `dispute_resolution`, `data_security` or `regulations_fees` for those topics |
| `general_support` | Cardholder questions that fit no other area: lost or stolen cards, declined cards, account and bill questions, contacting the card issuer | Any area above, if the ticket points to it |

## No company

Check in this order:

1. The ticket names or clearly describes a company or its product: use that company's list.
2. It clearly asks for something, but not something these companies support: it is out of scope, so use `conversation_management`.
3. Only chat, or a problem or question that does not show which company or product it is about: leave the area blank. This includes "something is not working" without a product. It is unclear, not out of scope.
