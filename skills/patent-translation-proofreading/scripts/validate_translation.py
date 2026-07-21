#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
validate_translation.py

Patent translation validation system.
Deterministic validation for:
- paragraph coverage
- terminology consistency
- legal transition phrases
- FIG references
- forbidden legal terms
- repeated section consistency
"""

import json
import re
import sys
import argparse
from pathlib import Path
from collections import defaultdict

ROOT = Path.cwd()

RAW_PATH = ROOT / "runtime" / "paragraphs_raw.json"
TRANS_PATH = ROOT / "runtime" / "translations.json"
TERM_PATH = ROOT / "runtime" / "terminology.json"
REPORT_PATH = ROOT / "docs" / "validation_report.md"

FAILURES = []

LEGAL_REQUIRED = [
    "characterized in that",
    "comprising",
    "according to claim",
]

FORBIDDEN_TERMS = [
    "consisting of",
    "composed of",
]

LEGAL_REQUIRED_ZH = [
    "其特征在于",
    "权利要求",
]

FORBIDDEN_TERMS_ZH = [
    "组成",
]

FIG_PATTERN = r"FIG\.\s*\d+"
FIG_PATTERN_ZH = r"图\s*\d+"


def load_json(path):
    if not path.exists():
        print(f"ERROR: Missing file: {path}")
        sys.exit(1)

    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def validate_coverage(raw, translations):
    non_empty = [
        p["index"]
        for p in raw
        if p["text"].strip()
    ]

    translated = [int(k) for k in translations.keys()]

    missing = sorted(set(non_empty) - set(translated))
    extra = sorted(set(translated) - set(non_empty))

    coverage = (
        len(translated) / len(non_empty) * 100
        if non_empty else 0
    )

    result = {
        "non_empty": len(non_empty),
        "translated": len(translated),
        "coverage": coverage,
        "missing": missing,
        "extra": extra,
    }

    if missing:
        FAILURES.append(
            f"Missing translations: {missing}"
        )

    if extra:
        FAILURES.append(
            f"Unexpected translated indices: {extra}"
        )

    return result


def validate_empty_paragraphs(raw, translations):
    empty_indices = {
        p["index"]
        for p in raw
        if not p["text"].strip()
    }

    bad = []

    for k, v in translations.items():
        idx = int(k)

        if idx in empty_indices:
            bad.append(idx)

        if not str(v).strip():
            bad.append(idx)

    if bad:
        FAILURES.append(
            f"Empty paragraph translation violations: {sorted(set(bad))}"
        )

    return bad


def validate_legal_terms(translations, direction="zh2en"):
    text = "\n".join(translations.values())

    results = {}
    
    req_terms = LEGAL_REQUIRED if direction == "zh2en" else LEGAL_REQUIRED_ZH
    for term in req_terms:
        count = text.lower().count(term.lower())

        results[term] = count

        if count == 0:
            FAILURES.append(
                f"Missing required legal phrase: {term}"
            )

    forbidden_found = []
    
    forb_terms = FORBIDDEN_TERMS if direction == "zh2en" else FORBIDDEN_TERMS_ZH
    for term in forb_terms:
        if term.lower() in text.lower():
            forbidden_found.append(term)

    if forbidden_found:
        FAILURES.append(
            f"Forbidden legal phrases found: {forbidden_found}"
        )

    return results, forbidden_found


def validate_fig_references(translations, direction="zh2en"):
    text = "\n".join(translations.values())

    pat = FIG_PATTERN if direction == "zh2en" else FIG_PATTERN_ZH
    figs = re.findall(pat, text)

    unique_figs = sorted(set(figs))

    return {
        "count": len(figs),
        "unique": unique_figs,
    }


def validate_terminology_consistency(
    translations,
    terminology,
    direction="zh2en",
):
    issues = []

    all_text = "\n".join(
        translations.values()
    ).lower()

    for term1, term2 in terminology.items():
        if direction == "zh2en":
            zh, en = term1, term2
        else:
            en, zh = term1, term2
            
        target_term_lower = en.lower() if direction == "zh2en" else zh.lower()

        count = all_text.count(target_term_lower)

        if count == 0:
            issues.append(
                f"Term not found: {zh} <-> {en}"
            )

    if issues:
        FAILURES.extend(issues)

    return issues


def normalize_text(text):
    text = text.lower()
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def validate_repeated_sections(raw, translations):
    """
    Detect repeated Chinese paragraphs and ensure
    translations are identical.
    """

    source_map = defaultdict(list)

    for p in raw:
        src = normalize_text(p["text"])

        if src:
            source_map[src].append(p["index"])

    repeated_groups = [
        v for v in source_map.values()
        if len(v) > 1
    ]

    inconsistencies = []

    for group in repeated_groups:
        translated_versions = set()

        for idx in group:
            k = str(idx)

            if k in translations:
                translated_versions.add(
                    normalize_text(translations[k])
                )

        if len(translated_versions) > 1:
            inconsistencies.append({
                "indices": group,
                "translations": list(translated_versions),
            })

    if inconsistencies:
        FAILURES.append(
            f"Repeated section inconsistencies: {len(inconsistencies)}"
        )

    return inconsistencies


def generate_report(results):
    lines = []

    lines.append("# Validation Report\n")

    coverage = results["coverage"]

    lines.append("## Coverage\n")
    lines.append(
        f"- non-empty paragraphs: {coverage['non_empty']}"
    )
    lines.append(
        f"- translated paragraphs: {coverage['translated']}"
    )
    lines.append(
        f"- coverage: {coverage['coverage']:.1f}%"
    )

    if coverage["missing"]:
        lines.append(
            f"- missing: {coverage['missing']}"
        )

    if coverage["extra"]:
        lines.append(
            f"- extra: {coverage['extra']}"
        )

    lines.append("\n## Legal Terms\n")

    for k, v in results["legal_terms"].items():
        lines.append(f"- {k}: {v}")

    lines.append("\n## FIG References\n")
    lines.append(
        f"- total FIG refs: {results['figs']['count']}"
    )
    lines.append(
        f"- unique FIG refs: {results['figs']['unique']}"
    )

    lines.append("\n## Terminology\n")
    lines.append(
        f"- terminology issues: {len(results['term_issues'])}"
    )

    lines.append("\n## Repeated Sections\n")
    lines.append(
        f"- repeated inconsistencies: {len(results['repeat_issues'])}"
    )

    lines.append("\n## Final Status\n")

    if FAILURES:
        lines.append("FAIL\n")

        lines.append("### Failures\n")

        for f in FAILURES:
            lines.append(f"- {f}")

    else:
        lines.append("PASS")

    REPORT_PATH.write_text(
        "\n".join(lines),
        encoding="utf-8"
    )


def main():
    parser = argparse.ArgumentParser(description="Validate translation.")
    parser.add_argument("--direction", choices=["zh2en", "en2zh"], default="zh2en", help="Translation direction")
    args = parser.parse_args()
    
    raw = load_json(RAW_PATH)
    translations = load_json(TRANS_PATH)
    terminology = load_json(TERM_PATH)

    coverage = validate_coverage(
        raw,
        translations,
    )

    validate_empty_paragraphs(
        raw,
        translations,
    )

    legal_terms, forbidden = validate_legal_terms(
        translations, args.direction
    )

    figs = validate_fig_references(
        translations, args.direction
    )

    term_issues = validate_terminology_consistency(
        translations,
        terminology,
        args.direction
    )

    repeat_issues = validate_repeated_sections(
        raw,
        translations,
    )

    results = {
        "coverage": coverage,
        "legal_terms": legal_terms,
        "figs": figs,
        "term_issues": term_issues,
        "repeat_issues": repeat_issues,
    }

    generate_report(results)

    print(
        f"Validation report written to: {REPORT_PATH}"
    )

    if FAILURES:
        print("\nVALIDATION FAILED\n")

        for f in FAILURES:
            print(f"- {f}")

        sys.exit(1)

    print("\nVALIDATION PASSED")


if __name__ == "__main__":
    main()