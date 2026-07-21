---
name: patent-translation-proofreading
description: Deterministic Chinese-English patent translation and proofreading workflow for DOCX or text patent documents. Use when an AI agent must translate patent specifications, abstracts, or claims; preserve DOCX structure; build terminology; validate legal consistency; or proofread a target patent translation against its source.
---

# Patent Translation Proofreading

Use this skill as a controlled patent translation/proofreading pipeline. Legal accuracy, terminology consistency, structural fidelity, and completeness override readability.

## First Steps

1. Identify the task type before doing substantive work:
   - Translation: produce a translated patent document or `translations.json`.
   - Proofreading: compare source and target and produce a diagnostic report only.
2. Load `references/patent-translation-requirements.md` for every translation or proofreading task.
3. Load dynamic rules only at the stage where they apply:
   - `references/rules/terminology.md` during terminology extraction.
   - `references/rules/translation.md` during translation.
   - `references/rules/claims.md` when claims are present.
   - `references/rules/validation.md` immediately before validation.
   - `references/rules/proofreading.md` during proofreading.
4. For collected boilerplate and preferred renderings, do not load phrase-memory files directly. Search them with:

   ```bash
   python3 <skill>/scripts/search_phrase_memory.py "<source phrase>" --limit 5
   ```

   Use only returned term mappings, phrase templates, and context rules. Apply them after source verification; do not paste entire boilerplate paragraphs into context.
5. Use the runtime files as active working memory when present:
   - `runtime/terminology.json`
   - `runtime/translation_memory.json`
   - `runtime/batch_plan.md`
   - `runtime/translations.json`

## Translation Workflow

Execute stages in order. Do not skip stages.

1. Extract paragraphs (generates initial semantic slice map).
2. Review and verify semantic slices. Cross-check against the standard patent structure list. Manually repair misplaced or missing slice boundaries in the JSON output before proceeding.
3. Build terminology.
4. Plan batches based on the validated slice map.
5. Translate batches.
6. Validate.
7. Replace DOCX.
8. Final audit.

For DOCX extraction and replacement, use the bundled helper:

```bash
python3 <skill>/scripts/docx_helper.py extract input.docx > runtime/paragraphs_raw.json
python3 <skill>/scripts/docx_helper.py replace input.docx output.docx runtime/translations.json
```

For terminology extraction and translation validation (steps 3 and 6), use the bundled helpers:

```bash
python3 <skill>/scripts/build_terminology.py [--direction zh2en|en2zh]
python3 <skill>/scripts/validate_translation.py [--direction zh2en|en2zh]
```
Note: These scripts automatically read and write from the `runtime/` directory.

Only translate non-empty paragraphs. Preserve paragraph index keys as strings in `runtime/translations.json`.

If non-empty paragraphs exceed 120, batching is mandatory. Batches must follow document structure, and claims must not be split in a way that obscures dependency or transition language.

Before translating each batch, check `runtime/translation_memory.json`. Repeated sections must reuse existing validated translations verbatim. Retranslation is prohibited.

## Proofreading Workflow

Execute stages in order. Do not modify the target document.

1. Parse files (extract paragraphs to generate initial semantic slice map).
2. Review and verify semantic slices for both source and target documents. Cross-check against the standard patent structure list (Title, Field, Background, Summary, Detailed Description, Claims, Abstract). Manually repair misplaced or missing slice boundaries.
3. Load terminology if available.
4. Compare sentence by sentence, evaluating target against source, strictly using the verified semantic slices to ensure correct structural alignment.
5. Generate a Markdown proofreading report.

   To automate steps 1, 2, 4, and 5 and avoid common false positives:

   ```bash
   python3 <skill>/scripts/generate_proofread_report.py <orig.docx> <trans.docx> <term.json> <report.md> [--direction zh2en|en2zh]
   ```

Save reports as `docs/YYYY-MM-DD-ID-Proofread.md` when working in a repository.

## Validation Gate

DOCX replacement is forbidden until validation passes.

Required checks:

- 100% paragraph coverage for non-empty source paragraphs.
- Terminology consistency against `runtime/terminology.json`.
- Claim transition consistency, especially comprising / consisting of / consisting essentially of.
- Repeated section consistency against translation memory.
- FIG references, numbers, ranges, units, formulas, and reference numerals preserved.
- No forbidden legal-term substitutions.

If validation fails, repair the translations and validate again before assembly.

## Output Discipline

Never paraphrase, summarize, rewrite claims, use synonyms for locked terminology, translate empty paragraphs, change numbering, or reorder sentences.

When claims are involved, preserve dependency structure, semicolon structure, transition phrases, and legal scope exactly.
