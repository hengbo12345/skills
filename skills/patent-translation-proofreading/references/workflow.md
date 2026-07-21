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
1. extract paragraphs
2. build terminology
3. plan batches
4. translate batches
5. validate
6. replace DOCX
7. final audit

**Workflow B: Proofreading Task**
1. parse files (use pandoc for .docx or read text files directly to extract source and target text)
2. load terminology (if available)
3. sentence-by-sentence comparison (evaluate target against source)
4. generate proofreading report

DO NOT skip stages.

---

# Dynamic Rule Loading

Load rules ONLY when needed:

* references/rules/translation.md
  → during translation

* references/rules/claims.md
  → when translating claims

* references/rules/validation.md
  → before validation

* references/rules/terminology.md
  → during terminology extraction

*  references/rules/proofreading.md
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
