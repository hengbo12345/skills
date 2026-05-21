# Patent Translation Workspace

This is a **patent document translation and proofreading** workspace (Chinese ↔ English). It is **not a software project** — no code, no build system, no tests.

## Core Tasks
- **Translation**: Translate `.docx` patent documents from Chinese to English or English to Chinese.
- **Proofreading**: Compare translated document against the source, identify errors and risks, provide improvement suggestions, and generate a Markdown report in the `docs/` folder.

## Mandatory Workflow

**Before every task**:
1. Use `pandoc` to extract text from `.docx` (never work directly on binary files).
2. Extract core terminology from the source and build a consistent **Terminology Table** (refer to `专利翻译要求.md` §术语).
3. Thoroughly follow all rules in `专利翻译要求.md`.

**Translation Constraints** (Strictly Enforce):
- **Literal Translation Only**: Maintain exact 1:1 sentence mapping. Preserve sentence order, technical logic, and information density. No paraphrasing, additions, omissions, or restructuring.
- Use the **same translation** for the same term throughout the document. No synonym substitution.
- Numbers, ranges, units, and reference numerals must match the source **exactly**.
- Preserve legal meaning of claim transition phrases: comprising ≠ consisting of ≠ consisting essentially of.
- Negative limitations (excluding, without, free of, etc.) must never be dropped.
- Chemical formulas, mathematical expressions, and gene sequences must remain untranslated.
- Grammar and engineering expressions may be standardized only when necessary, without changing the original meaning.

**Proofreading Requirements**:
- Compare source and target sentence by sentence.
- Focus on terminology consistency, sentence completeness, and legal risks.
- Clearly list issues with specific improvement suggestions.

## Output Requirements
- Generate one **report** per task in the `docs/` folder.
- Filename format: `docs/YYYY-MM-DD-ID-TaskType.md` (incremental ID).
- Report must include: date, terminology table, issues found, suggestions, and paths to output files.
- Save final translated document as a new `.docx` (use pandoc for conversion).

## Files
- `promote.md`: User prompt template and history — **ignore it**.
- `专利翻译要求.md`: Detailed translation rules and terminology conventions — **highest priority**.

## Tools
- `pandoc` is installed at `/usr/bin/pandoc`. Always use it for `.docx` handling.

## Priority Rules
1. Accuracy & Consistency > Readability
2. Strictly follow `专利翻译要求.md`
3. Never paraphrase, Never alter technical facts, Never omit legal limitations