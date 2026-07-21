#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""Search compact patent terminology, phrase-pattern, and context rules.

The helper intentionally returns small mapping records. It does not load or
print paragraph-level boilerplate memory by default.

Usage:
  python3 scripts/search_phrase_memory.py "除非另有定义" --limit 5
  python3 scripts/search_phrase_memory.py "第一 第二 相对重要性" --kind phrase --limit 3
"""

import argparse
import json
import re
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_DIR = SCRIPT_DIR.parent
MEMORY_DIR = SKILL_DIR / "references" / "phrase-memory"
SOURCES = {
    "term": MEMORY_DIR / "term-mappings.jsonl",
    "phrase": MEMORY_DIR / "phrase-patterns.jsonl",
    "context": MEMORY_DIR / "context-rules.jsonl",
}

CJK_RE = re.compile(r"[\u4e00-\u9fff]")
TOKEN_RE = re.compile(r"[A-Za-z0-9]+|[\u4e00-\u9fff]{1,}")


def load_jsonl(path):
    rows = []
    if not path.exists():
        return rows
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def normalize(text):
    return re.sub(r"\s+", " ", text).strip().lower()


def cjk_ngrams(text, n=2):
    chars = CJK_RE.findall(text)
    return {"".join(chars[i:i+n]) for i in range(max(0, len(chars)-n+1))}


def tokens(text):
    norm = normalize(text)
    toks = set(TOKEN_RE.findall(norm))
    toks |= cjk_ngrams(norm, 2)
    toks |= cjk_ngrams(norm, 3)
    return {t for t in toks if t}


def searchable_text(kind, row):
    if kind == "term":
        return " ".join(str(row.get(k, "")) for k in ("source", "target", "type", "context"))
    if kind == "phrase":
        return " ".join(str(row.get(k, "")) for k in ("source_pattern", "target_template", "slots", "context"))
    return " ".join(str(row.get(k, "")) for k in ("trigger", "rule"))


def score(query, candidate):
    qn = normalize(query)
    cn = normalize(candidate)
    if not qn or not cn:
        return 0.0
    if qn in cn:
        return 100.0 + min(len(qn), 120) / 120
    qt = tokens(qn)
    ct = tokens(cn)
    if not qt or not ct:
        return 0.0
    overlap = len(qt & ct)
    precision = overlap / max(len(qt), 1)
    coverage = overlap / max(min(len(qt), len(ct)), 1)
    return precision + 0.25 * coverage


def search(query, kinds, limit):
    results = []
    for kind in kinds:
        for row in load_jsonl(SOURCES[kind]):
            s = score(query, searchable_text(kind, row))
            if s > 0:
                results.append((s, kind, row))
    results.sort(key=lambda item: item[0], reverse=True)
    return results[:limit]


def emit(results, output):
    if output == "jsonl":
        for score_value, kind, row in results:
            print(json.dumps({"score": round(score_value, 3), "kind": kind, **row}, ensure_ascii=False, separators=(",", ":")))
        return
    for rank, (score_value, kind, row) in enumerate(results, 1):
        print(f"## {rank}. {kind} score={score_value:.3f} id={row.get('id')}")
        if kind == "term":
            print(f"source: {row.get('source')}")
            print(f"target: {row.get('target')}")
            print(f"type: {row.get('type')}")
            print(f"context: {row.get('context')}")
        elif kind == "phrase":
            print(f"source_pattern: {row.get('source_pattern')}")
            print(f"target_template: {row.get('target_template')}")
            if row.get("slots"):
                print(f"slots: {row.get('slots')}")
            print(f"context: {row.get('context')}")
        else:
            print(f"trigger: {row.get('trigger')}")
            print(f"rule: {row.get('rule')}")
        print()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("query", help="source phrase, target phrase, or terms to search")
    ap.add_argument("--kind", choices=["all", "term", "phrase", "context"], default="all")
    ap.add_argument("--limit", type=int, default=5)
    ap.add_argument("--output", choices=["markdown", "jsonl"], default="markdown")
    args = ap.parse_args()
    kinds = list(SOURCES) if args.kind == "all" else [args.kind]
    emit(search(args.query, kinds, args.limit), args.output)


if __name__ == "__main__":
    main()
