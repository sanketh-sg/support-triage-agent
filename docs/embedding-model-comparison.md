# How we chose the embedding model

Date: 2026-12-20. **Chosen: EmbeddingGemma 2** (text part only, 4-bit version).

An embedding model turns text into numbers, so that search can find articles by meaning. This page records what we tested, what we did not, and the drawback of each model for our data.

**Read this first:** we compared how well each model fits our data and how fast it runs. We did **not** compare which one finds the right articles most often. The choice is the user's, based on fit, size and speed.

## What our data needs

| Our data | What it means for the model |
|---|---|
| 5,185 sections from 768 articles, about 3.4 million characters | Daily limits and speed matter |
| Longest section: 4,854 tokens (counted with EmbeddingGemma 2) | Must accept long text |
| 136 sections, from 102 articles, are over 512 tokens (counted with the BGE model) | A 512-token limit would lose text |
| Articles in English; 1 of the 29 tickets in French | English matters most; other languages help |
| Laptop with a Ryzen 5 5500U, 7.4 GB of memory and no NVIDIA graphics card | Must be small enough to run on the processor |

## How we tested

1. **Gemini:** we sent one real batch of 20 sections, and the user checked the usage in Google AI Studio.
2. **Speed of local models:** we timed real sections on the laptop and scaled up to the full set. The main test used the same 60 sections, 4 at a time. BGE small was timed only in an earlier test of 200 sections, 16 at a time.
3. **Text limits:** we counted the tokens in every section.
4. **Small meaning check:** three questions, one in French, against three sentences. Run on Arctic, Granite and EmbeddingGemma 2 only.
5. **Published details:** languages, text limit and licence came from each model's own page.

All local models were tested in compressed versions.

## Results

| Model | Tested? | 60 sections | Full build (estimate) | One search | Longest text | Languages |
|---|---|---|---|---|---|---|
| Gemini Embedding 2 | Yes, 20 sections | - | About 6 days | Not timed | 8,192 tokens | Not checked |
| BGE small v1.5 | Yes, 200 sections in 11 s | - | About 5 min | Not timed | 512 tokens | English |
| BGE base and large v1.5 | No | - | - | - | 512 tokens | English |
| bge-m3 | No | - | - | - | 8,192 tokens | Over 100 |
| nomic v1.5 | Yes | 19 to 21 s | 25 to 28 min | 0.01 to 0.02 s | 8,192 tokens | English |
| Qwen3 0.6B | Yes | 103 s | About 2 h 20 min | 0.94 s | 32,000 tokens | Over 100 |
| Arctic m v2.0 | Yes | 19 to 21 s | 25 to 27 min | 0.02 s | 8,192 tokens | 74 |
| Granite 311m r2 | Yes | 24 s | About 31 min | 0.02 s | 32,768 tokens | 52 with extra training |
| **EmbeddingGemma 2, 4-bit** | Yes | 29 s | About 39 min | 0.02 s | 8,192 tokens | Over 100 |
| EmbeddingGemma 2, 8-bit | Yes | 43 s | About 58 min | 0.12 s | 8,192 tokens | Over 100 |

In the small meaning check, all three models ranked the right sentence first for all three questions. That is too small to show which is best.

## Drawbacks for our data

- **Gemini Embedding 2:** every section counts as one request, and the limit is 1,000 a day. 20 sections used 20 requests. Each search would also use the quota, and every change to the articles would cost more of it.
- **BGE small, base and large v1.5:** they read only the first 512 tokens, so they would ignore the end of 136 sections without any warning. They are also English only.
- **bge-m3:** its 568M parameters make it almost twice the size of Arctic, so we expected it to be slower. Snowflake's published scores put it behind Arctic in English (48.8 against 55.4), but Snowflake makes Arctic. We did not run it.
- **nomic v1.5:** English only, so a French ticket would have to be translated before searching.
- **Qwen3 0.6B:** about 5 times slower to build than nomic and Arctic, and about 1 second per search. Its 1.1 GB download is heavy for a laptop with about 0.9 GB of memory free at the time.
- **Arctic m v2.0:** no clear weakness for our data. `fastembed` does not include it, so it needs a few extra lines of code.
- **Granite 311m r2:** no clear weakness either. Its scores for right and wrong sentences were close (0.74 to 0.95), so only the ranking is useful. Its longer text limit does not help us.
- **EmbeddingGemma 2:** the slowest of the last three to build. `fastembed` cannot run it, because the model file also expects image, video and audio inputs, so we wrote our own loading code. It is also new, released in autumn 2026.

## Why EmbeddingGemma 2

- It reads our longest section in full, and supports over 100 languages.
- It was the smallest download of the last three: 174 MB, against 311 MB and 313 MB.
- It uses the same text format as Gemini's model, which our code already produced.
- It runs on the laptop, with no key, quota or cost. Its licence is Apache 2.0.

**Arctic and Granite would also have been reasonable choices.** Nothing we measured shows that EmbeddingGemma 2 finds better results than they do.

## What we still do not know

- **Search quality.** We will measure how often the right article is in the top 5 for the 29 tickets. The right articles were written down before any results were seen, in `code/tests/expected_articles.csv`.
- **Exact speed.** Times changed between runs on the same laptop. nomic's estimate was 15 minutes in the 200-section test and 25 to 28 minutes in the 60-section test.

If search quality is poor, test Arctic and Granite on the same list.
