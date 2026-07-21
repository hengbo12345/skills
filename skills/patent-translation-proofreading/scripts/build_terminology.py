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
import argparse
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

MODULE_PATTERN_EN = r"([A-Za-z0-9\s\-]+ module)"
SUBMODULE_PATTERN_EN = r"([A-Za-z0-9\s\-]+ submodule)"
METHOD_PATTERN_EN = r"(?i)(step \d+)"
TECH_TERM_PATTERN_EN = r"\b[A-Za-z]{4,20}\b"


def load_paragraphs():
    with open(
        RAW_PATH,
        "r",
        encoding="utf-8"
    ) as f:
        return json.load(f)


def extract_modules(text, direction="zh2en"):
    if direction == "zh2en":
        mod_pat = MODULE_PATTERN
        submod_pat = SUBMODULE_PATTERN
    else:
        mod_pat = MODULE_PATTERN_EN
        submod_pat = SUBMODULE_PATTERN_EN
        
    modules = re.findall(
        mod_pat,
        text,
    )

    submodules = re.findall(
        submod_pat,
        text,
    )

    return modules + submodules


def extract_candidate_terms(paragraphs, direction="zh2en"):
    counter = Counter()
    pat = TECH_TERM_PATTERN if direction == "zh2en" else TECH_TERM_PATTERN_EN

    for p in paragraphs:
        text = p["text"]

        words = re.findall(
            pat,
            text,
        )

        for w in words:
            if direction == "zh2en" and len(w) >= 2:
                counter[w] += 1
            elif direction == "en2zh" and len(w) >= 4:
                counter[w.lower()] += 1

    return counter


def generate_module_translation(name, direction="zh2en"):
    if direction == "zh2en":
        if name.endswith("子模块"):
            core = name[:-3]
            return f"{core} submodule"
        if name.endswith("模块"):
            core = name[:-2]
            return f"{core} module"
        return name
    else:
        name_lower = name.lower()
        if name_lower.endswith(" submodule"):
            core = name[:-10]
            return f"{core}子模块"
        if name_lower.endswith(" module"):
            core = name[:-7]
            return f"{core}模块"
        return name


def build_terminology(paragraphs, direction="zh2en"):
    terminology = {}

    if direction == "zh2en":
        terminology.update(LEGAL_TERMS)
        terminology.update(VERB_TERMS)
    else:
        terminology.update({v: k for k, v in LEGAL_TERMS.items()})
        terminology.update({v: k for k, v in VERB_TERMS.items()})

    module_names = set()

    for p in paragraphs:
        text = p["text"]

        modules = extract_modules(text, direction)

        for m in modules:
            module_names.add(m)

    for m in sorted(module_names):
        terminology[m] = generate_module_translation(m, direction)

    candidates = extract_candidate_terms(
        paragraphs, direction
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
    parser = argparse.ArgumentParser(description="Build terminology.")
    parser.add_argument("--direction", choices=["zh2en", "en2zh"], default="zh2en", help="Translation direction")
    args = parser.parse_args()
    
    paragraphs = load_paragraphs()

    terminology = build_terminology(
        paragraphs, args.direction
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