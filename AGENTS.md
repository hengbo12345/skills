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

1. extract paragraphs
2. build terminology
3. plan batches
4. translate batches
5. validate
6. replace DOCX
7. final audit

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
