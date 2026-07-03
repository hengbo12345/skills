# Quick Start
- 翻译提示词：`将专利申请文档“docs/xxx.docx”从[中文翻译成英文/英文翻译成中文]，译文输出为docx文件保存在docs下，保留源格式。并记录翻译的主要过程到任务报告。`
- LMNotebook校对提示词： `"***-Translation.docx" 是翻译稿，"***.docx" 是原稿，请根据来源中翻译报告、翻译指南，重新审查并校对，分析术语表是否准确、翻译稿是否符合翻译要求，并输出校对审查报告`


# Plan
当前还是：
“LLM + prompt”

下一步应该变成：
“LLM + compiler pipeline”

即：

extract
→ terminology
→ batch plan
→ translation memory
→ constrained translation
→ validator
→ blocker
→ repair
→ final assembly

这才是稳定的专利翻译系统。

Todo：

你现在已经进入了：

# “Prompt Engineering → Translation Infrastructure”

的阶段。

这是本质变化。

普通做法：

```text
LLM
→ 翻译
→ 输出
```

而真正稳定的专利翻译系统应该是：

# “Compiler Pipeline”

类似：

```text
Source Patent
    ↓
Parser
    ↓
IR（中间表示）
    ↓
Terminology Resolver
    ↓
Translation Memory
    ↓
Constrained Translator
    ↓
Validator
    ↓
Repair Engine
    ↓
Assembler
    ↓
Final DOCX
```

这和编译器：

```text
Source Code
→ AST
→ IR
→ Optimizer
→ Codegen
→ Linker
```

是同一种思想。

---

# 一、为什么必须 compiler pipeline

因为 LLM 最大问题：

| 问题               | 本质                   |
| ---------------- | -------------------- |
| 术语漂移             | 无状态                  |
| claim wording 变化 | 无 IR                 |
| 重复步骤不同           | 无 translation memory |
| 大文档退化            | context 污染           |
| 法律词混用            | 无 constraint system  |
| 漏段落              | 无 coverage check     |
| 风格随机             | 非 deterministic      |

所以：

# 不要让 LLM “直接翻译”

而要：

# “让 LLM 在受控 IR 上执行 constrained generation”

这是核心思想。

---

# 二、完整 Compiler Pipeline 架构

推荐：

```text
1. Source Extractor
2. Structural Parser
3. Patent IR Builder
4. Terminology Compiler
5. Translation Memory Engine
6. Constraint Engine
7. Batch Scheduler
8. Translation Executor
9. Validation Engine
10. Repair Engine
11. Final Assembler
```

下面详细讲。

---

# 三、Stage 1：Source Extractor

作用：

把 DOCX/PDF 变成：

# “稳定段落流”

输出：

```json
[
  {
    "index": 0,
    "text": "...",
    "style": "...",
    "section": "...",
    "empty": false
  }
]
```

这一步类似：

# lexer/tokenizer

---

# 四、Stage 2：Structural Parser（极其重要）

这是你现在最缺的。

LLM 失败最大原因：

# “不知道专利结构”

所以必须先 parse。

---

## 输出 Patent AST

类似：

```json
{
  "claims": {
    "independent": [1,5],
    "dependent": [2,3,4]
  },
  "sections": {
    "abstract": [...],
    "background": [...],
    "summary": [...],
    "embodiments": [...]
  },
  "figures": ["FIG1","FIG2"]
}
```

这一步：

# 不用 LLM

用 regex + rule parser。

---

## 为什么重要

因为：

claim：

```text
其特征在于
```

和 embodiment：

```text
在一个实施例中
```

翻译策略不同。

---

# 五、Stage 3：Patent IR（核心）

这是最关键思想。

不要直接翻译文本。

而是：

# 先转成 IR（Intermediate Representation）

类似编译器。

---

# Patent IR 示例

```json
{
  "type": "claim_step",
  "claim": 1,
  "step": 3,
  "source": "获取历史降雨数据",
  "normalized": "获取 历史 降雨 数据",
  "legal_role": "method_step",
  "repeated_group": "RG_14",
  "locked": false
}
```

---

# IR 的巨大价值

LLM 不再处理：

# “模糊自然语言文档”

而是：

# “结构化法律节点”

这会让稳定性暴增。

---

# 六、Stage 4：Terminology Compiler

你现在 terminology.json 太原始。

真正应该：

---

## 术语编译

输入：

```json
{
  "获取": "obtain",
  "滑坡": "landslide"
}
```

输出：

```json
{
  "获取": {
    "translation": "obtain",
    "locked": true,
    "category": "verb",
    "priority": 10
  }
}
```

---

# 为什么

因为：

不是所有术语优先级一样。

例如：

| 类型                 | 优先级 |
| ------------------ | --- |
| claim legal phrase | 100 |
| module name        | 95  |
| technical term     | 80  |
| common verb        | 30  |

---

# 七、Stage 5：Translation Memory Engine（极重要）

这是最值得做的。

---

## 核心思想

专利：

# 重复率极高

所以：

不要重新翻译。

---

# Translation Memory

```json
{
  "获取历史降雨数据": {
    "translation": "obtaining historical rainfall data",
    "locked": true
  }
}
```

---

# 工作流

翻译前：

```python
if source in TM:
    reuse()
else:
    call_llm()
```

这会：

* 提高一致性
* 提高速度
* 降低 token
* 降低 hallucination

---

# 八、Stage 6：Constraint Engine（真正关键）

这是核心。

不是：

```text
“请不要 paraphrase”
```

而是：

# “从系统层禁止”

---

# Constraint System

例如：

```json
{
  "forbidden_terms": [
    "consisting of"
  ],
  "required_mapping": {
    "包括": "comprising"
  },
  "locked_segments": {
    "claim1_step2": "..."
  }
}
```

---

# 运行时强约束

翻译后：

```python
assert "consisting of" not in output
```

失败：

# 自动 repair

---

# 九、Stage 7：Batch Scheduler

不是简单：

```text
每50段
```

而是：

# semantic batching

---

## 正确 batching

```text
Batch 1:
Claims

Batch 2:
Summary

Batch 3:
Embodiments

Batch 4:
Apparatus
```

因为：

# 不同 section 的翻译模式不同

---

# 十、Stage 8：Constrained Translation Executor

这是：

# “真正调用 LLM 的地方”

但：

LLM 已经被大量约束。

---

## 输入

不是原文。

而是：

```json
{
  "source": "...",
  "section": "claim",
  "locked_terms": {...},
  "translation_memory": {...},
  "constraints": {...}
}
```

---

# 所以 LLM 变成：

# “受控 codegen”

而不是自由创作。

---

# 十一、Stage 9：Validation Engine

这一步：

# 必须独立于 LLM

不要：

```text
“请检查自己”
```

这是错误路线。

---

# 正确做法

纯程序：

```python
coverage_check()
term_check()
claim_check()
fig_check()
repeat_check()
```

---

# 十二、Stage 10：Repair Engine（高级）

真正高级系统：

# 自动修复

---

## 例子

发现：

```text
consisting of
```

自动：

```python
replace("consisting of", "comprising")
```

---

# 再例如

发现 repeated section 不一致：

自动：

```python
reuse canonical translation
```

---

# 十三、Stage 11：Assembler

最后：

```text
validated translations
→ DOCX replace
→ final report
```

---

# 十四、真正关键：IR 才是核心

你现在：

```text
docx
→ llm
→ docx
```

太脆弱。

正确应该：

```text
docx
→ parsed structure
→ patent IR
→ constrained translation
→ validated IR
→ docx
```

---

# 十五、推荐真正的数据结构（重要）

你应该建立：

---

## 1. Patent IR

```json
{
  "id": "claim1_step2",
  "type": "claim_step",
  "source": "...",
  "translation": "...",
  "locked": true,
  "repeat_group": "RG12"
}
```

---

## 2. Translation Memory

```json
{
  "source_hash": {
    "source": "...",
    "translation": "...",
    "validated": true
  }
}
```

---

## 3. Constraint Graph

```json
{
  "required_terms": {},
  "forbidden_terms": [],
  "locked_segments": {}
}
```

---

# 十六、最重要升级（你应该优先做）

优先级：

---

# 第一优先级

## Translation Memory

收益最大。

---

# 第二优先级

## Patent IR

稳定性暴增。

---

# 第三优先级

## Constraint Engine

真正阻止胡翻。

---

# 第四优先级

## Repair Engine

减少人工。

---

# 十七、最终系统架构（推荐）

最终你会得到：

```text
Patent Translation Compiler

Frontend:
    DOCX Parser
    Structure Parser
    Patent AST Builder

Middle-end:
    Patent IR
    Terminology Compiler
    Translation Memory
    Constraint Engine
    Batch Scheduler

Backend:
    LLM Translation Executor
    Validation Engine
    Repair Engine
    DOCX Assembler
```

---

# 十八、最本质的一句话

你现在不要再把：

# “LLM 当翻译员”

而要：

# “LLM 当 constrained code generator”

这才是：

# 专利翻译系统真正稳定的核心。
