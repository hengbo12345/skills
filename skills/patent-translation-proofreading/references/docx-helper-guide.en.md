# docx_helper.py — Tool Reference

## Overview

`docx_helper.py` is a `python-docx`-based helper tool for translating DOCX files. It operates in two phases (extract / replace), enabling document translation while **fully preserving the source file's formatting** (fonts, sizes, bold, italic, colors, paragraph styles, table layouts, etc.).

**Design goal**: Decouple "format parsing" from "text translation" — this tool handles only plain-text extraction and translation writeback. The translation logic itself is left to the caller (e.g. a translation Agent).

## Prerequisites

```
pip install python-docx
```

- Python 3.6+
- `python-docx` library

## Command Reference

### 1. extract — Extract Paragraph Texts

```bash
python3 docx_helper.py extract <input.docx>
```

**What it does**: Reads a DOCX file and extracts the plain text of every paragraph in XML document order, outputting a JSON array to **stdout**.

**Output format**:

```json
[
  {"index": 0, "text": "Chapter 1 Overview"},
  {"index": 1, "text": "This document describes..."},
  {"index": 2, "text": ""},
  {"index": 3, "text": "1.1 Background"}
]
```

**Field reference**:

| Field | Type | Description |
|-------|------|-------------|
| `index` | int | Sequential paragraph number, starting at 0. Ordered by XML document position (includes paragraphs inside tables). |
| `text` | string | Full plain text of the paragraph. Text from multiple runs is concatenated. Empty paragraphs yield an empty string. |

**Traversal rules**:
- Body paragraphs (`w:p`) are numbered in the order they appear.
- Paragraphs inside tables (`w:tbl`) are numbered in row → cell → paragraph order, interleaved into the same sequence.
- Body paragraphs and table paragraphs share a single incrementing index, ensuring `extract` and `replace` use identical numbering.

### 2. replace — Write Translated Texts Back

```bash
python3 docx_helper.py replace <input.docx> <output.docx> <translations.json>
```

**What it does**: Reads the source DOCX and a translations JSON file, writes the translated text into the corresponding paragraphs, and saves the result as a new file. Paragraphs not present in the JSON are left unchanged.

**translations.json format**:

```json
{
  "0": "第一章 概述",
  "1": "本文档介绍了...",
  "3": "1.1 背景说明"
}
```

- **Key**: The paragraph `index` as a **string** (e.g. `"0"`, `"1"`, `"42"`).
- **Value**: The translated text.
- Empty paragraphs (where `text` is an empty string or whitespace only) do not need to appear in the JSON — they are preserved as-is.

## Format Preservation

The `replace` operation **never modifies paragraph styles or run formatting** — it only replaces the text content:

| Scenario | Behavior |
|----------|----------|
| Single-run paragraph | Replaces the `w:t` element text directly, keeping all run formatting attributes (font, size, bold, etc.). |
| Multi-run paragraph | Writes the translated text into the first run (preserving its formatting) and clears the text of all subsequent runs. |
| No-run paragraph | Creates a new run and writes the translated text into it. |
| Paragraph not in JSON | Left completely unchanged. |
| Empty paragraph | Left unchanged. |

**Note**: For multi-run paragraphs (where different parts of the same paragraph have different formatting), the inter-run formatting differences are lost after translation — only the first run's formatting is preserved. This is acceptable for most translation use cases.

## Translation Agent Integration Workflow

A translation Agent can use this tool to translate a DOCX file in three phases:

```
┌─────────────────────────────────────────────────┐
│  Phase 1: Extract                               │
│  $ python3 docx_helper.py extract input.docx    │
│  → Get paragraph list as JSON                    │
├─────────────────────────────────────────────────┤
│  Phase 2: Translate (implemented by Agent)       │
│  - Filter out empty paragraphs (empty/whitespace)│
│  - Call translation API in batches               │
│  - Build translations.json: {"index": "..."}     │
├─────────────────────────────────────────────────┤
│  Phase 3: Replace                               │
│  $ python3 docx_helper.py replace \             │
│      input.docx output.docx translations.json   │
│  → Output translated DOCX with original format   │
└─────────────────────────────────────────────────┘
```

### Complete Example

**Step 1 — Extract**

```bash
python3 docx_helper.py extract report.docx > paragraphs.json
```

`paragraphs.json`:

```json
[
  {"index": 0, "text": "Quarterly Report"},
  {"index": 1, "text": "Q1 2024"},
  {"index": 2, "text": ""},
  {"index": 3, "text": "Performance this quarter was strong."}
]
```

**Step 2 — Translate (pseudocode)**

```python
import json

with open("paragraphs.json") as f:
    paragraphs = json.load(f)

translations = {}
for p in paragraphs:
    text = p["text"].strip()
    if not text:
        continue  # skip empty paragraphs
    # call translation API
    translated = your_translate_api(text, source_lang="en", target_lang="zh")
    translations[str(p["index"])] = translated

with open("translations.json", "w", encoding="utf-8") as f:
    json.dump(translations, f, ensure_ascii=False)
```

**Step 3 — Replace**

```bash
python3 docx_helper.py replace report.docx report_zh.docx translations.json
```

The resulting `report_zh.docx` retains the original formatting with text replaced by the Chinese translation.

### Batch Translation Recommendations

For documents with many paragraphs, batch translation is recommended to control individual request size:

- **Recommended batch size**: No more than 2,000 characters per batch (cumulative).
- **Inter-batch delay**: At least 2 seconds to avoid triggering API rate limits.
- **In-batch marker scheme** (optional): Concatenate paragraphs in a batch with numbered markers and translate in one call:

```
⟨⟨001⟩⟩ Quarterly Report
⟨⟨002⟩⟩ Q1 2024
⟨⟨003⟩⟩ Performance this quarter was strong.
```

Parse the markers in the translation result to restore the index-to-translation mapping. The `⟨⟨⟩⟩` markers use mathematical angle brackets, which are unlikely to collide with normal text.

- **Fallback strategy**: If batch translation fails, fall back to translating each paragraph individually.

## Error Handling

- All error messages are written to **stderr** with a non-zero exit code.
- Normal output goes to **stdout** only — safe to redirect.
- Subprocess timeout: the caller should set a reasonable timeout (recommended: 5 minutes).

```bash
# Check for success
if ! python3 docx_helper.py extract input.docx > paragraphs.json 2>error.log; then
    echo "Extract failed: $(cat error.log)"
    exit 1
fi
```

## Limitations

| Limitation | Details |
|------------|---------|
| Multi-run formatting loss | When a paragraph contains mixed formatting (e.g. partial bold), only the first run's formatting is preserved after translation. |
| No image/chart handling | Only text paragraphs are extracted and replaced. Images, charts, SmartArt, etc. are unaffected and cannot be translated. |
| No header/footer processing | Only the document body (`w:body`) is processed — headers, footers, and comments are not included. |
| No embedded objects | Embedded OLE objects, VBA macros, etc. are not affected. |
| Plain-text granularity | Extraction operates at the paragraph level — intra-paragraph formatting boundaries are not preserved in the extracted text. |

## File Location

```
scripts/docx_helper.py
```

The Go backend locates this file via `pythonHelperPath()` — first checking relative to the running binary, then falling back to `./scripts/docx_helper.py`.
