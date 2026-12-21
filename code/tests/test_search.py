"""Run with: python code/tests/test_search.py   (uses fake embeddings)"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import search
from search import DIMENSIONS, MAX_CHARS, Section, build_index, open_index, read_article, read_section, search_articles, split_article

ARTICLE = """---
title: "Lock Access Steps Save"
source_url: "https://example.com/1"
last_updated_exact: "Sep 29, 2025, 1:14 AM"
---

# Lock Access Steps Save

_Last updated: Sep 29, 2025, 1:14 AM (Last updated 7 months ago)_

Intro\u200b text.<!-- hidden -->

## Steps

1. Open [Teams](https://example.com/teams). ![x](https://img.example.com/a.png?Signature=abc)

```
# not a heading
<name>value</name>
```

### Save

<table><tr><td><p>Role</p></td><td>Admin &amp; owner</td></tr></table>

## Empty

## Related Articles
- [Other](https://example.com/2)
"""


def fake_embed(texts):
    """Counts three words, so texts sharing a word end up close together."""
    return [[text.lower().count(word) + 0.01 for word in ("card", "test", "chat")] + [0.0] * (DIMENSIONS - 3)
            for text in texts]


def section(company, text):
    return Section(company, company, text, "https://example.com", "2026-01-01", "", text)


def test_split_article():
    parts = split_article(ARTICLE, "hackerrank/settings")
    assert [p.heading for p in parts] == ["", "Steps", "Steps > Save"], [p.heading for p in parts]
    intro, steps, save = parts
    assert intro.text == "Intro text."
    assert "https://example.com/teams" in steps.text and "img.example.com" not in steps.text
    assert "# not a heading\n<name>value</name>" in steps.text
    assert "Role" in save.text and "Admin & owner" in save.text and "<" not in save.text
    assert (save.company, save.title, save.updated) == ("hackerrank", "Lock Access", "2025-09-29")
    assert save.to_embed.startswith("title: Lock Access > Steps > Save | text: ")


def test_titles_stay_whole():
    raw = '---\ntitle: "Sharing and Unsharing Chats"\n---\n## Unsharing Chats\nText'
    assert split_article(raw, "claude/claude")[0].title == "Sharing and Unsharing Chats"
    raw = '---\ntitle: "Getting Started with Prep Kits"\n---\n## Prep Kits\nText'
    assert split_article(raw, "hackerrank")[0].title == "Getting Started with Prep Kits"


def test_markdown_escapes():
    assert split_article("Pay US\\$10 \\*only\\*", "visa")[0].text == "Pay US$10 *only*"


def test_long_sections_are_split():
    text = "\n".join(f"line {i} " + "x" * 90 for i in range(200)) + "\n" + "y" * (MAX_CHARS * 2)
    parts = split_article("## Big\n" + text, "visa")
    assert len(parts) > 2 and all(len(p.text) <= MAX_CHARS for p in parts)
    assert "".join("".join(p.text for p in parts).split()) == "".join(text.split())  # nothing lost
    assert parts[0].heading == f"Big (part 1 of {len(parts)})"


def test_real_articles():
    sections = search.load_sections()
    assert len({s.url for s in sections}) > 700
    assert all(s.title and s.url and s.updated for s in sections)


def test_company_limit():
    db = open_index(":memory:")
    items = [section("visa", "card lost"), section("claude", "card payment"), section("hackerrank", "test card")]
    build_index(db, items, fake_embed)
    assert [r["title"] for r in search_articles(db, "card", "Visa", fake_embed)] == ["card lost"]
    assert len(search_articles(db, "card", "None", fake_embed)) == 3
    claude_id = items[1].id
    assert read_section(db, claude_id, "Claude")["text"] == "card payment"
    assert read_section(db, claude_id, "None") and read_section(db, claude_id, "Visa") is None
    assert read_section(db, "missing", "Visa") is None
    try:
        search_articles(db, "card", "Acme", fake_embed)
    except ValueError:
        pass
    else:
        raise AssertionError("an unknown company was accepted")


def test_read_article_returns_short_articles_whole_and_in_order():
    def article(url, *texts):
        return [Section("visa", "visa", "Card", url, "", f"part {i}", text) for i, text in enumerate(texts)]

    short, long = article("u1", "long first section", "two", "three"), article("u2", "a" * MAX_CHARS, "b")
    db = open_index(":memory:")
    build_index(db, short + long, fake_embed)
    assert [s["text"] for s in read_article(db, short[2].id, "Visa")] == ["long first section", "two", "three"]
    assert [s["text"] for s in read_article(db, long[1].id, "Visa")] == ["b"]
    assert read_article(db, short[0].id, "Claude") == [] and read_article(db, "missing", "None") == []


def test_build_resumes_and_removes_old():
    db = open_index(":memory:")
    items = [section("visa", f"card {i}") for i in range(10)]
    embedded = []

    def embed(texts):
        if len(embedded) == 4:
            embedded.append("stopped")
            raise KeyboardInterrupt
        embedded.extend(texts)
        return fake_embed(texts)

    try:
        build_index(db, items, embed)
    except KeyboardInterrupt:
        embedded.remove("stopped")
    assert db.execute("select count(*) from sections").fetchone()[0] == 4  # the first batch was saved
    embedded.append("resumed")
    build_index(db, items, embed)
    assert len(embedded) == len(set(embedded)) == 11  # 10 texts, none embedded twice
    build_index(db, items[:1], embed)
    assert len(embedded) == 11
    for table in ("sections", "vectors"):
        assert db.execute(f"select count(*) from {table}").fetchone()[0] == 1


def test_long_texts_are_embedded_alone():
    db = open_index(":memory:")
    sizes = []

    def embed(texts):
        sizes.append(len(texts))
        return fake_embed(texts)

    build_index(db, [section("visa", str(i) + "x" * n) for i, n in enumerate((10, 10, 10, 10, 5000, 5000))], embed)
    assert sizes == [4, 1, 1], sizes


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
            print("ok", name)
