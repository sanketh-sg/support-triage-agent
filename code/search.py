"""Article search: prepares the help articles once, then finds the closest sections.

Build or resume the index:  python code/search.py
Try a search:               python code/search.py --find "pause subscription" --company HackerRank
"""
import argparse
import functools
import hashlib
import html
import re
import sqlite3
import sys
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import numpy as np
import onnxruntime
import sqlite_vec
from huggingface_hub import hf_hub_download
from tokenizers import Tokenizer

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
INDEX = DATA / "index" / "articles.db"
COMPANIES = ("claude", "hackerrank", "visa")  # folder names in data/

# EmbeddingGemma 2, text part only, compressed to 4 bits. Runs locally, so no key or quota.
MODEL = "onnx-community/embeddinggemma-2-ONNX"
MODEL_FILE = "onnx/model_q4.onnx"
MODEL_VERSION = "daa72c51243991dfcaf9f9137d2c573d8f7790c0"
DIMENSIONS = 768
MAX_TOKENS = 8192
MAX_CHARS = 8000  # longer sections are split, so no section reaches MAX_TOKENS
BATCH_TEXTS = 4
LONG_TEXT = 4000  # characters; texts over this are embedded alone, or 8 GB of memory runs out


@dataclass(frozen=True)
class Section:
    company: str
    folder: str
    title: str
    url: str
    updated: str  # YYYY-MM-DD, or "" if the article has no date
    heading: str  # parent headings and own heading, joined with " > "
    text: str

    @property
    def to_embed(self) -> str:
        """The document format Google gives for this model."""
        name = " > ".join(part for part in (self.title, self.heading) if part)
        return f"title: {name} | text: {self.text}"

    @property
    def id(self) -> str:
        """Changes when the text or model changes, so old embeddings are never reused."""
        key = "\n".join((MODEL, MODEL_FILE, MODEL_VERSION, self.url, self.folder, self.updated, self.to_embed))
        return hashlib.sha256(key.encode()).hexdigest()[:12]


# --- Cleaning and splitting ---

CODE_BLOCK = re.compile(r"(^[ \t]*```.*?^[ \t]*```[ \t]*$)", re.S | re.M)
HEADING = re.compile(r"(#{1,6})\s+(.*)")
LAYOUT_TAGS = r"p|br|span|strong|em|b|i|u|li|ul|ol|div|table|colgroup|col|thead|tbody|tr|td|th|figure|figcaption|code|pre"


def clean_markdown(text: str) -> str:
    """Remove clutter but keep the words, links and tags that are part of the instructions."""
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)|<img\b[^>]*>", "", text)
    text = re.sub(r"</t[dh]>", " | ", text)
    text = re.sub(r"<br\s*/?>|</(?:tr|li)>", "\n", text)
    text = re.sub(rf"</?(?:{LAYOUT_TAGS})\b[^>]*>", " ", text)
    text = html.unescape(text).replace("\xa0", " ")
    text = re.sub(r"\\([$*_<>])", r"\1", text)  # "US\$10" is Markdown for "US$10"
    text = re.sub(r"^_Last (?:updated|modified):.*_$", "", text, flags=re.M)
    return re.sub(r"(?<=\S)[ \t]+", " ", text)


def parse_date(value: str) -> str:
    for pattern in ("%Y-%m-%dT%H:%M:%S", "%b %d, %Y, %I:%M %p"):
        try:
            return datetime.strptime(re.sub(r"(\.\d+)?Z$", "", value), pattern).date().isoformat()
        except ValueError:
            pass
    return ""


def split_long(text: str) -> list[str]:
    """Split at line breaks into pieces of at most MAX_CHARS."""
    # ponytail: later pieces of a split table lose its header row; repeat it if searches need it.
    pieces, current = [], ""
    for line in text.splitlines(keepends=True):
        for start in range(0, len(line), MAX_CHARS):
            chunk = line[start:start + MAX_CHARS]
            if len(current) + len(chunk) > MAX_CHARS:
                pieces.append(current)
                current = ""
            current += chunk
    return [piece.strip() for piece in [*pieces, current] if piece.strip()]


def split_article(raw: str, folder: str) -> list[Section]:
    raw = re.sub("[\u200b-\u200f\u202a-\u202e\u2060\ufeff]", "", raw.replace("\r\n", "\n").replace("\xa0", " "))
    header = re.match(r"---\n(.*?)\n---\n", raw, re.S)
    fields = dict(re.findall(r'^(\w+): "(.*)"$', header[1], re.M)) if header else {}
    full_title = " ".join(fields.get("title", "").split())

    found = []  # (heading path, lines)
    path = []   # (level, heading) from the top down to here
    lines = []
    found.append(("", lines))
    for i, block in enumerate(CODE_BLOCK.split(raw[header.end():] if header else raw)):
        if i % 2:  # a code block: "# comment" in it is not a heading
            lines.append(block)
            continue
        for line in clean_markdown(block).split("\n"):
            match = HEADING.match(line)
            if not match:
                lines.append(line)
                continue
            level, name = len(match[1]), " ".join(re.sub(r"[*`]", "", match[2]).split())
            path = [p for p in path if p[0] < level]
            if name and name != full_title:
                path.append((level, name))
            lines = []
            found.append((" > ".join(p[1] for p in path), lines))

    # Many HackerRank titles have the article's headings stuck on the end. Remove them.
    title = full_title
    if folder.startswith("hackerrank"):
        for heading, _ in reversed(found):
            shorter = title.removesuffix(" " + heading.split(" > ")[-1]) if heading else title
            if not re.search(r" (?:a|an|and|for|in|of|on|or|the|to|with)$", shorter):  # cut mid-phrase
                title = shorter

    date = next((fields[k] for k in ("last_updated_iso", "last_updated_exact", "last_modified") if k in fields), "")
    sections = []
    for heading, lines in found:
        text = re.sub(r"\n\s*\n\s*\n+", "\n\n", "\n".join(lines)).strip()
        if heading.split(" > ")[-1].lower() == "related articles" or not re.search(r"\w", text):
            continue
        pieces = split_long(text)
        for number, piece in enumerate(pieces, start=1):
            part = f" (part {number} of {len(pieces)})" if len(pieces) > 1 else ""
            sections.append(Section(folder.split("/")[0], folder, title, fields.get("source_url", ""),
                                    parse_date(date), (heading + part).strip(), piece))
    return sections


def load_sections() -> list[Section]:
    sections = {}
    for company in COMPANIES:
        for path in sorted((DATA / company).rglob("*.md")):
            if path.name == "index.md":  # only a list of links to the other articles
                continue
            for section in split_article(path.read_text(encoding="utf-8"), path.parent.relative_to(DATA).as_posix()):
                sections[section.id] = section
    return list(sections.values())


# --- Embeddings ---

@functools.cache
def load_model():
    """Downloads the model the first time (about 200 MB), then loads it from disk."""
    def download(name):
        return hf_hub_download(MODEL, name, revision=MODEL_VERSION)

    tokenizer = Tokenizer.from_file(download("tokenizer.json"))
    tokenizer.enable_truncation(MAX_TOKENS)
    tokenizer.enable_padding(pad_id=tokenizer.token_to_id("<pad>"), pad_token="<pad>")
    download(MODEL_FILE + "_data")  # the weights, which the model file loads from the same folder
    return tokenizer, onnxruntime.InferenceSession(download(MODEL_FILE), providers=["CPUExecutionProvider"])


def embed_texts(texts: list[str]) -> list[list[float]]:
    """One embedding of length 1 per text."""
    tokenizer, model = load_model()
    encoded = tokenizer.encode_batch(texts)
    no_media = np.zeros((0, 512), dtype=np.float32)  # the model file also expects these inputs
    vectors = model.run(["sentence_embedding"], {
        "input_ids": np.array([e.ids for e in encoded], dtype=np.int64),
        "attention_mask": np.array([e.attention_mask for e in encoded], dtype=np.int64),
        "image_features": no_media, "video_features": no_media, "audio_features": no_media,
    })[0]
    vectors = vectors / np.linalg.norm(vectors, axis=1, keepdims=True)
    if vectors.shape != (len(texts), DIMENSIONS) or not np.isfinite(vectors).all():
        raise RuntimeError("The embedding model returned unusable values")
    return vectors.tolist()


# --- Database ---

def open_index(path: Path | str = INDEX) -> sqlite3.Connection:
    if path != ":memory:":
        Path(path).parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.enable_load_extension(True)
    sqlite_vec.load(db)
    db.enable_load_extension(False)
    db.executescript(f"""
        create table if not exists sections(
            n integer primary key, id text unique, company text, folder text, title text,
            url text, updated text, heading text, text text,
            position integer);  -- order in the articles; rows are stored by length
        create virtual table if not exists vectors using vec0(
            n integer primary key, company text partition key,
            embedding float[{DIMENSIONS}] distance_metric=cosine);
    """)
    return db


def build_index(db, sections, embed=embed_texts) -> None:
    """Embed what is missing and save after every batch, so a stopped build can continue."""
    saved = {row["id"]: row["n"] for row in db.execute("select id, n from sections")}
    current = {section.id for section in sections}
    with db:
        for old in saved.keys() - current:  # the article or the model changed
            db.execute("delete from vectors where n = ?", (saved[old],))
            db.execute("delete from sections where n = ?", (saved[old],))
    # Similar lengths together, because short texts are padded to the longest in their batch.
    missing = sorted((s for s in sections if s.id not in saved), key=lambda s: len(s.to_embed))
    done = len(sections) - len(missing)
    while missing:
        group = missing[:BATCH_TEXTS]
        if len(group[-1].to_embed) > LONG_TEXT:
            group = group[:1]
        missing = missing[len(group):]
        vectors = embed([section.to_embed for section in group])
        with db:
            for section, vector in zip(group, vectors, strict=True):
                n = db.execute(
                    "insert into sections(id, company, folder, title, url, updated, heading, text)"
                    " values (?, ?, ?, ?, ?, ?, ?, ?)",
                    (section.id, section.company, section.folder, section.title, section.url,
                     section.updated, section.heading, section.text)).lastrowid
                db.execute("insert into vectors(n, company, embedding) values (?, ?, ?)",
                           (n, section.company, sqlite_vec.serialize_float32(vector)))
        done += len(group)
        if done % 100 < len(group) or done == len(sections):
            print(f"{done} of {len(sections)} sections ready", flush=True)
    with db:
        db.executemany("update sections set position = ? where id = ?", [(i, s.id) for i, s in enumerate(sections)])


# --- What the agent uses. Code passes the ticket's company; the model cannot choose it. ---

def _company_filter(company: str) -> str | None:
    company = company.lower()
    if company != "none" and company not in COMPANIES:
        raise ValueError(f"Unknown company: {company}")
    return None if company == "none" else company


def search_articles(db, query: str, company: str, embed=embed_texts, limit: int = 5) -> list[dict]:
    company = _company_filter(company)
    vector = sqlite_vec.serialize_float32(embed([f"task: search result | query: {query}"])[0])
    rows = db.execute(
        "select s.*, v.distance from (select n, distance from vectors where embedding match ? and k = ?"
        + (" and company = ?" if company else "") + ") v join sections s on s.n = v.n order by v.distance",
        (vector, limit, *([company] if company else [])))
    return [{"id": r["id"], "title": r["title"], "folder": r["folder"], "updated": r["updated"],
             "heading": r["heading"], "extract": " ".join(r["text"].split())[:200],
             "score": round(1 - r["distance"], 3)} for r in rows]


def read_section(db, section_id: str, company: str) -> dict | None:
    """The full section, or None if it does not exist or belongs to another company."""
    company = _company_filter(company)
    row = db.execute("select id, company, folder, title, url, updated, heading, text from sections where id = ?",
                     (section_id,)).fetchone()
    return dict(row) if row and company in (None, row["company"]) else None


def read_article(db, section_id: str, company: str) -> list[dict]:
    """All sections of a short article in order, only the asked section of a long one, or [] if not found."""
    section = read_section(db, section_id, company)
    if section is None:
        return []
    rows = [dict(r) for r in db.execute(
        "select id, company, folder, title, url, updated, heading, text from sections"
        " where url = ? and folder = ? and title = ? order by position",
        (section["url"], section["folder"], section["title"]))]
    return rows if sum(len(r["text"]) for r in rows) <= MAX_CHARS else [section]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--find", metavar="TEXT", help="search instead of building")
    parser.add_argument("--company", default="None", help="HackerRank, Claude, Visa or None")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    db = open_index()
    if args.find:
        for r in search_articles(db, args.find, args.company):
            print(f"{r['score']}  {r['title']} > {r['heading']}\n       {r['folder']} | {r['updated']} | {r['id']}")
        return
    build_index(db, load_sections())
    print("Index complete.")


if __name__ == "__main__":
    main()
