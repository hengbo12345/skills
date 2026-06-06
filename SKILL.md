---
name: translation-workflow
description: Professional document translation and proofreading workflow for Word (.docx) documents with multi-batch processing, terminology management, and draft comparison.
---

# Translation Workflow Skill

## Overview

This skill provides professional document translation and proofreading workflows for OpenClaw. It supports Word (.docx) documents with multi-batch processing, terminology management, and multiple draft comparison.

## Capabilities

### Translation Workflow
- Convert Word documents to Markdown
- Analyze document structure and terminology
- Translate to target languages with human-in-the-loop verification
- Generate pure translation Word document
- Export sentence-by-sentence alignment JSON file

### Proofreading Workflow
- Compare source with multiple translation drafts
- Detect terminology, grammar, and fluency issues
- Generate annotated Word document with comments
- Generate proofreading report JSON
- Create final polished translation based on user feedback

## Trigger Phrases

### Translation
- "启动专业文档翻译流程"
- "start translation workflow"

### Proofreading
- "启动专业文档校对流程"
- "start proofreading workflow"

## Workflow States

This skill operates in two modes:

### 1. Parameter Collection Mode
- Collect required parameters (document, target language, requirements, background)
- Validate inputs
- Transition to execution mode

### 2. Execution Mode
- Process document (translation or proofreading)
- Maintain session state
- Handle user interactions
- Generate outputs

## Implementation Details

## Dependencies

### External Dependencies
- **Pandoc**: Must be installed on the system for Word ↔ Markdown conversion
- **Python 3.x**: Must be installed for utility scripts
- **Node.js**: Available in OpenClaw environment

### Internal Dependencies
- `utils/pandoc.js`: Pandoc wrapper for format conversion
- `utils/batch_splitter.py`: Document batch splitting by semantic and structure
- `utils/sentence_aligner.py`: Sentence alignment between source and drafts
- `utils/json_exporter.py`: JSON export for translation/proofreading results
- `utils/wrapper.js`: Python script execution wrapper
- `utils/error-handler.js`: Error handling and validation
- `utils/logger.js`: Comprehensive logging system

## Translation Workflow

### Step 1: Task Initiation

When user triggers translation workflow:

1. Spawn new sub-session with mode: "session", label: "translation-workflow"
2. Load translation-workflow skill in new session
3. Clean context in new session
4. Display welcome message:
   ```
   欢迎进入专业文档翻译工作流！请提供以下信息：

   1️⃣ 上传 Word 文档（.docx）
   2️⃣ 目标语言（如：英语、日语、德语）
   3️⃣ 翻译要求（如：保持专业术语一致、口语化翻译）
   4️⃣ 背景说明（如：这是一份技术文档，读者是工程师）

   请先上传文档，或一次性提供所有信息。
   ```

### Step 2: Parameter Collection

Collect and validate parameters:

**Required Parameters:**
- `document`: Word file path (.docx only)
- `targetLanguage`: Target language (e.g., "英语", "日语")
- `translationRequirements`: Translation requirements (e.g., "保持专业术语一致")
- `background`: Background information (e.g., "这是一份医疗设备使用手册")

**Validation:**
- Check file extension is `.docx`
- Check target language is not empty
- Check translation requirements is not empty

### Step 3: File Reception and Conversion

1. Save received file to `/tmp/openclaw-translation-workflow/<session-id>/input/`
2. Convert to Markdown:
   - Call `pandoc.js.wordToMarkdown(inputPath, outputMarkdownPath, mediaDir)`
   - Extract images to `./media/` directory
3. Read converted Markdown content
4. Create session directories:
   - `input/`: Original files
   - `markdown/`: Converted Markdown files
   - `json/`: Alignment JSON files
   - `output/`: Output files
   - `logs/`: Log files

### Step 4: Document Summary

1. Read `markdown/input.md`
2. Load `prompts/translate-summary.md`
3. Replace placeholders:
   - `{{DOCUMENT_CONTENT}}`: Markdown content
4. Send to LLM for summary
5. Display summary to user:
   - Document title
   - Chapter structure
   - Word count
   - Content types
   - Terminology candidates
   - Logical structure

### Step 5: Terminology and Logic Confirmation

1. User confirms terminology translations
2. User confirms logic understanding (if misinterpreted)
3. Record to `json/translation-context.json`:
   ```json
   {
     "targetLanguage": "日语",
     "translationRequirements": "保持专业术语一致",
     "background": "这是一份医疗设备使用手册",
     "terminology": {
       "医疗设备": "医療機器",
       "使用手册": "使用マニュアル"
     },
     "confirmedAt": "2026-03-27T17:00:00Z"
   }
   ```

### Step 6: Batch Processing

1. Call `batch_splitter.py`:
   - Input: `markdown/input.md`
   - Output: JSON with batch list
2. Display batch information to user:
   - Total batches
   - Total words
   - Batch list (id, type, word_count)
3. User confirms batch structure

### Step 7: Batch Translation (Loop)

For each batch:

1. Extract batch content from `markdown/input.md`
2. Load `prompts/translate-batch.md`
3. Replace placeholders:
   - `{{TARGET_LANGUAGE}}`: From context
   - `{{TRANSLATION_REQUIREMENTS}}`: From context
   - `{{BACKGROUND}}`: From context
   - `{{TERMINOLOGY_MAPPING}}`: From context
   - `{{BATCH_CONTENT}}`: Batch content
4. Send to LLM for translation
5. Save translation to `markdown/translated-batch-<N>.md`
6. Display translation result to user
7. Highlight uncertain parts marked with `<!-- NOTE: ... -->`
8. User confirms or requests modifications
9. Continue to next batch

### Step 8: Merge Batches

1. Combine all translated batches into `markdown/translated-full.md`
2. Ensure proper markdown formatting

### Step 9: Generate JSON Alignment File

1. Call `sentence_aligner.py`:
   - Input: `markdown/input.md`
   - Output: JSON alignment
2. Add translation notes to alignment
3. Save to `json/alignment.json`

### Step 10: Generate Pure Translation Word Document

1. Call `pandoc.js.markdownToWord(inputMarkdownPath, outputDocxPath)`
2. Process image links if needed
3. Save to `output/translated.docx`

### Step 11: Send Results to User

1. Send `output/translated.docx` via Telegram
2. Send `json/alignment.json` via Telegram
3. Display success message:
   ```
   ✅ 翻译完成！

   📄 纯翻译文档：translated.docx
   📋 JSON 对照文件：alignment.json

   如需进一步修改，请使用校对流程。
   ```

### Step 12: Cleanup (Optional)

1. User can request cleanup with "清理临时文件" or "结束会话"
2. Remove `/tmp/openclaw-translation-workflow/<session-id>/`

## Proofreading Workflow

### Step 1: Task Initiation

When user triggers proofreading workflow:

1. Spawn new sub-session with mode: "session", label: "proofreading-workflow"
2. Load translation-workflow skill in new session (proofreading mode)
3. Clean context in new session
4. Display welcome message:
   ```
   欢迎进入专业文档校对工作流！请提供以下信息：

   1️⃣ 原文 Word 文档（.docx）
   2️⃣ 翻译初稿文档（可上传多份，用于对比分析）
   3️⃣ 翻译要求（如：保持专业术语一致、口语化翻译）
   4️⃣ 背景说明（如：这是一份技术文档，读者是工程师）

   请先上传原文，或一次性提供所有信息。
   ```

### Step 2: Parameter Collection

**Required Parameters:**
- `sourceDocument`: Source Word file path (.docx only)
- `draftDocuments`: Translation draft file paths (1 or more)
- `proofreadingRequirements`: Proofreading requirements
- `background`: Background information

**Validation:**
- Check file extensions are `.docx`
- Check source document exists
- Check at least one draft document exists
- Check proofreading requirements is not empty

### Step 3: File Reception and Conversion

1. Save files to `/tmp/openclaw-translation-workflow/<session-id>/input/`
2. Convert all files to Markdown:
   - Source: `pandoc source.docx -t markdown -o markdown/source.md --extract-media=./media`
   - Draft 1: `pandoc draft1.docx -t markdown -o markdown/draft1.md --extract-media=./media`
   - Draft 2: `pandoc draft2.docx -t markdown -o markdown/draft2.md --extract-media=./media`
3. Extract images to `./media/` directory

### Step 4: Document Summary

1. Read all Markdown files
2. Load `prompts/proofread-summary.md`
3. Replace placeholders:
   - `{{SOURCE_CONTENT}}`: Source content
   - `{{DRAFT1_CONTENT}}`: Draft 1 content
   - `{{DRAFT2_CONTENT}}`: Draft 2 content (or empty string if only 1 draft)
4. Send to LLM for summary
5. Display summary to user:
   - Source title, chapter structure, word count
   - Draft comparison (terminology, style, coverage, quality)
   - Aggregated terminology candidates
   - Logical structure

### Step 5: Terminology and Logic Confirmation

1. User confirms terminology standard
2. User confirms draft preference (if multiple versions)
3. User confirms proofreading focus (terminology, grammar, fluency, etc.)
4. Record to `json/proofreading-context.json`:
   ```json
   {
     "proofreadingRequirements": "保持专业术语一致",
     "background": "这是一份医疗设备使用手册",
     "terminologyStandard": {
       "医疗设备": "医療機器",
       "使用手册": "使用マニュアル"
     },
     "draftPreference": "draft1",
     "proofreadingFocus": ["terminology", "grammar", "fluency"],
     "confirmedAt": "2026-03-27T17:00:00Z"
   }
   ```

### Step 6: Align Source and Drafts

1. Call `sentence_aligner.py`:
   - Input: `markdown/source.md`, `markdown/draft1.md`, `markdown/draft2.md`
   - Output: JSON alignment with `d1`, `d2` fields
2. Save to `json/alignment-temp.json`

### Step 7: Batch Processing

Same as translation workflow: call `batch_splitter.py` and display batch information.

### Step 8: Batch Proofreading (Loop)

For each batch:

1. Extract batch content from `json/alignment-temp.json`
2. Load `prompts/proofread-batch.md`
3. Replace placeholders:
   - `{{PROOFREADING_REQUIREMENTS}}`: From context
   - `{{BACKGROUND}}`: From context
   - `{{TERMINOLOGY_STANDARD}}`: From context
   - `{{PROOFREADING_FOCUS}}`: From context
   - `{{ALIGNMENT_DATA}}`: Batch alignment data
4. Send to LLM for proofreading
5. Update `json/alignment-temp.json` with annotations (n1, n2, etc.)
6. Display proofreading result to user
7. Highlight annotations
8. User confirms or requests modifications
9. Continue to next batch

### Step 9: Generate JSON Report

1. Call `json_exporter.py`:
   - Input: `json/alignment-temp.json`
   - Output type: `proofreading`
   - Output: JSON report with issues categorized
2. Save to `json/proofreading-report.json`

### Step 10: Generate Word Annotated Document

1. Generate Word document with annotations based on alignment data
2. Save to `output/proofread-annotated.docx`

### Step 11: Send Annotated Results

1. Send `output/proofread-annotated.docx` via Telegram
2. Send `json/proofreading-report.json` via Telegram
3. Ask user: "是否需要根据批注修改，生成最终翻译稿？"

### Step 12: User Instruction Processing

If user wants final translation:

1. Collect user instructions on annotations
2. Options:
   - Batch mode: User provides list of modifications
   - Interactive mode: AI asks sentence by sentence
3. For each instruction:
   - Select best draft version
   - Fix terminology, grammar, fluency issues
   - Record modifications

### Step 13: Generate Final Translation

1. Based on user instructions, create final translation
2. Update `json/alignment-temp.json` with `final` field
3. Generate final Markdown: `markdown/final.md`
4. Call `pandoc.js.markdownToWord` to create `output/final.docx`

### Step 14: Send Final Results

1. Send `output/final.docx` via Telegram
2. Display success message:
   ```
   ✅ 最终翻译稿已生成！

   📄 最终翻译文档：final.docx
   📋 JSON 对照文件：（包含最终翻译）
   
   校对流程完成。
   ```

### Step 15: Cleanup (Optional)

Same as translation workflow.

## Error Handling

### Error Categories

| Error Type | Code | User Message |
|-----------|------|-------------|
| File Format Error | `FILE_FORMAT_ERROR` | ❌ 仅支持 .docx 格式 |
| Pandoc Not Installed | `PANDOC_NOT_INSTALLED` | ❌ 请先安装 Pandoc |
| File Too Large | `FILE_TOO_LARGE` | ⚠️ 文件较大（>50MB），是否继续？ |
| Conversion Failed | `CONVERSION_FAILED` | ❌ 文档转换失败，请检查文件 |
| API Call Failed | `API_CALL_FAILED` | ⚠️ API 调用失败，稍后重试 |
| Invalid Parameter | `INVALID_PARAMETER` | ❌ 参数无效，请检查 |

### Error Recovery

- File format error: Prompt user to upload correct format
- Conversion failure: Ask user to check file and retry
- API failure: Retry 3 times, then ask user to try later

## Logging

### Log Files

- `session.log`: Main workflow events
- `conversion.log`: Pandoc conversions
- `translation.log`: Translation operations
- `proofreading.log`: Proofreading operations

### Log Levels

- `INFO`: Normal workflow events
- `ERROR`: Error conditions
- `WARNING`: Warning messages

### Cleanup Policy

- User can request cleanup with "清理临时文件" or "结束会话"
- Logs are retained for 24 hours after session ends

## Session Management

### Session Lifecycle

1. Initialize: Create session directories and logger
2. Process: Execute workflow steps
3. Complete: Send results and cleanup
4. Terminate: Close log files

### Session Directories

```
/tmp/openclaw-translation-workflow/<session-id>/
├── input/          # Input files
├── markdown/       # Converted files
├── json/           # Alignment and report files
├── output/         # Output files
└── logs/           # Log files
```

## Usage Examples

### Translation Workflow Example

```
用户: 启动专业文档翻译流程

AI: 欢迎进入专业文档翻译工作流！请提供以下信息：
    1️⃣ 上传 Word 文档（.docx）
    2️⃣ 目标语言（如：英语、日语、德语）
    3️⃣ 翻译要求（如：保持专业术语一致、口语化翻译）
    4️⃣ 背景说明（如：这是一份技术文档，读者是工程师）
    请先上传文档，或一次性提供所有信息。

用户: [上传 文档.docx]

AI: ✅ 文档已接收（文件名：文档.docx，大小：2.3MB）
    请提供其他信息：
    - 目标语言？
    - 翻译要求？
    - 背景说明？

用户: 目标语言：日语，翻译要求：保持专业术语一致，背景说明：这是一份医疗设备使用手册，读者是医护人员

AI: ✅ 参数已完整：
    📄 文档：文档.docx（2.3MB）
    🌐 目标语言：日语
    ✏️ 翻译要求：保持专业术语一致
    📖 背景说明：这是一份医疗设备使用手册，读者是医护人员
    
    开始翻译流程...
```

### Proofreading Workflow Example

```
用户: 启动专业文档校对流程

AI: 欢迎进入专业文档校对工作流！请提供以下信息：
    1️⃣ 原文 Word 文档（.docx）
    2️⃣ 翻译初稿文档（可上传多份，用于对比分析）
    3️⃣ 翻译要求（如：保持专业术语一致、口语化翻译）
    4️⃣ 背景说明（如：这是一份技术文档，读者是工程师）
    请先上传原文，或一次性提供所有信息。

用户: [上传 原文.docx, 初稿1.docx, 初稿2.docx]

AI: ✅ 文档已接收：
    📄 原文：原文.docx（2.3MB）
    📝 翻译初稿 1：初稿1.docx（2.1MB）
    📝 翻译初稿 2：初稿2.docx（2.0MB）
    请提供其他信息：
    - 翻译要求？
    - 背景说明？

用户: 翻译要求：保持专业术语一致，背景说明：这是一份医疗设备使用手册，读者是医护人员

AI: ✅ 参数已完整，开始校对流程...
```
