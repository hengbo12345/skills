# Patent Translation Design: SP25722155WO

**Date**: 2026-05-21
**Source**: `docs/yzh-test/SP25722155WO 申请文件.docx`
**Output**: `docs/yzh-test/SP25722155WO 申请文件_EN.docx`
**Workflow Doc**: `docs/patent-translation-workflow.md`

## Task

Translate a Chinese patent application document (SP25722155WO) into English, preserving DOCX formatting, and produce a reusable workflow document for future patent translation tasks.

## Source Document Analysis

- 202 total paragraphs, 187 non-empty
- Structure: Claims (1-8) → Title → Technical Field → Background → Summary → Drawing Description → Detailed Description → Device Embodiments → Computer Device/Storage Medium/Program Product → Abstract → Drawing Labels
- Domain: Geological hazard assessment (rainfall-induced landslide susceptibility) using GIS and automated machine learning
- Approx 20,000+ Chinese characters

## Approach: Two-Phase Translation with Terminology Table

### Phase 1: Terminology Extraction

1. Extract all paragraphs using `docx_helper.py extract`
2. Scan full text, extract core terms by domain:
   - Geology/hazard: 滑坡, 降雨, 危险性评估, 孕灾环境, etc.
   - GIS/remote sensing: 卫星影像, 空间分析, 地理信息系统, etc.
   - Machine learning: 集成学习, 随机森林, 交叉验证, etc.
   - Patent/legal: 所述, 其特征在于, 包括, etc.
3. Build Chinese-English terminology table → `docs/yzh-test/terminology.json`
4. Apply fixed translations from `专利翻译要求.md` (wherein, comprising, said, etc.)

### Phase 2: Batch Translation

Split 187 non-empty paragraphs into 4-5 batches by document structure:

| Batch | Section | Paragraph Indices |
|-------|---------|-------------------|
| 1 | Claims 1-8 | 0-27 |
| 2 | Title + Tech Field + Background + Summary | 28-83 |
| 3 | Drawing Description + Detailed Description (first half) | 84-130 |
| 4 | Detailed Description (second half) + Device + Computer | 131-182 |
| 5 | Abstract + Drawing labels | 183-201 |

Per-batch process:
- Load terminology table as constraint
- Translate each paragraph, maintaining sentence order and structure
- Accumulate into `translations.json` (format: `{"0": "...", "1": "...", ...}`)

### Phase 3: Write-back and Verification

1. Run `docx_helper.py replace` to write translations into new DOCX
2. Verify:
   - Paragraph count: 187 non-empty source → 187 translations
   - Claim numbering continuity (claims 1-8)
   - Drawing references (图1-图5 → Fig. 1-5) preserved
   - Terminology consistency against table
3. Output verification report to `docs/`

### Phase 4: Workflow Documentation

Abstract the process into `docs/patent-translation-workflow.md`:
- Standard step-by-step flow
- Commands and notes per step
- Pitfalls and workarounds discovered during execution
- Terminology table template

## Output Files

| File | Purpose |
|------|---------|
| `docs/yzh-test/SP25722155WO 申请文件_EN.docx` | Translated DOCX |
| `docs/yzh-test/terminology.json` | Terminology table |
| `docs/yzh-test/translations.json` | Full translation mapping |
| `docs/2026-05-21-02-专利翻译报告.md` | Translation and verification report |
| `docs/patent-translation-workflow.md` | Reusable workflow document |

## Success Criteria

- All 187 non-empty paragraphs translated
- Terminology consistent across claims, description, and abstract
- Claim transition phrases (including/包括) correctly distinguished
- Drawing references (图1-5) preserved as Fig. 1-5
- DOCX formatting (fonts, styles, tables, layout) preserved
- Workflow document captures actionable steps and pitfalls
