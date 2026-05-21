# docx_helper.py 工具说明

## 概述

`docx_helper.py` 是一个基于 `python-docx` 的 DOCX 文件翻译辅助工具。它通过两阶段操作（提取 / 替换）实现文档翻译，同时**完整保留源文件的格式**（字体、字号、加粗、斜体、颜色、段落样式、表格布局等）。

**设计目标**：将 DOCX 文件的"格式解析"与"文本翻译"解耦——本工具只负责提取纯文本和回写翻译结果，翻译逻辑由调用方（翻译 Agent）自行实现。

## 前置依赖

```
pip install python-docx
```

- Python 3.6+
- `python-docx` 库

## 命令语法

### 1. extract — 提取段落文本

```bash
python3 docx_helper.py extract <input.docx>
```

**功能**：读取 DOCX 文件，按 XML 文档顺序提取所有段落的纯文本，输出 JSON 数组到 **stdout**。

**输出格式**：

```json
[
  {"index": 0, "text": "第一章 概述"},
  {"index": 1, "text": "本文档介绍了..."},
  {"index": 2, "text": ""},
  {"index": 3, "text": "1.1 背景说明"}
]
```

**字段说明**：

| 字段 | 类型 | 说明 |
|------|------|------|
| `index` | int | 段落序号，从 0 开始，严格按 XML 文档顺序编号（含表格内段落） |
| `text` | string | 段落的完整纯文本，多个 run 的文本会被拼接；空段落输出空字符串 |

**遍历规则**：
- 正文段落（`w:p`）按出现顺序依次编号
- 表格（`w:tbl`）内部段落按"行 → 单元格 → 段落"的顺序编入同一序列
- 正文段落与表格段落共享同一个递增索引，保证 `extract` 和 `replace` 使用一致的编号

### 2. replace — 回写翻译文本

```bash
python3 docx_helper.py replace <input.docx> <output.docx> <translations.json>
```

**功能**：读取源 DOCX 文件和翻译 JSON，将翻译后的文本写回对应段落，保存为新文件。未出现在 JSON 中的段落保持不变。

**translations.json 格式**：

```json
{
  "0": "Chapter 1 Overview",
  "1": "This document describes...",
  "3": "1.1 Background"
}
```

- 键：段落 `index` 的**字符串形式**（如 `"0"`, `"1"`, `"42"`）
- 值：翻译后的文本
- 空段落（`text` 为空字符串或纯空白）不需要出现在 JSON 中，它们会原样保留

## 格式保留机制

`replace` 操作**不修改段落样式和 run 格式**，只替换文本内容：

| 场景 | 处理方式 |
|------|----------|
| 单 run 段落 | 直接替换 `w:t` 元素文本，保留 run 的所有格式属性（字体、字号、加粗等） |
| 多 run 段落 | 译文写入第一个 run 并保留其格式，后续 run 的文本清空 |
| 无 run 段落 | 创建新 run 写入译文 |
| 未提供翻译的段落 | 原样保留，不做任何修改 |
| 空段落 | 原样保留 |

**注意**：多 run 段落（同一段落内有多种格式片段）翻译后会丢失 run 间的格式差异，仅保留第一个 run 的格式。这在大多数翻译场景下是可接受的。

## 翻译 Agent 集成工作流

翻译 Agent 可按以下步骤使用本工具完成 DOCX 翻译：

```
┌─────────────────────────────────────────────────┐
│  Phase 1: Extract                               │
│  $ python3 docx_helper.py extract input.docx    │
│  → 获取段落列表 JSON                             │
├─────────────────────────────────────────────────┤
│  Phase 2: Translate（由 Agent 实现）             │
│  - 过滤掉空段落（text 为空或纯空白）              │
│  - 将需要翻译的段落按批次调用翻译 API             │
│  - 构建 translations.json: {"index": "译文", ...}│
├─────────────────────────────────────────────────┤
│  Phase 3: Replace                               │
│  $ python3 docx_helper.py replace \             │
│      input.docx output.docx translations.json   │
│  → 输出格式一致的翻译稿                          │
└─────────────────────────────────────────────────┘
```

### 完整示例

**Step 1 — 提取**

```bash
python3 docx_helper.py extract report.docx > paragraphs.json
```

`paragraphs.json` 内容：

```json
[
  {"index": 0, "text": "季度报告"},
  {"index": 1, "text": "2024年第一季度"},
  {"index": 2, "text": ""},
  {"index": 3, "text": "本季度业绩良好。"}
]
```

**Step 2 — 翻译（伪代码）**

```python
import json

with open("paragraphs.json") as f:
    paragraphs = json.load(f)

translations = {}
for p in paragraphs:
    text = p["text"].strip()
    if not text:
        continue  # 跳过空段落
    # 调用翻译 API
    translated = your_translate_api(text, source_lang="zh", target_lang="en")
    translations[str(p["index"])] = translated

with open("translations.json", "w", encoding="utf-8") as f:
    json.dump(translations, f, ensure_ascii=False)
```

**Step 3 — 回写**

```bash
python3 docx_helper.py replace report.docx report_en.docx translations.json
```

生成的 `report_en.docx` 保留原始格式，文本已替换为英文翻译。

### 批量翻译建议

对于段落较多的文档，建议分批翻译以控制单次请求大小：

- **建议批次大小**：每批累计不超过 2000 字符
- **批次间延迟**：2 秒以上，避免触发 API 限流
- **批内标记方案**（可选）：将同一批次的段落用编号标记拼接后一次性翻译，如：

```
⟨⟨001⟩⟩ 季度报告
⟨⟨002⟩⟩ 2024年第一季度
⟨⟨003⟩⟩ 本季度业绩良好。
```

翻译结果中解析标记即可还原对应关系。标记符号 `⟨⟨⟩⟩` 使用数学角括号，不易与正文冲突。

- **降级策略**：如果批量翻译失败，可回退为逐段落单独翻译

## 错误处理

- 所有错误信息输出到 **stderr**，并以非零退出码退出
- 正常输出仅写入 **stdout**，可安全重定向
- 子进程超时：调用方应设置合理的超时（建议 5 分钟）

```bash
# 检查执行是否成功
if ! python3 docx_helper.py extract input.docx > paragraphs.json 2>error.log; then
    echo "提取失败: $(cat error.log)"
    exit 1
fi
```

## 局限性

| 限制 | 说明 |
|------|------|
| 多 run 格式丢失 | 同一段落内有多种格式（如部分加粗）时，翻译后只保留第一个 run 的格式 |
| 不处理图片/图表 | 仅提取和替换文本段落，图片、图表、SmartArt 等不受影响也不可翻译 |
| 不处理页眉/页脚 | 仅处理文档正文（`w:body`），不包括页眉、页脚、批注 |
| 不处理嵌入对象 | 嵌入的 OLE 对象、VBA 宏等不受影响 |
| 纯文本粒度 | 提取的是段落级纯文本，不保留段落内的格式边界信息 |

## 文件位置

```
scripts/docx_helper.py
```

调用方在 Go 代码中通过 `pythonHelperPath()` 自动定位此文件——先查找相对于可执行文件的路径，再回退到 `./scripts/docx_helper.py`。
