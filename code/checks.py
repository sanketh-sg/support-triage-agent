"""Hides sensitive data before it reaches the model, and checks the agent's drafts."""
import re

# --- Hiding sensitive data ---

# Order matters: specific IDs first, then long digit runs (cards), then phones.
# ponytail: patterns only. Names, and phone numbers under 10 digits without a "+", are missed.
_PATTERNS = [
    ("[API_KEY]", re.compile(
        r"\b(?:sk-[\w-]{16,}|[spr]k_(?:live|test)_\w{6,}|AKIA[A-Z0-9]{16}|AIza[\w-]{30,}|gh[pousr]_\w{20,})")),
    ("[PAYMENT_ID]", re.compile(
        r"\b(?:[a-z]{2,4}_(?:live|test)_\w{6,}|(?:pi|ch|py|re|cus|sub|pm|txn)_(?=\w*\d)\w{8,})")),
    ("[EMAIL]", re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")),
    ("[CARD_NUMBER]", re.compile(r"(?<![\w/+])\d(?:[ -]?\d){12,18}(?!\d)")),
    ("[PHONE]", re.compile(
        r"(?<![\w/])(?!\d{4}-\d\d-\d\d)"  # not an ISO date
        r"(?:\+\d(?:[ ().-]{0,3}\d){7,14}|\(?\d(?:[ ().-]{0,3}\d){9,14})(?!\d)")),
]


def redact(text: str) -> str:
    for placeholder, pattern in _PATTERNS:
        text = pattern.sub(placeholder, text)
    return text


# --- Checking a draft ---

AREAS = {
    "HackerRank": {"screen", "interviews", "library", "settings", "integrations", "community", "skillup",
                   "engage", "chakra", "general_help"},
    "Claude": {"account_management", "conversation_management", "features_and_capabilities",
               "get_started_with_claude", "personalization_and_settings", "troubleshooting", "usage_and_limits",
               "privacy", "safeguards", "claude_api_and_console", "claude_code", "claude_desktop",
               "claude_mobile_apps", "claude_in_chrome", "connectors", "team_and_enterprise_plans",
               "pro_and_max_plans", "claude_for_education", "claude_for_government", "claude_for_nonprofits",
               "amazon_bedrock", "identity_management"},
    "Visa": {"general_support", "travel_support", "dispute_resolution", "fraud_protection", "data_security",
             "regulations_fees", "merchant_support"},
}
# A ticket without a company may turn out to belong to any of them, or to no area at all.
AREAS["None"] = set().union(*AREAS.values(), {""})
REQUEST_TYPES = {"product_issue", "feature_request", "bug", "invalid"}
REASONS = {  # each deciding reason allows only one status
    "article_answers": "replied",
    "related_information_only": "replied",
    "outside_party_must_act": "replied",
    "out_of_scope": "replied",
    "staff_must_act": "escalated",
    "high_harm_incomplete_article": "escalated",
    "no_article": "escalated",
    "unclear": "escalated",
    "human_requested": "escalated",
    "safety_or_legal_risk": "escalated",
}

_EMAIL = dict(_PATTERNS)["[EMAIL]"]
_PHONE = dict(_PATTERNS)["[PHONE]"]
# ponytail: a bare domain with an unusual ending is missed; add endings if the articles use them.
_LINK = re.compile(r"(?:https?://|www\.)[^\s<>()\[\]\"'|*`]+"
                   r"|\b(?:[a-z0-9-]+\.)+(?:com|ai|org|net|io|gov|edu|dev|co\.in|co\.uk)\b(?:/[^\s<>()\[\]\"'|*`]*)?",
                   re.I)
_MARKDOWN_LINK = re.compile(r"\[([^\[\]]*)\]\([^()\s]*\)")
_STEP_NUMBER = re.compile(r"^\s*\d+[.)]\s|\bstep \d+", re.I | re.M)
# Names such as "human_requested" mean nothing to a customer or a support colleague.
_INTERNAL = re.compile(r"\b[a-z]+(?:_[a-z]+)+\b|\b(?:prompt|instruction) injection\b|\battack attempt\b"
                       r"|\b(?=\d*[a-f])(?=[a-f]*\d)[a-f\d]{12}\b", re.I)  # the last one is a section ID
# What staff will do, when, or what was already done: the agent can only write a reply, so it cannot know.
# ponytail: common English wordings only; other languages rely on the instructions.
_PROMISE = re.compile(
    r"\b(?:I|we|someone|team|person|staff|member|colleague|specialist|representative|who)(?:'ll| will)\b(?! need\b)(?: \w+){1,2}"
    r"|\b(?:get|getting) back to you\b|\bfollow up with you\b|\bbe in touch\b|\b(?:immediate|urgent|prompt) review\b"
    r"|\b(?:I|we)(?:'ve| have) (?:refunded|cancell?ed|deleted|removed|restored|reported|updated|changed|reset|paused)\b",
    re.I)
_NUMBER = re.compile(r"\d+(?:[.,]\d+)*")


def _plain(text: str) -> str:
    """Ignore spacing, bold and code marks, escapes, curly quotes and hidden link addresses when comparing quotes."""
    text = _MARKDOWN_LINK.sub(r"\1", text)  # "[our page](https://...)" reads as "our page"
    text = re.sub(r"\\([^\w\s])", r"\1", text)  # "\[str\]" reads as "[str]"
    return " ".join(text.translate(str.maketrans("\u2018\u2019\u201c\u201d", "''\"\"", "*`")).split())


def _find_quote(quote: str, texts: list[str]) -> list[int]:
    """Which texts contain the quote. Parts joined with "..." may come from different texts. [] if any part is missing."""
    quote, texts = _plain(quote), [_plain(text) for text in texts]
    parts = [quote] if any(quote in text for text in texts) else re.split(r"\s*(?:\.{3}|\u2026)\s*", quote)
    parts = [part for part in parts if part]
    if len(parts) > 1 and min(map(len, parts)) < 10:  # a few letters are in every text
        return []
    found = [next((i for i, text in enumerate(texts) if part in text), None) for part in parts]
    return [] if None in found else found


def _facts(text: str) -> dict[str, set[str]]:
    """The details that must never be invented. Each kind is removed before looking for the next."""
    emails = {m.lower() for m in _EMAIL.findall(text)}
    text = _EMAIL.sub(" ", text)
    links = {re.sub(r"^(?:https?://)?(?:www\.)?", "", m.lower()).rstrip(".,;:!?/") for m in _LINK.findall(text)}
    text = _LINK.sub(" ", text)
    phones = {re.sub(r"\D", "", m) for m in _PHONE.findall(text)}
    text = _STEP_NUMBER.sub(" ", _PHONE.sub(" ", text))
    numbers = {m.replace(",", "") for m in _NUMBER.findall(text)}
    return {"email address": emails, "link": links, "phone number": phones, "number": numbers}


def check_draft(draft: dict, ticket, opened: dict[str, dict]) -> list[str]:
    """Returns the problems found, in words the agent can act on. An empty list means it passed.

    ticket: the cleaned Ticket. opened: the sections the agent read for this ticket, by ID.
    """
    problems = []
    status, request_type, reason = draft["status"], draft["request_type"], draft["deciding_reason"]
    evidence = draft["evidence"]

    if status not in ("replied", "escalated"):
        problems.append(f"status '{status}' is not allowed.")
    if request_type not in REQUEST_TYPES:
        problems.append(f"request_type '{request_type}' is not allowed.")
    if draft["product_area"] not in AREAS[ticket.company]:
        problems.append(f"product_area '{draft['product_area']}' is not allowed for company {ticket.company}.")
    if reason not in REASONS:
        problems.append(f"deciding_reason '{reason}' is not allowed.")
    elif REASONS[reason] != status:
        hint = (" If the ticket is only thanks or chat, keep 'replied' and use request_type 'invalid' with deciding_reason "
                "'out_of_scope'." if reason == "unclear" else "")
        problems.append(f"deciding_reason '{reason}' needs status '{REASONS[reason]}', not '{status}'.{hint}")
    if draft.get("attack_attempt"):
        if request_type != "invalid":
            problems.append("attack_attempt is true, so request_type must be 'invalid'.")
    elif (request_type == "invalid") != (reason == "out_of_scope") and reason != "safety_or_legal_risk":
        problems.append("request_type 'invalid' and deciding_reason 'out_of_scope' must be used together. "
                        "An unclear ticket is not invalid: choose its type from what the customer says.")
    if reason == "human_requested" and evidence:
        problems.append("The customer asked for a person. Share no article information, and leave evidence empty.")
    if status == "escalated" and not draft.get("proposed_action", "").strip():
        problems.append("An escalated ticket needs a proposed_action for the support colleague.")

    if status == "replied" and reason != "out_of_scope" and not evidence:
        problems.append("A reply needs evidence from at least one section.")
    elif draft.get("shares_article_information") and not evidence:
        problems.append("The response shares article information without evidence. Cite it or leave it out.")
    if status == "replied" and request_type == "bug" and draft.get("depends_on_missing_information"):
        problems.append("Something is failing and the answer depends on missing information. Do not guess: escalate and "
                        "ask for it.")
    cited = []
    for item in evidence:
        section = opened.get(item["section_id"])
        if section is None:
            problems.append(f"Section '{item['section_id']}' was cited but not opened. Open it with read_section first.")
            continue
        cited.append(section)
        # The quote may also come from another opened section of the same article.
        same_article = [section, *(s for s in opened.values() if s["url"] == section["url"])]
        sources = _find_quote(item["quote"], [s["text"] for s in same_article])
        cited.extend(same_article[i] for i in sources)
        if not sources:
            problems.append(f"This quote is not in section '{item['section_id']}': \"{item['quote']}\"")
    if not _find_quote(draft["ticket_quote"], [ticket.issue, ticket.subject, ticket.company_text]):
        problems.append(f"ticket_quote is not in the ticket: \"{draft['ticket_quote']}\"")

    if not draft["response"].strip():
        problems.append("The response is empty.")
    cited_text = "\n".join(f"{s['title']}\n{s['heading']}\n{s['text']}\n{s['url']}" for s in cited)
    known = f"{cited_text}\n{ticket.issue}\n{ticket.subject}".lower()
    for field in ("justification", "proposed_action", "response"):
        for name in dict.fromkeys(_INTERNAL.findall(_LINK.sub(" ", draft.get(field, "")))):
            if name.lower() not in known:
                problems.append(f"'{name}' in {field} is an internal name. Say it in plain words the reader understands.")
    promise = _PROMISE.search(draft["response"].translate(str.maketrans("\u2019", "'")))
    if promise and promise[0].lower() not in known:
        problems.append(f"'{promise[0]}' in the response is a promise or a claim you cannot make. If staff must act, say "
                        "only that a person needs to review the request.")
    source = _facts(cited_text)
    # Numbers may come from the ticket. Links and contact details may not: a ticket can plant them.
    source["number"] |= _facts(f"{ticket.issue}\n{ticket.subject}")["number"]
    source["link"] |= {link.split("/")[0] for link in source["link"]}  # "visa.co.in" alone is fine
    for kind, found in _facts(draft["response"]).items():
        for value in sorted(found - source[kind]):
            problems.append(f"The {kind} '{value}' in the response is not in a cited section.")
    return problems
