# Weekly research cycle

Run once a week (proposed: Sunday night, so a draft is ready for review Monday). Every step follows `AGENTS.md`.

## 1. Ingest (≈ 60% of the effort)
Search, for items published or indexed in the last 7 days plus one backlog topic:
- PubMed: `"Neoplasm Regression, Spontaneous"[MeSH]`, `spontaneous remission cancer`, `spontaneous regression prostate`, `placebo cancer`, `psychoneuroimmunology cancer`, `active surveillance lifestyle prostate`
- medRxiv/bioRxiv: oncology, immunology categories
- News/web: integrative oncology, cultural healing and cancer (label as such)
- The "To ingest next" list in the latest `raw/` files

Save each batch to `raw/YYYY-MM-DD_<topic>.md`.

## 2. Compile
Update/create wiki pages; grade evidence; update `index.md`, `overview.md`; append to `log.md`.

## 3. Lint
Contradictions, unsupported claims, *(unverified)* items, missing pages, orphans. Record in `log.md`.

## 4. Graph
`python3 graph/build_graph.py` → `graph/graph.json`, `graph/graph.html`.

## 5. Blog draft
Write `blog/drafts/YYYY-MM-DD_<slug>.md` using `blog/TEMPLATE.md`:
- 600–900 words, one theme from this week's changes, plain language for patients, families and funders
- every factual claim tagged with evidence level and linked source
- one "from another culture" or "from another discipline" angle when the week allows
- fixed closing disclaimer

## 6. Human review → publish
A TINAP person reads, edits and moves the post to `blog/published/`, then posts it on the website. **The agent never publishes on its own.**

## Backlog topics (rotate one per week)
1. Coley's toxins and infection-triggered regression
2. Open-label placebo – evidence base
3. Stress, cortisol and prostate cancer biology
4. Active surveillance cohorts – who does better?
5. Spontaneous regression in neuroblastoma, melanoma, kidney cancer – what they teach about prostate
6. Healing traditions: India, Brazil, Japan, Denmark
7. Danish registry possibilities
8. TINAP RCA framework and differentiation
