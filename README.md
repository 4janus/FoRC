# Factors of Remission of Cancer (FoRC)

A long-running, AI-assisted research strand within **TINAP** – Transdisciplinary Innovation Network Against Prostate cancer (www.tinap.org).

**Question:** What do people who experience an unexpected (spontaneous / "radical") remission of cancer have in common – biologically, psychologically, socially and culturally – and what can be learned from it for prevention and treatment? Prostate cancer is the main focus; all cancers with documented remissions are in scope.

## How this folder works

This is an **LLM Wiki** (Andrej Karpathy's pattern, April 2026): instead of re-reading raw documents for every question, an AI agent *compiles* sources into a persistent, interlinked set of markdown pages that grows with every source.

| Folder | What it holds | Who writes it |
|---|---|---|
| `raw/` | Immutable sources: papers, notes, transcripts, conversations | Humans + agent (append only) |
| `wiki/` | Compiled knowledge: concepts, evidence, people, traditions, questions | The agent |
| `graph/` | Knowledge graph built from the wiki (`graph.json`) | `build_graph.py` |
| `blog/` | Weekly posts: `drafts/` → (human review) → `published/` | Agent drafts, human approves |
| `site/` | Public web page explaining the research goals | Agent + human |
| `ops/` | How the weekly cycle, models and chat are run | Humans |

**Start here:** `AGENTS.md` is the operating manual every agent (Claude, a local model, any tool) must read first.

## Weekly cycle (summary)

1. **Ingest** – search PubMed/medRxiv/news for new remission-related sources → `raw/`
2. **Compile** – update or create wiki pages, grade evidence, link everything
3. **Lint** – check for contradictions, orphan pages, unsupported claims
4. **Graph** – `python3 graph/build_graph.py`
5. **Blog** – draft one post in `blog/drafts/` from what changed this week
6. **Human review** before anything is published

See `ops/weekly-cycle.md`.

## Ground rules

- Nothing here is medical advice. No page may suggest delaying or replacing effective treatment.
- Every claim carries an evidence level (see `AGENTS.md`). Survivor testimony and tradition are recorded respectfully – and labelled as what they are.
- No "you didn't believe enough" framing, ever.
