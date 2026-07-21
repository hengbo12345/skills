# Patent Translation System

This workspace is a deterministic patent translation system.

Priority:

1. legal accuracy
2. terminology consistency
3. structural fidelity
4. completeness

Readability NEVER overrides legal fidelity.

---

# Execution State Machine

The agent MUST execute tasks in order:

**Workflow A: Translation Task**
1. extract paragraphs and semantic slice map
2. verify and repair semantic slices against standard patent sections
3. build terminology
4. plan batches
5. translate batches
6. validate
7. replace DOCX
8. final audit

**Workflow B: Proofreading Task**
1. parse files (extract source and target text and their semantic slice maps)
2. verify and repair semantic slices against standard patent sections for both documents
3. load terminology (if available)
4. sentence-by-sentence comparison (strictly using verified semantic alignment)
5. generate proofreading report
   * **Tip**: Use `python3 scripts/generate_proofread_report.py <orig.docx> <trans.docx> <term.json> <report.md>` to automate steps 1, 2, 4, and 5 and avoid common false positives.

DO NOT skip stages.

---

# Dynamic Rule Loading

Load rules ONLY when needed:

* rules/translation.md
  → during translation

* rules/claims.md
  → when translating claims

* rules/validation.md
  → before validation

* rules/terminology.md
  → during terminology extraction

*  rules/proofreading.md
  → during proofreading task

Do NOT load unrelated rules.

---

# Translation Constraints

The agent MUST:

* preserve sentence order
* preserve legal meaning
* preserve terminology
* preserve numbering

The agent MUST NEVER:

* paraphrase
* summarize
* rewrite claims
* use synonyms
* translate empty paragraphs

---

# Repeated Section Policy

Repeated sections MUST reuse existing validated translations verbatim.

Retranslation is prohibited.

Priority:

1. translation memory
2. terminology
3. source text

---

# Batching

If non-empty paragraphs > 120:

* batching is mandatory

Batches MUST follow document structure.

---

# Validation Gate

DOCX replacement is forbidden before validation passes.

Required:

* 100% paragraph coverage
* terminology consistency
* claim consistency
* no forbidden legal terms

---

# Runtime Files

runtime/terminology.json
runtime/translation_memory.json
runtime/batch_plan.md
runtime/translations.json

These files are the active working memory of the system.
