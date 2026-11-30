# Models, local running and the public chat

## Which model for which job

| Job | Needs | Suggested |
|---|---|---|
| Weekly ingest + compile + blog | Tool use (web/PubMed search), long context, careful judgment, good writing | A frontier model (e.g. Claude) as a scheduled task, at least until the wiki is mature |
| Lint, graph, formatting | Reliability, little reasoning | Local model or plain scripts |
| Public chat (Q&A over the wiki) | Grounded answers with citations, safety | Local model + retrieval over `wiki/`, or a hosted model behind a small server |

## Running locally on the MacBook Air

Ollama and LM Studio are already installed on this Mac. What fits depends on RAM (Apple menu → About This Mac):

| Unified memory | Realistic local model size (4-bit) | Good for |
|---|---|---|
| 8 GB | 3–4B parameters | Lint, summaries; weak for research |
| 16 GB | 7–14B | Chat over the wiki; simple ingest |
| 24–32 GB | up to ~30B | Decent research drafts, still reviewed |

Model names and quality change fast – pick current open models at setup time, test them on 10 known questions from the wiki, and keep the frontier model for weekly research until local answers match.

## Public chat – architecture options

1. **Local-only (private pilot):** Ollama + a small Python server reading `wiki/` (start with `index.md` + keyword/vector search, e.g. qmd), only on this Mac. Cheapest; not public.
2. **Public, hosted model:** static site + small serverless function calling a hosted model with the wiki as context. Reliable, small running cost, needs an API key and budget cap.
3. **Public, your Mac as server:** exposes your laptop to the internet; only works when it's awake. Not recommended.

## Chat safety rules (system prompt core)
- Answer only from the wiki; cite `[[slug]]` pages and evidence levels; say "the wiki doesn't cover this" otherwise.
- Not medical advice; refer people to their doctor; never suggest delaying treatment.
- If someone describes their own diagnosis or distress, respond warmly, point to their care team and patient organisations (in Denmark: Kræftens Bekæmpelse, Prostatakræftforeningen PROPA).
- No blame framing.
