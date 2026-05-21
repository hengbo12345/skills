# Patent Translation Workspace

This is a **patent document translation and proofreading** workspace (Chinese ↔ English). It is **not a software project** — no code, no build system, no tests.

## Core Tasks
- **Translation**: Translate patent documents (primarily `.docx`) from Chinese to English or English to Chinese.
- **Proofreading**: Compare the translated document against the source document, identify errors, risks, and provide improvement suggestions. Generate a Markdown report in the `docs/` folder.

## Mandatory Workflow (Strictly Follow)

**Before every task**:
1. Identify the file type of the document to be processed.
2. If the file is `.docx`, use the dedicated DOCX tools (see Tools section below).
3. Extract core terminology and build a **Terminology Table** (refer to `专利翻译要求.md` §术语).
4. Thoroughly follow all rules in `专利翻译要求.md`.

## Translation Constraints (Strictly Enforce)
- **Literal Translation Only**: Maintain exact 1:1 sentence mapping. Preserve original sentence order, technical logic, and information density. No paraphrasing, additions, omissions, or restructuring.
- Use the **same translation** for the same term throughout the entire document. No synonym substitution.
- Numbers, ranges, units, and reference numerals must match the source **exactly**.
- Preserve legal meaning of claim transition phrases: comprising ≠ consisting of ≠ consisting essentially of.
- Negative limitations (excluding, without, free of, etc.) must never be dropped.
- Chemical formulas, mathematical expressions, and gene sequences must remain untranslated.
- Grammar and engineering expressions may be standardized only when necessary, without changing the original meaning.

## Proofreading Requirements
- Compare source and target text sentence by sentence.
- Focus on: terminology consistency, sentence order, completeness, and legal risks.
- Clearly list all issues with specific improvement suggestions.

## DOCX Processing Tools (Recommended when applicable)

Use the following specialized tools when handling `.docx` files to preserve original formatting:

- **`docx-extract`**: Extracts all paragraphs from a `.docx` file in order, returning a JSON array with `index` and `text`.
- **`docx-replace`**: Writes translated text back into the original `.docx` while **preserving fonts, styles, tables, and layout**.

**Recommended DOCX Workflow**:
1. `docx-extract` → get paragraphs with indices
2. Translate only non-empty paragraphs
3. Build `translations.json` (`{"0": "Translated text", "1": "..."}`)
4. `docx-replace` → generate new formatted `.docx`
5. Save final report in `docs/`

For non-`.docx` files (e.g. `.pdf`, `.txt`, `.md`), use standard text extraction methods and manual formatting.

## Output Requirements
- Generate one **report** per task in the `docs/` folder.
- Filename format: `docs/YYYY-MM-DD-ID-TaskType.md` (incremental ID).
- Report must include: date, task type, terminology table, issues found, suggestions, and paths to output files.
- For `.docx` translation: also provide the path to the new formatted output document.

## Files Reference
- `promote.md`: User prompt template and history — **ignore it**.
- `专利翻译要求.md`: Detailed translation rules and terminology conventions — **highest priority**.

## Tools
- `pandoc`: Available at `/usr/bin/pandoc` for general document conversion.
- `docx-extract` and `docx-replace`: Custom tools for format-preserving DOCX operations (see above).

## Priority Rules
1. Accuracy & Consistency > Readability
2. Strictly follow `专利翻译要求.md`
3. Never paraphrase, Never alter technical facts, Never omit legal limitations
4. Preserve original document formatting whenever possible (especially for `.docx`)