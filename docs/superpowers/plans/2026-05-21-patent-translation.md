# Patent Translation (SP25722155WO) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Translate Chinese patent application SP25722155WO to English, output formatted DOCX, and produce a reusable workflow document.

**Architecture:** Two-phase approach — first extract and build a terminology table from the full text, then batch-translate all 187 non-empty paragraphs using the terminology table as a constraint. Write translations back into the DOCX preserving formatting. Finally, abstract the process into a reusable workflow document.

**Tech Stack:** Python 3 + `python-docx` (via `scripts/docx_helper.py`), JSON intermediate files, Markdown reports.

**Spec:** `docs/superpowers/specs/2026-05-21-patent-translation-design.md`

---

## File Structure

| File | Action | Purpose |
|------|--------|---------|
| `docs/yzh-test/terminology.json` | Create | Chinese-English terminology table |
| `docs/yzh-test/translations.json` | Create | Full paragraph-index → English translation mapping |
| `docs/yzh-test/SP25722155WO 申请文件_EN.docx` | Create | Output translated DOCX |
| `docs/2026-05-21-02-专利翻译报告.md` | Create | Verification report |
| `docs/patent-translation-workflow.md` | Create | Reusable workflow document |

---

### Task 1: Extract Full Text and Save Raw JSON

**Files:**
- Create: `docs/yzh-test/paragraphs_raw.json`

- [ ] **Step 1: Extract all paragraphs to JSON file**

```bash
python3 scripts/docx_helper.py extract "docs/yzh-test/SP25722155WO 申请文件.docx" > docs/yzh-test/paragraphs_raw.json
```

Expected: File contains JSON array with 202 entries, each having `index` and `text` fields.

- [ ] **Step 2: Verify extraction**

```bash
python3 -c "
import json
with open('docs/yzh-test/paragraphs_raw.json') as f:
    data = json.load(f)
print(f'Total: {len(data)}')
print(f'Non-empty: {sum(1 for p in data if p[\"text\"].strip())}')
print(f'First: [{data[0][\"index\"]}] {data[0][\"text\"][:80]}')
print(f'Last:  [{data[-1][\"index\"]}] {data[-1][\"text\"][:80]}')
"
```

Expected: Total: 202, Non-empty: 187.

- [ ] **Step 3: Commit**

```bash
git add docs/yzh-test/paragraphs_raw.json
git commit -m "chore: extract raw paragraphs for SP25722155WO"
```

---

### Task 2: Build Terminology Table

**Files:**
- Create: `docs/yzh-test/terminology.json`

- [ ] **Step 1: Create terminology table**

Read `paragraphs_raw.json` and `专利翻译要求.md`, then create `terminology.json`. The table must include:

**Patent/legal fixed translations** (from `专利翻译要求.md` §常用结构固定译法):
```json
{
  "所述": "the said",
  "其特征在于": "characterized in that",
  "包括": "comprising",
  "包含": "comprising",
  "其中": "wherein",
  "由此": "whereby",
  "多个": "a plurality of",
  "被配置为": "configured to",
  "用于……的装置": "means for",
  "适于": "adapted to",
  "根据权利要求": "according to claim"
}
```

**Domain-specific terminology** (extracted from full text scan):
```json
{
  "降雨群发滑坡": "rainfall-induced co-seismic landslide",
  "滑坡": "landslide",
  "危险性评估": "susceptibility assessment",
  "滑坡样本数据": "landslide sample data",
  "滑坡密度参数": "landslide density parameter",
  "滑坡几何参数": "landslide geometric parameter",
  "滑坡属性参数": "landslide attribute parameter",
  "等效摩擦系数": "equivalent friction coefficient",
  "滑坡流动性": "landslide mobility",
  "滑坡地理特征": "landslide geographic characteristic",
  "滑坡几何特征": "landslide geometric characteristic",
  "滑坡发育特征": "landslide development characteristic",
  "候选滑坡影响指标": "candidate landslide influence indicator",
  "目标滑坡影响指标": "target landslide influence indicator",
  "滑坡空间分布规律": "landslide spatial distribution pattern",
  "滑坡孕灾环境": "landslide disaster-pregnancy environment",
  "滑坡危险性评价指标体系": "landslide susceptibility evaluation indicator system",
  "滑坡危险性评估模型": "landslide susceptibility assessment model",
  "自动机器学习框架": "automated machine learning framework",
  "强降雨事件": "heavy rainfall event",
  "卫星影像": "satellite imagery",
  "数据核查处理": "data verification processing",
  "数据补充处理": "data supplementation processing",
  "人机交互的目视解译": "human-computer interactive visual interpretation",
  "地理信息系统": "Geographic Information System",
  "空间分析": "spatial analysis",
  "皮尔逊相关系数": "Pearson correlation coefficient",
  "集成学习": "ensemble learning",
  "随机森林": "random forest",
  "梯度提升树": "gradient boosting tree",
  "交叉验证": "cross-validation",
  "曲线下面积指标": "area under the curve indicator",
  "准确率指标": "accuracy indicator",
  "精确率指标": "precision indicator",
  "召回率指标": "recall indicator",
  "归一化植被指数": "Normalized Difference Vegetation Index",
  "地形湿度指数": "Topographic Wetness Index",
  "自然间断点法": "Natural Breaks method",
  "降雨群发滑坡危险性提示图像": "rainfall-induced co-seismic landslide susceptibility prompt image",
  "滑坡危险性等级图": "landslide susceptibility grade map",
  "滑坡样本数据构建模块": "landslide sample data construction module",
  "滑坡发育特征获得模块": "landslide development characteristic acquisition module",
  "滑坡评价体系建立模块": "landslide evaluation system establishment module",
  "滑坡危险性评估模型得到模块": "landslide susceptibility assessment model acquisition module",
  "计算机设备": "computer device",
  "计算机可读存储介质": "computer-readable storage medium",
  "计算机程序产品": "computer program product",
  "降雨量": "rainfall",
  "降雨强度": "rainfall intensity",
  "降雨时长": "rainfall duration",
  "坡度": "slope",
  "坡向": "aspect",
  "海拔高度": "elevation",
  "地层岩性": "stratigraphic lithology",
  "距水系距离": "distance to water system",
  "距道路距离": "distance to road",
  "地表覆盖": "land cover",
  "附图标记": "drawing reference numeral",
  "权利要求": "claim",
  "说明书": "description",
  "摘要": "abstract",
  "技术领域": "technical field",
  "背景技术": "background art",
  "发明内容": "summary of the invention",
  "附图说明": "brief description of drawings",
  "具体实施方式": "detailed description of embodiments"
}
```

Write the complete merged JSON to `docs/yzh-test/terminology.json`.

- [ ] **Step 2: Verify terminology table**

```bash
python3 -c "
import json
with open('docs/yzh-test/terminology.json') as f:
    t = json.load(f)
print(f'Terms: {len(t)}')
# Check critical terms exist
for k in ['滑坡', '所述', '包括', '危险性评估', '自动机器学习框架']:
    assert k in t, f'Missing: {k}'
    print(f'  {k} → {t[k]}')
print('All critical terms present.')
"
```

- [ ] **Step 3: Commit**

```bash
git add docs/yzh-test/terminology.json
git commit -m "chore: add terminology table for SP25722155WO translation"
```

---

### Task 3: Translate Batch 1 — Claims 1-8

**Files:**
- Modify: `docs/yzh-test/translations.json` (create if not exists)

**Scope:** Paragraphs 0-26 (27 non-empty). Paragraph 27 is empty — skip.

**Translation rules** (from `专利翻译要求.md`):
- Maintain exact sentence order and numbering
- "包括" → "comprising" (open-ended), NOT "consisting of"
- "根据权利要求X所述的" → "according to claim X, the..."
- "所述" → "the said"
- All reference numerals preserved exactly
- Negative limitations (excluding, without) must never be dropped

- [ ] **Step 1: Translate claims paragraphs 0-26**

Load `terminology.json` and `paragraphs_raw.json`. Translate each non-empty paragraph in indices 0-26. Write translations to `translations.json` with format `{"0": "English text", "1": "...", ...}`.

Key translation notes for claims:
- Claim 1 (index 0): "一种降雨群发滑坡危险性评估方法" → "A rainfall-induced co-seismic landslide susceptibility assessment method"
- Claims 2-4 (indices 5, 8, 13): "根据权利要求X所述的方法" → "The method according to claim X"
- Claim 5 (index 19): Device claim — "一种降雨群发滑坡危险性评估装置" → "A rainfall-induced co-seismic landslide susceptibility assessment apparatus"
- Claims 6-8 (indices 24-26): Standard computer device/storage medium/program product boilerplate

- [ ] **Step 2: Verify batch 1**

```bash
python3 -c "
import json
with open('docs/yzh-test/translations.json') as f:
    t = json.load(f)
raw = json.load(open('docs/yzh-test/paragraphs_raw.json'))
for p in raw:
    if p['index'] <= 26 and p['text'].strip():
        assert str(p['index']) in t, f'Missing translation for paragraph {p[\"index\"]}'
        print(f'[{p[\"index\"]}] {t[str(p[\"index\"])][:100]}')
print(f'Batch 1 complete: {sum(1 for k in t if int(k) <= 26)} paragraphs translated.')
"
```

Expected: 27 paragraphs translated (indices 0-26).

- [ ] **Step 3: Commit**

```bash
git add docs/yzh-test/translations.json
git commit -m "feat: translate claims (batch 1/5) for SP25722155WO"
```

---

### Task 4: Translate Batch 2 — Title + Tech Field + Background + Summary

**Files:**
- Modify: `docs/yzh-test/translations.json`

**Scope:** Paragraphs 28-83 (55 non-empty). Paragraph 29 is empty — skip.

- [ ] **Step 1: Translate paragraphs 28-83**

Key translation notes:
- Index 28: Title — "降雨群发滑坡危险性评估方法、装置、计算机设备" → "Rainfall-Induced Co-Seismic Landslide Susceptibility Assessment Method, Apparatus, and Computer Device"
- Index 30: Section header "技术领域" → "Technical Field"
- Index 32: Section header "背景技术" → "Background Art"
- Index 35: Section header "发明内容" → "Summary of the Invention"
- Index 36: "第一方面，本申请提供了一种..." → "In a first aspect, the present application provides a..."
- Index 42-62: "在其中一个实施例中" → "In one embodiment"
- Index 63: "第二方面" → "In a second aspect"
- Index 68: "第三方面" → "In a third aspect"
- Index 73: "第四方面" → "In a fourth aspect"
- Index 78: "第五方面" → "In a fifth aspect"

Append new translations to existing `translations.json`.

- [ ] **Step 2: Verify batch 2**

```bash
python3 -c "
import json
with open('docs/yzh-test/translations.json') as f:
    t = json.load(f)
raw = json.load(open('docs/yzh-test/paragraphs_raw.json'))
for p in raw:
    if 28 <= p['index'] <= 83 and p['text'].strip():
        assert str(p['index']) in t, f'Missing translation for paragraph {p[\"index\"]}'
count = sum(1 for k in t if 28 <= int(k) <= 83)
print(f'Batch 2 complete: {count} paragraphs translated.')
"
```

Expected: 55 paragraphs (indices 28-83 non-empty).

- [ ] **Step 3: Commit**

```bash
git add docs/yzh-test/translations.json
git commit -m "feat: translate title, tech field, background, summary (batch 2/5)"
```

---

### Task 5: Translate Batch 3 — Drawing Description + Detailed Description (First Half)

**Files:**
- Modify: `docs/yzh-test/translations.json`

**Scope:** Paragraphs 84-130 (47 non-empty).

- [ ] **Step 1: Translate paragraphs 84-130**

Key translation notes:
- Index 84: Section header "附图说明" → "Brief Description of Drawings"
- Index 86-88: "图1为...示意图" → "FIG. 1 is a schematic diagram of..."
- Index 89-97: "图4为...框图" → "FIG. 4 is a block diagram of..."
- Index 98+: "具体实施方式" section begins
- Index 99-100: "步骤101/102" → "step 101/102"
- Preserve all figure references: 图1→FIG. 1, 图2→FIG. 2, 图3→FIG. 3

- [ ] **Step 2: Verify batch 3**

```bash
python3 -c "
import json
with open('docs/yzh-test/translations.json') as f:
    t = json.load(f)
count = sum(1 for k in t if 84 <= int(k) <= 130)
print(f'Batch 3 complete: {count} paragraphs translated.')
"
```

Expected: 47 paragraphs.

- [ ] **Step 3: Commit**

```bash
git add docs/yzh-test/translations.json
git commit -m "feat: translate drawing description and detailed description first half (batch 3/5)"
```

---

### Task 6: Translate Batch 4 — Detailed Description (Second Half) + Device + Computer

**Files:**
- Modify: `docs/yzh-test/translations.json`

**Scope:** Paragraphs 131-182 (52 non-empty).

- [ ] **Step 1: Translate paragraphs 131-182**

Key translation notes:
- Index 131-158: Device embodiment — module names must match terminology table
- Index 132: "如图4所示" → "as shown in FIG. 4"
- Index 133-136: Module names must exactly match terms in terminology table (e.g., 滑坡样本数据构建模块 → landslide sample data construction module)
- Index 159-160: Computer device description — "如图5所示" → "as shown in FIG. 5"
- Index 161-178: Method steps repeated for computer device/storage medium/program product — translate identically to corresponding claims/description paragraphs to maintain consistency

- [ ] **Step 2: Verify batch 4**

```bash
python3 -c "
import json
with open('docs/yzh-test/translations.json') as f:
    t = json.load(f)
count = sum(1 for k in t if 131 <= int(k) <= 182)
print(f'Batch 4 complete: {count} paragraphs translated.')
"
```

Expected: 52 paragraphs.

- [ ] **Step 3: Commit**

```bash
git add docs/yzh-test/translations.json
git commit -m "feat: translate detailed description second half, device, computer (batch 4/5)"
```

---

### Task 7: Translate Batch 5 — Abstract + Drawing Labels

**Files:**
- Modify: `docs/yzh-test/translations.json`

**Scope:** Paragraphs 183-201. Non-empty indices: 186, 188, 191, 193, 197, 199. Empty indices to skip: 183, 184, 185, 187, 189, 190, 192, 194, 195, 196, 198, 200, 201.

- [ ] **Step 1: Translate paragraphs 186, 188, 191, 193, 197, 199**

Key translation notes:
- Index 186: "图 1" → "FIG. 1"
- Index 188: "图 2" → "FIG. 2"
- Index 191: "图 3" → "FIG. 3"
- Index 193: "图 4" → "FIG. 4"
- Index 197: "图 5" → "FIG. 5"
- Index 199: Abstract text — must be concise summary matching summary section

- [ ] **Step 2: Verify all 187 translations complete**

```bash
python3 -c "
import json
with open('docs/yzh-test/translations.json') as f:
    t = json.load(f)
raw = json.load(open('docs/yzh-test/paragraphs_raw.json'))
missing = [p['index'] for p in raw if p['text'].strip() and str(p['index']) not in t]
if missing:
    print(f'MISSING translations for indices: {missing}')
else:
    print(f'All {len(t)} translations complete. No missing paragraphs.')
"
```

Expected: "All 187 translations complete. No missing paragraphs."

- [ ] **Step 3: Commit**

```bash
git add docs/yzh-test/translations.json
git commit -m "feat: translate abstract and drawing labels (batch 5/5) — all 187 paragraphs done"
```

---

### Task 8: Write-back Translated DOCX

**Files:**
- Create: `docs/yzh-test/SP25722155WO 申请文件_EN.docx`

- [ ] **Step 1: Run docx replace**

```bash
python3 scripts/docx_helper.py replace \
  "docs/yzh-test/SP25722155WO 申请文件.docx" \
  "docs/yzh-test/SP25722155WO 申请文件_EN.docx" \
  docs/yzh-test/translations.json
```

Expected: No error output. Output file created.

- [ ] **Step 2: Verify output file exists and is valid**

```bash
python3 -c "
import json
from docx import Document

# Verify output DOCX
doc = Document('docs/yzh-test/SP25722155WO 申请文件_EN.docx')
print(f'Output DOCX paragraphs: {len(doc.paragraphs)}')

# Verify translations were applied
with open('docs/yzh-test/translations.json') as f:
    t = json.load(f)

# Check first claim
print(f'First paragraph: {doc.paragraphs[0].text[:100]}')
print(f'Expected: {t[\"0\"][:100]}')
assert doc.paragraphs[0].text == t['0'], 'First paragraph mismatch!'
print('Output DOCX verified successfully.')
"
```

- [ ] **Step 3: Commit**

```bash
git add "docs/yzh-test/SP25722155WO 申请文件_EN.docx"
git commit -m "feat: generate translated DOCX for SP25722155WO"
```

---

### Task 9: Verification Report

**Files:**
- Create: `docs/2026-05-21-02-专利翻译报告.md`

- [ ] **Step 1: Run automated verification checks**

```bash
python3 -c "
import json

with open('docs/yzh-test/translations.json') as f:
    t = json.load(f)
with open('docs/yzh-test/paragraphs_raw.json') as f:
    raw = json.load(f)
with open('docs/yzh-test/terminology.json') as f:
    term = json.load(f)

# Check 1: Paragraph count
non_empty_source = [p for p in raw if p['text'].strip()]
translated_count = len(t)
print(f'Source non-empty: {len(non_empty_source)}, Translated: {translated_count}')

# Check 2: Claim numbering (claims 1-8 should start paragraphs 0,5,8,13,19,24,25,26)
claim_starts = [0, 5, 8, 13, 19, 24, 25, 26]
for idx in claim_starts:
    text = t.get(str(idx), '')
    has_claim = 'claim' in text.lower()
    print(f'  Claim at [{idx}]: claim keyword present={has_claim}')

# Check 3: Figure references
fig_count = 0
for k, v in t.items():
    fig_count += v.count('FIG.')
print(f'Total FIG. references: {fig_count}')

# Check 4: Terminology consistency
for zh, en in list(term.items())[:5]:
    uses = sum(1 for v in t.values() if en in v)
    print(f'  Term \"{zh}\" → \"{en}\": used in {uses} paragraphs')

print('Verification complete.')
"
```

- [ ] **Step 2: Write verification report**

Create `docs/2026-05-21-02-专利翻译报告.md` with:
- Task info (date, source file, output file)
- Terminology table summary (total terms count)
- Paragraph coverage: 187/187
- Claim verification: 8 claims, numbering and references checked
- Figure references: FIG. 1-5 all present
- Terminology consistency check results
- Any issues found and how they were resolved

- [ ] **Step 3: Commit**

```bash
git add docs/2026-05-21-02-专利翻译报告.md
git commit -m "docs: add translation verification report for SP25722155WO"
```

---

### Task 10: Write Reusable Workflow Document

**Files:**
- Create: `docs/patent-translation-workflow.md`

- [ ] **Step 1: Write the workflow document**

Create `docs/patent-translation-workflow.md` with the following structure:

```markdown
# Patent Translation Workflow

## Overview
Standard workflow for translating Chinese patent application documents to English...

## Step 1: Extract Source Text
Command, expected output, notes about empty paragraphs...

## Step 2: Build Terminology Table
How to extract terms, fixed translations from 专利翻译要求.md,
domain-specific extraction tips...

## Step 3: Batch Translation
How to split by structure, recommended batch sizes,
translation rules per section type...

## Step 4: Write Back to DOCX
Command, format requirements...

## Step 5: Verification
Checklist of verification items, automated check commands...

## Pitfalls and Solutions
Document issues encountered during actual translation
and how to avoid them...
```

Content must be based on actual experience from this translation task. Include:
- The exact batch split strategy that worked
- Empty paragraph handling (skip them in translations.json)
- Drawing label paragraphs are often just "图 X" and need simple translation
- The terminology table structure that proved useful
- Verification commands

- [ ] **Step 2: Review workflow doc completeness**

Read through the workflow doc and verify:
- All 5 steps have concrete commands
- Pitfalls section has at least 3 real items
- Terminology table template is included
- No placeholders (TBD, TODO, etc.)

- [ ] **Step 3: Commit**

```bash
git add docs/patent-translation-workflow.md
git commit -m "docs: add reusable patent translation workflow"
```
