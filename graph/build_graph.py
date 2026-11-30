#!/usr/bin/env python3
"""Build the FoRC knowledge graph from the wiki.

Nodes: every wiki page (slug = filename without .md), typed by frontmatter.
Edges: typed relations from frontmatter + untyped [[wikilinks]] ("links_to").
Targets that have no page yet become 'missing' nodes (lint will flag them).

Usage:  python3 graph/build_graph.py          (from the project root)
Output: graph/graph.json  and  graph/graph.html (interactive view, no internet needed)
Standard library only.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WIKI = ROOT / "wiki"
OUT = ROOT / "graph"
SKIP = {"index", "log"}
LINK_RE = re.compile(r"\[\[([a-z0-9\-]+)\]\]")


def parse_frontmatter(text):
    meta, body = {}, text
    if not text.startswith("---"):
        return meta, body
    end = text.find("\n---", 3)
    if end == -1:
        return meta, body
    block, body = text[3:end], text[end + 4:]
    current_list = None
    for line in block.splitlines():
        if not line.strip():
            continue
        m = re.match(r"^([a-z_]+):\s*(.*)$", line)
        if m:
            key, val = m.group(1), m.group(2).strip()
            if val == "":
                meta[key] = []
                current_list = key
            elif val.startswith("[") and val.endswith("]"):
                meta[key] = [v.strip() for v in val[1:-1].split(",") if v.strip()]
                current_list = None
            else:
                meta[key] = val
                current_list = None
            continue
        m = re.match(r"^\s*-\s*([a-z_]+):\s*([a-z0-9\-]+)\s*$", line)
        if m and current_list:
            meta[current_list].append((m.group(1), m.group(2)))
    return meta, body


def main():
    pages = {}
    for path in sorted(WIKI.rglob("*.md")):
        slug = path.stem
        if slug in SKIP:
            continue
        if slug in pages:
            sys.exit(f"Duplicate slug '{slug}': {path} and {pages[slug]['path']}")
        meta, body = parse_frontmatter(path.read_text(encoding="utf-8"))
        pages[slug] = {"path": str(path.relative_to(ROOT)), "meta": meta, "body": body}

    nodes, edges, seen = [], [], set()
    for slug, p in pages.items():
        m = p["meta"]
        nodes.append({
            "id": slug,
            "title": m.get("title", slug),
            "type": m.get("type", "unknown"),
            "evidence_level": m.get("evidence_level"),
            "tags": m.get("tags", []),
            "cultures": m.get("cultures", []),
            "path": p["path"],
        })
        for rel, target in m.get("relations", []):
            edges.append({"source": slug, "target": target, "type": rel})
            seen.add((slug, target))
        for target in sorted(set(LINK_RE.findall(p["body"]))):
            if target != slug and (slug, target) not in seen:
                edges.append({"source": slug, "target": target, "type": "links_to"})
                seen.add((slug, target))

    known = set(pages)
    missing = sorted({e["target"] for e in edges} - known)
    for slug in missing:
        nodes.append({"id": slug, "title": slug, "type": "missing", "evidence_level": None,
                      "tags": [], "cultures": [], "path": None})

    inbound = {e["target"] for e in edges}
    orphans = sorted(s for s in known if s not in inbound and s != "overview")

    graph = {"nodes": nodes, "edges": edges,
             "lint": {"missing_targets": missing, "orphans_no_inbound": orphans}}
    OUT.mkdir(exist_ok=True)
    (OUT / "graph.json").write_text(json.dumps(graph, indent=2, ensure_ascii=False), encoding="utf-8")
    template = (OUT / "graph_template.html").read_text(encoding="utf-8")
    (OUT / "graph.html").write_text(template.replace("/*GRAPH_DATA*/null", json.dumps(graph, ensure_ascii=False)),
                                    encoding="utf-8")
    print(f"{len(nodes)} nodes, {len(edges)} edges; missing: {missing or 'none'}; orphans: {orphans or 'none'}")


if __name__ == "__main__":
    main()
