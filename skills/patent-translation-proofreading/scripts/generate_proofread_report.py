#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
generate_proofread_report.py

General-purpose patent translation proofreading script.
Aligns source and target DOCX files dynamically by section.
Generates a markdown report outlining structural, legal, and terminological issues.

Usage:
    python3 generate_proofread_report.py <origin_docx> <trans_docx> <terminology_json> <output_report_md> [--direction zh2en|en2zh]
"""

import sys
import json
import argparse
import re
import datetime
from pathlib import Path

# Try importing docx_helper for paragraph extraction
try:
    from docx_helper import iter_paragraphs, get_paragraph_text, identify_section
    import docx
except ImportError:
    print("Error: Required modules not found. Ensure python-docx is installed and docx_helper.py is in the same directory or PYTHONPATH.")
    sys.exit(1)

def extract_paragraphs(docx_path):
    """Extract paragraphs and their semantic sections."""
    doc = docx.Document(docx_path)
    body = doc.element.body

    results = []
    current_section = "TITLE"
    
    for p_elem, idx in iter_paragraphs(body):
        text = get_paragraph_text(p_elem)
        
        # Check if p_elem is a direct child of body (not in a table)
        parent_tag = p_elem.getparent().tag
        is_top_level = parent_tag.endswith('body')
        
        current_section = identify_section(text, current_section, is_top_level)
            
        if text.strip():
            results.append({"index": idx, "text": text.strip(), "section": current_section})
            
    return results

def align_by_section(orig_paras, trans_paras):
    """
    Groups paragraphs by section and aligns them.
    Returns a list of tuples (orig_paragraph, trans_paragraph) and a list of structural issues.
    """
    structural_issues = []
    mapping = []
    
    orig_sections = {}
    for p in orig_paras:
        orig_sections.setdefault(p['section'], []).append(p)
        
    trans_sections = {}
    for p in trans_paras:
        trans_sections.setdefault(p['section'], []).append(p)
        
    # Check for missing or reordered sections
    orig_order = list(dict.fromkeys(p['section'] for p in orig_paras))
    trans_order = list(dict.fromkeys(p['section'] for p in trans_paras))
    
    if orig_order != trans_order:
        structural_issues.append({
            "loc": "Document Structure",
            "orig": f"Sections ordered as: {orig_order}",
            "trans": f"Sections ordered as: {trans_order}",
            "type": "Structural Fidelity - Reordering or Missing Sections",
            "desc": "Major structural mismatch: The translation changed the paragraph order or omitted sections. This violates the rule '禁止更改段落结构' (Prohibit changing paragraph structure).",
            "rec": "Restore the original paragraph order and ensure all sections are present."
        })
        
    # Align paragraphs within each section
    for section in orig_order:
        o_list = orig_sections.get(section, [])
        t_list = trans_sections.get(section, [])
        
        if not t_list:
            continue # Already caught by section mismatch above
            
        # Match up to the minimum length to avoid out-of-bounds
        min_len = min(len(o_list), len(t_list))
        for i in range(min_len):
            mapping.append((o_list[i], t_list[i]))
            
        if len(o_list) != len(t_list):
            structural_issues.append({
                "loc": f"Section: {section}",
                "orig": f"{len(o_list)} paragraphs",
                "trans": f"{len(t_list)} paragraphs",
                "type": "Structural Fidelity - Paragraph Count Mismatch",
                "desc": f"The number of non-empty paragraphs in section '{section}' does not match.",
                "rec": "Ensure no paragraphs were omitted or inappropriately split/merged."
            })
            
    return mapping, structural_issues

def is_reference_paragraph(orig_text, trans_text):
    """Heuristic to check if a paragraph is a bibliography reference (which shouldn't be translated)."""
    # If they are exactly identical and contain mostly English characters/numbers
    if orig_text == trans_text and not re.search(r'[\u4e00-\u9fff]', trans_text):
        return True
    # Look for common bibliography patterns: Name (Year) Title. Journal.
    if re.search(r'^[A-Z][a-z]+ [A-Z].*?\(\d{4}\)', orig_text):
        return True
    return False

def check_issues(mapping, terminology):
    issues = []
    for orig, trans in mapping:
        orig_text = orig['text']
        trans_text = trans['text']
        orig_idx = orig['index']
        
        # Skip bibliography references
        if is_reference_paragraph(orig_text, trans_text):
            continue
        
        # A. Legal & Scope Risks
        # Transition Phrases
        if 'comprising' in orig_text.lower():
            if '包括' not in trans_text and '包含' not in trans_text:
                issues.append({"loc": f"Paragraph Index {orig_idx}", "orig": orig_text, "trans": trans_text, "type": "Legal Risk - Transition Phrase", "desc": "Missing '包括' or '包含' for 'comprising'.", "rec": "Ensure 'comprising' is translated as '包括' or '包含'."})
        if 'consisting of' in orig_text.lower():
            if '由' not in trans_text or '组成' not in trans_text:
                issues.append({"loc": f"Paragraph Index {orig_idx}", "orig": orig_text, "trans": trans_text, "type": "Legal Risk - Transition Phrase", "desc": "Missing '由...组成' for 'consisting of'.", "rec": "Ensure 'consisting of' is translated as '由...组成'."})
                
        # Claim Dependencies (handling "根据前述权利要求" and "根据权利要求")
        if 'according to' in orig_text.lower() and 'claim' in orig_text.lower():
            if not re.search(r'根据.*权利要求', trans_text):
                issues.append({"loc": f"Paragraph Index {orig_idx}", "orig": orig_text, "trans": trans_text, "type": "Legal Risk - Claim Dependency", "desc": "Missing standard translation matching '根据.*权利要求' for 'according to claim X'.", "rec": "Correct the dependency reference."})
                
        # Negative Limitations
        for neg in ['excluding', 'without', 'free of']:
            if re.search(r'\b' + neg + r'\b', orig_text.lower()):
                if not any(n in trans_text for n in ['不', '无', '免', '除外', '排除', '没有']):
                    issues.append({"loc": f"Paragraph Index {orig_idx}", "orig": orig_text, "trans": trans_text, "type": "Legal Risk - Negative Limitation", "desc": f"Possible omission of negative limitation '{neg}'.", "rec": "Ensure the negative limitation is accurately translated."})

        # B. Consistency & Accuracy
        # Terminology
        for en, zh in terminology.items():
            if en.lower() == "comprising":
                zh_list = ["包括", "包含"]
            else:
                zh_list = [zh]
                
            if re.search(r'\b' + re.escape(en.lower()) + r'\b', orig_text.lower()):
                if not any(z in trans_text for z in zh_list):
                    issues.append({"loc": f"Paragraph Index {orig_idx}", "orig": orig_text, "trans": trans_text, "type": "Terminology Consistency", "desc": f"Term '{en}' must be translated as '{zh}'.", "rec": f"Replace current translation with '{zh}'."})
                    
        # Numbers & References (Using \d+ without \b to support Chinese characters acting as boundaries)
        orig_nums = set(re.findall(r'\d+(?:\.\d+)?', orig_text))
        trans_nums = set(re.findall(r'\d+(?:\.\d+)?', trans_text))
        missing_nums = orig_nums - trans_nums
        if missing_nums:
            issues.append({"loc": f"Paragraph Index {orig_idx}", "orig": orig_text, "trans": trans_text, "type": "Numbers & References", "desc": f"Missing numbers or references: {missing_nums}.", "rec": "Ensure all numbers and reference numerals match the source exactly."})

    return issues

def generate_report(report_path, orig_path, trans_path, terminology, structural_issues, content_issues):
    lines = []
    lines.append("# Proofreading Report")
    lines.append("\n## 1. Meta Information")
    lines.append(f"- Date: {datetime.date.today().isoformat()}")
    lines.append("- Task Type: Proofreading")
    lines.append(f"- Source File Path: {orig_path}")
    lines.append(f"- Target File Path: {trans_path}")
    
    lines.append("\n## 2. Terminology Analyzed")
    if terminology:
        lines.append("| English | Chinese |")
        lines.append("|---|---|")
        for en, zh in terminology.items():
            lines.append(f"| {en} | {zh} |")
    else:
        lines.append("No terminology provided.")
        
    lines.append("\n## 3. Issues Found & Suggestions")
    
    all_issues = structural_issues + content_issues
    for issue in all_issues:
        lines.append(f"\n### Location: {issue['loc']}")
        lines.append(f"**Issue Description**: {issue['type']} - {issue['desc']}")
        lines.append(f"**Source**: {issue['orig']}")
        lines.append(f"**Translated**: {issue['trans']}")
        lines.append(f"**Recommended Correction**: {issue['rec']}")
        
    lines.append("\n## 4. Summary")
    if structural_issues:
        lines.append("The translation has significant structural fidelity issues. Please resolve section reordering and paragraph count mismatches before finalizing.")
    elif content_issues:
        lines.append(f"The translation structure matches, but {len(content_issues)} legal or terminological issues were found. Please review the recommended corrections.")
    else:
        lines.append("The translation appears to be legally faithful, consistent, and structurally identical to the source.")
        
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write("\n".join(lines))

def main():
    parser = argparse.ArgumentParser(description="Generate proofread report.")
    parser.add_argument("origin_docx")
    parser.add_argument("trans_docx")
    parser.add_argument("terminology_json")
    parser.add_argument("output_report_md")
    parser.add_argument("--direction", choices=["zh2en", "en2zh"], default="zh2en", help="Translation direction (zh2en or en2zh)")
    args = parser.parse_args()
    
    orig_path = args.origin_docx
    trans_path = args.trans_docx
    term_path = args.terminology_json
    report_path = args.output_report_md
    direction = args.direction
    
    # Load terminology
    terminology = {}
    if Path(term_path).exists():
        with open(term_path, 'r', encoding='utf-8') as f:
            terminology = json.load(f)
            
    # Extract
    orig_paras = extract_paragraphs(orig_path)
    trans_paras = extract_paragraphs(trans_path)
    
    # Align
    mapping, structural_issues = align_by_section(orig_paras, trans_paras)
    
    # Check
    content_issues = check_issues(mapping, terminology, direction)
    
    # Report
    generate_report(report_path, orig_path, trans_path, terminology, structural_issues, content_issues)
    
    print(f"Proofreading complete. Report saved to {report_path}")
    print(f"Found {len(structural_issues)} structural issues and {len(content_issues)} content issues.")

if __name__ == '__main__':
    main()
