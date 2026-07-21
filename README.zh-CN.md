# 专利翻译校对 Skill (Patent Translation Proofreading)

适用于 AI 编程 Agent 的确定性**中英专利翻译与校对** Skill 扩展。在整个流程中严格执行法律准确性、术语一致性、结构忠实度以及 DOCX 格式保留。

> [English Version](README.md)

## 安装方式

使用通用 `skills` CLI 安装：

```bash
npx skills add hengbo12345/skills#patent-translation

or

npx skills add https://gitee.com/hengbo12345/sayHello.git#patent_translation_agent
```

使用 Bun:

```bash
bunx skills add hengbo12345/skills#patent-translation

or

bunx skills add https://gitee.com/hengbo12345/sayHello.git#patent_translation_agent
```

安装器会自动识别当前活跃的 Agent（Claude Code、Codex、OpenCode），并将 Skill 放置到对应的目标目录中。

## 支持的 Agent

| Agent | 安装目标路径 |
|:---|:---|
| Claude Code | `~/.claude/skills/patent-translation-proofreading/` |
| Codex | `~/.codex/skills/patent-translation-proofreading/` |
| OpenCode | 工作区 `.opencode/tools/` |

## 核心特性

- **完整翻译流水线** — 提取段落 → 术语提取 → 分包计划 → 约束翻译 → 校验检查 → 替换 DOCX
- **校对工作流** — 结构对齐、逐句对照评估、生成 Markdown 诊断报告
- **DOCX 格式保留** — 字体、样式、表格和排版在提取与替换后保持不变
- **术语一致性管控** — 在翻译前建立锁定术语表，全文严格强制执行一致性
- **校验卡口 (Validation Gate)** — 在 100% 段落覆盖率与术语校验通过前，禁止替换 DOCX
- **短语记忆库** — 可检索的专利常用固定表达、首选译法和模板句式库
- **权利要求感知** — 严格区分过渡词（comprising / consisting of / consisting essentially of），完整保留引用关系

## 环境依赖

| 依赖项 | 适用用途 |
|:---|:---|
| Python 3 | 运行辅助脚本 |
| `python-docx` | DOCX 文件的段落提取与替换 |
| `pandoc` | 校对时的 DOCX 文本转换 |
| Node.js + Bun | OpenCode 工具集成（仅限 OpenCode 用户） |

安装 Python 依赖：

```bash
pip install python-docx
```

## 使用示例

### 1. 执行翻译任务

提示词示例：

```text
将专利申请文档 "docs/xxx.docx" 从中文翻译成英文，译文输出为 DOCX 文件保存在 docs 下，保留源格式。
```

Agent 将自动按照以下步骤执行流水线：
1. 从 DOCX 中提取段落
2. 对照标准专利结构核对语义切片
3. 提取并建立术语表
4. 按章节制定分批（Batch）计划
5. 分批执行约束翻译
6. 校验翻译覆盖率与一致性
7. 替换生成最终 translated DOCX
8. 最终审计

### 2. 执行校对任务

提示词示例：

```text
"xxx-Translation.docx" 是翻译稿，"xxx.docx" 是原稿，请审查并校对，输出校对报告。
```

或者直接运行内置的校对脚本：

```bash
python3 <skill>/scripts/generate_proofread_report.py \
  original.docx translation.docx terminology.json report.md [--direction zh2en|en2zh]
```

### 3. 使用 DOCX 辅助工具

```bash
# 提取段落（输出 JSON 数组，包含 index, text, section）
python3 <skill>/scripts/docx_helper.py extract input.docx

# 替换段落（保留原字体、样式、表格、版式）
python3 <skill>/scripts/docx_helper.py replace input.docx output.docx translations.json
```

`translations.json` 格式要求：`{"0": "0段译文", "1": "1段译文", ...}`

## 项目目录结构

```
skills/patent-translation-proofreading/
├── SKILL.md                    # 核心 Skill 定义与工作流说明
├── scripts/
│   ├── docx_helper.py          # 支持格式保留的 DOCX 提取/替换工具
│   ├── generate_proofread_report.py  # 自动化校对报告生成器
│   ├── build_terminology.py    # 术语提取辅助脚本
│   ├── search_phrase_memory.py # 短语记忆库检索脚本
│   └── validate_translation.py # 翻译规则与一致性校验脚本
├── references/
│   ├── patent-translation-requirements.md  # 专利翻译要求规范
│   ├── docx-helper-guide.en.md             # DOCX Helper 使用指南
│   ├── workflow.md                         # 工作区 Agent 详细流转规则
│   ├── rules/                              # 阶段性动态加载规则
│   │   ├── terminology.md
│   │   ├── translation.md
│   │   ├── claims.md
│   │   ├── validation.md
│   │   └── proofreading.md
│   └── phrase-memory/                      # 可检索的短语/样板句式库
└── opencode/
    └── tools/                              # OpenCode TypeScript 工具定义
```

## 运行时工作内存

在专利工作区中运行时，Skill 会使用以下文件作为工作内存：

| 文件 | 作用说明 |
|:---|:---|
| `runtime/terminology.json` | 当前文档提取的锁定术语表 |
| `runtime/translation_memory.json` | 重复章节的已校验译文记忆库 |
| `runtime/batch_plan.md` | 基于语义切片制定的分批翻译计划 |
| `runtime/translations.json` | 用于 DOCX 替换的累计译文文件 |

这些文件属于工作区临时生成文件，已被 `.gitignore` 忽略。

## 开源协议

MIT
