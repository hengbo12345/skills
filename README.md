# Patent Translation Proofreading

A deterministic **Chinese ↔ English patent translation and proofreading** skill for AI coding agents. Enforces legal accuracy, terminology consistency, structural fidelity, and DOCX format preservation throughout the full pipeline.

> [中文版说明 (Chinese Version)](README.zh-CN.md)

## Install

```bash
npx skills add hengbo12345/skills#patent-translation

or

npx skills add https://gitee.com/hengbo12345/sayHello.git#patent_translation_agent
```

Or with Bun:

```bash
bunx skills add hengbo12345/skills#patent-translation

or

bunx skills add https://gitee.com/hengbo12345/sayHello.git#patent_translation_agent
```

The installer detects your active agent (Claude Code, Codex, OpenCode) and places the skill in the correct location automatically.

## Supported Agents

| Agent | Install Target |
|:---|:---|
| Claude Code | `~/.claude/skills/patent-translation-proofreading/` |
| Codex | `~/.codex/skills/patent-translation-proofreading/` |
| OpenCode | workspace `.opencode/tools/` |

## Features

- **Full translation pipeline** — extract → terminology → batch → translate → validate → replace DOCX
- **Proofreading workflow** — structural alignment, sentence-by-sentence comparison, Markdown report generation
- **DOCX format preservation** — fonts, styles, tables, and layout survive the round-trip
- **Terminology management** — builds a locked term table before translation; enforces consistency throughout
- **Validation gate** — blocks DOCX replacement until 100% paragraph coverage and terminology checks pass
- **Phrase memory** — searchable boilerplate and preferred renderings for common patent phrases
- **Claim-aware** — distinguishes comprising / consisting of / consisting essentially of and preserves dependency structure

## Prerequisites

| Dependency | Purpose |
|:---|:---|
| Python 3 | Script execution |
| `python-docx` | DOCX extraction and replacement |
| `pandoc` | DOCX-to-text conversion for proofreading |
| Node.js + Bun | OpenCode tool integration (OpenCode users only) |

Install Python dependencies:

```bash
pip install python-docx
```

## Usage

### Translation

Trigger phrase (adapt to your language pair):

```
将专利申请文档 "docs/xxx.docx" 从中文翻译成英文，译文输出为 DOCX 文件保存在 docs 下，保留源格式。
```

The agent will execute the full pipeline:
1. Extract paragraphs from the DOCX
2. Verify semantic slice map against standard patent sections
3. Build a terminology table
4. Plan batches by section
5. Translate each batch
6. Validate coverage and consistency
7. Replace DOCX with translated content
8. Final audit

### Proofreading

```
"xxx-Translation.docx" 是翻译稿，"xxx.docx" 是原稿，请审查并校对，输出校对报告。
```

Or use the bundled script directly:

```bash
python3 <skill>/scripts/generate_proofread_report.py \
  original.docx translation.docx terminology.json report.md [--direction zh2en|en2zh]
```

### DOCX Helper

```bash
# Extract paragraphs (JSON array with index, text, section)
python3 <skill>/scripts/docx_helper.py extract input.docx

# Replace paragraphs (preserves fonts, styles, tables, layout)
python3 <skill>/scripts/docx_helper.py replace input.docx output.docx translations.json
```

`translations.json` format: `{"0": "paragraph 0 translation", "1": "paragraph 1 translation", ...}`

## Project Structure

```
skills/patent-translation-proofreading/
├── SKILL.md                    # Canonical skill definition and workflows
├── scripts/
│   ├── docx_helper.py          # DOCX extract/replace with format preservation
│   ├── generate_proofread_report.py  # Automated proofreading report generator
│   ├── build_terminology.py    # Terminology extraction helper
│   ├── search_phrase_memory.py # Phrase memory search
│   └── validate_translation.py # Translation validation checks
├── references/
│   ├── patent-translation-requirements.md  # Translation rules (Chinese)
│   ├── docx-helper-guide.en.md             # DOCX helper usage guide
│   ├── workflow.md                         # Workspace agent workflow
│   ├── rules/                              # Dynamic rule files loaded per stage
│   │   ├── terminology.md
│   │   ├── translation.md
│   │   ├── claims.md
│   │   ├── validation.md
│   │   └── proofreading.md
│   └── phrase-memory/                      # Searchable phrase/boilerplate library
└── opencode/
    └── tools/                              # OpenCode TypeScript tool definitions
```

## Runtime Files

When working in a patent workspace, the skill uses these files as working memory:

| File | Purpose |
|:---|:---|
| `runtime/terminology.json` | Locked term table for the current document |
| `runtime/translation_memory.json` | Validated translations for repeated sections |
| `runtime/batch_plan.md` | Batch plan based on semantic slice map |
| `runtime/translations.json` | Accumulated translations for DOCX replacement |

These files are workspace-local and gitignored.

## License

MIT
