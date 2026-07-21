#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
build_terminology.py

Build terminology.json from patent paragraphs.

Extract:
- legal phrases
- module names
- repeated technical terms
- method phrases
"""

import json
import re
from pathlib import Path
from collections import Counter

ROOT = Path.cwd()

RAW_PATH = ROOT / "runtime" / "paragraphs_raw.json"
OUTPUT_PATH = ROOT / "runtime" / "terminology.json"

LEGAL_TERMS = {
    "所述": "the said",
    "其特征在于": "characterized in that",
    "包括": "comprising",
    "包含": "comprising",
    "其中": "wherein",
    "由此": "whereby",
    "多个": "a plurality of",
    "被配置为": "configured to",
    "根据权利要求": "according to claim",
    "权利要求": "claim",
    "说明书": "description",
    "摘要": "abstract",
    "技术领域": "technical field",
    "背景技术": "background art",
    "发明内容": "summary of the invention",
    "附图说明": "brief description of drawings",
    "具体实施方式": "detailed description of embodiments",
}

VERB_TERMS = {
    "获取": "obtain",
    "确定": "determine",
    "构建": "construct",
    "建立": "establish",
    "分析": "analyze",
    "检测": "detect",
    "执行": "execute",
    "实现": "implement",
}

MODULE_PATTERN = r"([\u4e00-\u9fa5A-Za-z0-9]+模块)"
SUBMODULE_PATTERN = r"([\u4e00-\u9fa5A-Za-z0-9]+子模块)"

METHOD_PATTERN = r"(步骤[0-9]+)"

TECH_TERM_PATTERN = r"[\u4e00-\u9fa5]{2,20}"


def load_paragraphs():
    with open(
        RAW_PATH,
        "r",
        encoding="utf-8"
    ) as f:
        return json.load(f)


def extract_modules(text):
    modules = re.findall(
        MODULE_PATTERN,
        text,
    )

    submodules = re.findall(
        SUBMODULE_PATTERN,
        text,
    )

    return modules + submodules


def extract_candidate_terms(paragraphs):
    counter = Counter()

    for p in paragraphs:
        text = p["text"]

        words = re.findall(
            TECH_TERM_PATTERN,
            text,
        )

        for w in words:
            if len(w) >= 2:
                counter[w] += 1

    return counter


def generate_module_translation(name):
    if name.endswith("子模块"):
        core = name[:-3]
        return (
            f"{core} submodule"
        )

    if name.endswith("模块"):
        core = name[:-2]
        return (
            f"{core} module"
        )

    return name


def build_terminology(paragraphs):
    terminology = {}

    terminology.update(LEGAL_TERMS)
    terminology.update(VERB_TERMS)

    module_names = set()

    for p in paragraphs:
        text = p["text"]

        modules = extract_modules(text)

        for m in modules:
            module_names.add(m)

    for m in sorted(module_names):
        terminology[m] = generate_module_translation(m)

    candidates = extract_candidate_terms(
        paragraphs
    )

    high_freq = {
        k: v
        for k, v in candidates.items()
        if v >= 5
    }

    for term in sorted(high_freq):
        if term not in terminology:
            terminology[term] = ""

    return terminology


def save_terminology(data):
    with open(
        OUTPUT_PATH,
        "w",
        encoding="utf-8"
    ) as f:
        json.dump(
            data,
            f,
            ensure_ascii=False,
            indent=2,
        )


def main():
    paragraphs = load_paragraphs()

    terminology = build_terminology(
        paragraphs
    )

    save_terminology(terminology)

    print(
        f"Generated terminology: {OUTPUT_PATH}"
    )

    print(
        f"Total terminology entries: {len(terminology)}"
    )


if __name__ == "__main__":
    main()