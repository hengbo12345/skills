# Execution State Machine

**CRITICAL**: You must execute these stages in order. Do not skip stages.

## Workflow A: Translation Task

1. **Extract paragraphs** (generates initial semantic slice map).
   ```bash
   python3 <skill>/scripts/docx_helper.py extract input.docx > runtime/paragraphs_raw.json
   ```
2. **Review and verify semantic slices**. Cross-check against the standard patent structure list. Manually repair misplaced or missing slice boundaries in the JSON output before proceeding.
3. **Build terminology**.
   ```bash
   python3 <skill>/scripts/build_terminology.py [--direction zh2en|en2zh]
   ```
4. **Plan batches** based on the validated slice map.
5. **Translate batches**.
6. **Validate**.
   ```bash
   python3 <skill>/scripts/validate_translation.py [--direction zh2en|en2zh]
   ```
7. **Replace DOCX**. (For advanced DOCX features, see `references/docx-helper-guide.en.md`).
   ```bash
   python3 <skill>/scripts/docx_helper.py replace input.docx output.docx runtime/translations.json
   ```
8. **Final audit**.

### Translation Execution Policies
- **Batching**: Only translate non-empty paragraphs. Preserve paragraph index keys as strings in `runtime/translations.json`. If non-empty paragraphs exceed 120, batching is mandatory. Batches must follow document structure, and claims must not be split in a way that obscures dependency or transition language.
- **Repeated Sections**: Before translating each batch, check `runtime/translation_memory.json`. Repeated sections MUST reuse existing validated translations verbatim. Retranslation is prohibited. Priority: 1. translation memory, 2. terminology, 3. source text.

---

## Workflow B: Proofreading Task

Execute stages in order. Do not modify the target document.

1. **Parse files** (extract paragraphs to generate initial semantic slice map).
2. **Review and verify semantic slices** for both source and target documents. Cross-check against the standard patent structure list (Title, Field, Background, Summary, Detailed Description, Claims, Abstract). Manually repair misplaced or missing slice boundaries.
3. **Load terminology** if available.
4. **Compare sentence by sentence**, evaluating target against source, strictly using the verified semantic slices to ensure correct structural alignment.
5. **Generate a Markdown proofreading report**.

To automate steps 1, 2, 4, and 5 and avoid common false positives, use the bundled helper:
```bash
python3 <skill>/scripts/generate_proofread_report.py <orig.docx> <trans.docx> <term.json> <report.md> [--direction zh2en|en2zh]
```

Save reports as `docs/YYYY-MM-DD-ID-Proofread.md` when working in a repository.
