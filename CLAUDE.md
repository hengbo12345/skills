# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a **patent document translation and proofreading workspace** (Chinese ↔ English), not a software project. The primary deliverables are translated `.docx` files and proofreading reports.

## Architecture

- **`AGENTS.md`** — Main workspace documentation: workflow, constraints, tool usage. Follow its mandatory workflow strictly.
- **`专利翻译要求.md`** — Translation rules and terminology conventions. **Highest priority** for all translation tasks.
- **`scripts/docx_helper.py`** — Python CLI for format-preserving DOCX extraction and replacement. Uses `python-docx`.
- **`.opencode/tools/`** — TypeScript-based OpenCode AI tools (`docx-extract.ts`, `docx-replace.ts`) for DOCX operations.
- **`docs/`** — Output directory for reports. Filename format: `YYYY-MM-DD-ID-TaskType.md`.
- **`promote.md`** — User prompt template. Ignore it.
- **`.sisyphus/`** — Task planning files. Ignore unless asked.

## DOCX Tool Usage

```bash
# Extract paragraphs (outputs JSON array with index and text)
python3 scripts/docx_helper.py extract <input.docx>

# Replace paragraphs with translations (preserves fonts, styles, tables, layout)
python3 scripts/docx_helper.py replace <input.docx> <output.docx> <translations.json>
```

The translations JSON file format: `{"0": "译文段落0", "1": "译文段落1", ...}` — keys are string indices from extract output.

## Core Translation Rules

- **Literal translation only** — 1:1 sentence mapping, preserve original order and structure
- **Terminology consistency** — same term = same translation throughout entire document; build a terminology table before translating
- **Claim transition phrases** are legally distinct: comprising (开放式) ≠ consisting of (封闭式) ≠ consisting essentially of (半封闭式)
- Numbers, ranges, units, reference numerals must match source exactly
- Negative limitations (excluding, without, free of) must never be dropped
- Chemical formulas, math expressions, gene sequences remain untranslated

## Dependencies

- **Python**: `python-docx` for DOCX manipulation
- **Node.js**: `@opencode-ai/plugin` for OpenCode tool integration
- **System**: `pandoc` at `/usr/bin/pandoc` for general document conversion
