#!/usr/bin/env python3
"""Render blog/published/*.md into static HTML pages for the site.

Markdown subset handled: #...###### headers, **bold**, *italic*,
[text](url) links, "- " bullet lists, and a bare "---" horizontal rule.
That is exactly what blog/TEMPLATE.md produces, so a general-purpose
Markdown parser is not needed.

Usage:  python3 ops/render_blog.py          (from the project root)
Output: one .html file per post in _site/blog/. Standard library only.
"""
import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
POSTS = ROOT / "blog" / "published"
OUT = ROOT / "_site" / "blog"

LINK_RE = re.compile(r"\[([^\]]+)\]\((https?://[^)\s]+)\)")
BOLD_RE = re.compile(r"\*\*([^*]+)\*\*")
ITALIC_RE = re.compile(r"\*([^*]+)\*")
HEADER_RE = re.compile(r"^(#{1,6})\s+(.*)$")

PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%(title)s – FoRC blog</title>
<style>
  :root {
    --bg:#fbfaf7; --paper:#ffffff; --ink:#1d2a33; --muted:#5d6a73; --line:#e3e1db;
    --accent:#2f6f8f; --warm:#c0702f; --soft:#eef4f7;
    --serif: "Iowan Old Style", "Palatino Linotype", Palatino, Georgia, serif;
    --sans: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
  }
  * { box-sizing:border-box; }
  body { margin:0; background:var(--bg); color:var(--ink); font:17px/1.65 var(--sans); }
  a { color:var(--accent); }
  .wrap { max-width:720px; margin:0 auto; padding:0 24px; }
  header.top { border-bottom:1px solid var(--line); background:var(--paper); }
  header.top .inner { max-width:720px; margin:0 auto; padding:14px 24px; display:flex; justify-content:space-between; align-items:center; }
  .brand { font-weight:600; letter-spacing:.02em; }
  .brand small { color:var(--muted); font-weight:400; margin-left:8px; }
  header.top nav a { margin-left:18px; text-decoration:none; color:var(--muted); font-size:15px; }
  main.post { padding:48px 0 64px; }
  .byline { color:var(--muted); font-size:14px; text-transform:uppercase; letter-spacing:.06em; margin-bottom:8px; }
  h1 { font-family:var(--serif); font-weight:500; font-size:clamp(28px,4vw,40px); line-height:1.2; margin:0 0 20px; }
  h2 { font-family:var(--serif); font-weight:500; font-size:24px; margin:36px 0 14px; }
  h3 { font-size:18px; margin:24px 0 8px; }
  p { margin:0 0 16px; }
  ul { margin:0 0 16px; padding-left:22px; }
  li { margin-bottom:6px; }
  em { color:var(--muted); }
  hr { border:none; border-top:1px solid var(--line); margin:32px 0; }
  footer { padding:40px 0 60px; color:var(--muted); font-size:14px; border-top:1px solid var(--line); }
</style>
</head>
<body>
<header class="top">
  <div class="inner">
    <div class="brand">FoRC <small>Factors of Remission of Cancer · TINAP</small></div>
    <nav><a href="../blog.html">All posts</a><a href="../index.html">Home</a></nav>
  </div>
</header>
<main class="post">
  <div class="wrap">
    <div class="byline">%(date)s · %(author)s</div>
%(body)s
  </div>
</main>
<footer>
  <div class="wrap">Factors of Remission of Cancer is a research strand of TINAP – Transdisciplinary Innovation Network Against Prostate cancer, a Danish non-profit founded in 2018.</div>
</footer>
</body>
</html>
"""


def parse_frontmatter(text):
    meta, body = {}, text
    if not text.startswith("---"):
        return meta, body
    end = text.find("\n---", 3)
    if end == -1:
        return meta, body
    block, body = text[3:end], text[end + 4:]
    for line in block.splitlines():
        if not line.strip():
            continue
        m = re.match(r"^([a-z_]+):\s*(.*)$", line)
        if m:
            meta[m.group(1)] = m.group(2).strip()
    return meta, body.strip("\n")


def inline(text):
    text = html.escape(text, quote=False)
    text = LINK_RE.sub(r'<a href="\2">\1</a>', text)
    text = BOLD_RE.sub(r"<strong>\1</strong>", text)
    text = ITALIC_RE.sub(r"<em>\1</em>", text)
    return text


def render_body(body):
    lines = body.splitlines()
    blocks = []
    i, n = 0, len(lines)
    while i < n:
        line = lines[i].rstrip()
        if not line.strip():
            i += 1
            continue
        if line.strip() == "---":
            blocks.append(("hr", None))
            i += 1
            continue
        m = HEADER_RE.match(line)
        if m:
            blocks.append((f"h{len(m.group(1))}", m.group(2)))
            i += 1
            continue
        if line.startswith("- "):
            items = []
            while i < n and lines[i].rstrip().startswith("- "):
                items.append(lines[i].rstrip()[2:].strip())
                i += 1
            blocks.append(("ul", items))
            continue
        para_lines = [line]
        i += 1
        while (
            i < n
            and lines[i].strip()
            and not lines[i].rstrip().startswith("- ")
            and lines[i].strip() != "---"
            and not HEADER_RE.match(lines[i])
        ):
            para_lines.append(lines[i].rstrip())
            i += 1
        blocks.append(("p", " ".join(para_lines)))

    parts = []
    for kind, content in blocks:
        if kind == "hr":
            parts.append("<hr>")
        elif kind == "ul":
            items = "".join(f"<li>{inline(item)}</li>" for item in content)
            parts.append(f"<ul>{items}</ul>")
        elif kind.startswith("h"):
            parts.append(f"<{kind}>{inline(content)}</{kind}>")
        else:
            parts.append(f"<p>{inline(content)}</p>")
    return "\n".join(parts)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    if not POSTS.exists():
        print("No blog/published directory; nothing to render.")
        return
    count = 0
    for path in sorted(POSTS.glob("*.md")):
        meta, body = parse_frontmatter(path.read_text(encoding="utf-8"))
        page = PAGE % {
            "title": html.escape(meta.get("title", path.stem), quote=False),
            "date": html.escape(meta.get("date", ""), quote=False),
            "author": html.escape(meta.get("author", ""), quote=False),
            "body": render_body(body),
        }
        (OUT / f"{path.stem}.html").write_text(page, encoding="utf-8")
        count += 1
    print(f"Rendered {count} post(s) to {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
