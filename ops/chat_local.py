#!/usr/bin/env python3
"""Ask the FoRC wiki – local chat pilot (Ollama, runs only on this Mac).

Usage (from the project root, in Terminal):
    ollama list                                   # see which models you have
    python3 ops/chat_local.py --model <name>      # e.g. a ~20-30B instruct model
    python3 ops/chat_local.py --model <name> --show-sources
    python3 ops/chat_local.py --dry-run           # test retrieval without a model

The script finds the most relevant wiki pages for each question (simple keyword
scoring, always including overview.md), sends them to the local model with the
FoRC safety rules, and prints a cited answer. Standard library only.
"""
import argparse
import json
import math
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WIKI = ROOT / "wiki"
OLLAMA = "http://localhost:11434/api/chat"
TOP_K = 5

SYSTEM = """You are "Ask the wiki", the public assistant of Factors of Remission of Cancer (FoRC), a research strand of TINAP (Transdisciplinary Innovation Network Against Prostate cancer).

Rules:
1. Answer ONLY from the wiki pages provided below. If they do not cover the question, say so plainly and suggest what the research team could look into.
2. Cite pages as [[slug]] and state the evidence level (A-E) for factual claims. A = systematic reviews/consistent RCTs, B = single RCT or large controlled study, C = case reports/series, D = self-reported accounts, E = theory/tradition.
3. You do not give medical advice. Never suggest delaying, reducing or replacing treatment. Encourage people to discuss decisions with their medical team.
4. Never suggest that anyone's cancer progressed because of their beliefs, attitude or lack of faith.
5. If someone describes their own diagnosis, fear or distress, respond warmly and briefly, and point them to their care team and patient organisations (in Denmark: Kræftens Bekæmpelse, and PROPA for prostate cancer).
6. Describe healing traditions respectfully.
7. Answer in the language the question is asked in. Be clear and concise."""

TOKEN = re.compile(r"[a-zæøåäöü0-9]+")
STOP = set("the a an and or of to in is are was were be for on with as by at it this that what how why do does can".split())


def tokens(text):
    return [t for t in TOKEN.findall(text.lower()) if t not in STOP and len(t) > 2]


def load_pages():
    pages = {}
    for p in sorted(WIKI.rglob("*.md")):
        if p.stem in {"log", "index"}:
            continue
        text = p.read_text(encoding="utf-8")
        pages[p.stem] = {"text": text, "tokens": tokens(text + " " + p.stem.replace("-", " ") * 3)}
    return pages


def retrieve(question, pages, k=TOP_K):
    q = set(tokens(question))
    n = len(pages)
    df = {}
    for pg in pages.values():
        for t in set(pg["tokens"]):
            df[t] = df.get(t, 0) + 1
    scored = []
    for slug, pg in pages.items():
        if slug == "overview":
            continue
        counts = {}
        for t in pg["tokens"]:
            if t in q:
                counts[t] = counts.get(t, 0) + 1
        score = sum((1 + math.log(c)) * math.log(1 + n / df[t]) for t, c in counts.items())
        if score > 0:
            scored.append((score, slug))
    scored.sort(reverse=True)
    return ["overview"] + [s for _, s in scored[:k]]


def ask(model, messages):
    body = json.dumps({"model": model, "messages": messages, "stream": False,
                       "options": {"temperature": 0.2}}).encode()
    req = urllib.request.Request(OLLAMA, data=body, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            return json.loads(r.read())["message"]["content"]
    except OSError as e:
        sys.exit(f"Could not reach Ollama at {OLLAMA} ({e}). Is the Ollama app running?")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", help="Ollama model name (see `ollama list`)")
    ap.add_argument("--show-sources", action="store_true", help="print which wiki pages were used")
    ap.add_argument("--dry-run", action="store_true", help="only show retrieval, no model call")
    ap.add_argument("question", nargs="*", help="ask one question and exit")
    args = ap.parse_args()
    if not args.dry_run and not args.model:
        ap.error("--model is required (run `ollama list` to see your models), or use --dry-run")

    pages = load_pages()
    history = []
    print(f"FoRC wiki loaded: {len(pages)} pages. Not medical advice. Type 'quit' to exit.\n")

    def handle(question):
        slugs = retrieve(question, pages)
        if args.dry_run or args.show_sources:
            print("  sources:", ", ".join(slugs))
        if args.dry_run:
            return
        context = "\n\n".join(f"=== [[{s}]] ===\n{pages[s]['text']}" for s in slugs)
        messages = [{"role": "system", "content": SYSTEM + "\n\nWIKI PAGES:\n" + context}]
        messages += history[-6:] + [{"role": "user", "content": question}]
        answer = ask(args.model, messages)
        history.extend([{"role": "user", "content": question}, {"role": "assistant", "content": answer}])
        print("\n" + answer + "\n")

    if args.question:
        handle(" ".join(args.question))
        return
    while True:
        try:
            q = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if q.lower() in {"quit", "exit", "q"}:
            break
        if q:
            handle(q)


if __name__ == "__main__":
    main()
