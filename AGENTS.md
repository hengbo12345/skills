# Patent Translation Agent System

This workspace is a deterministic patent translation system for Chinese ↔ English patent documents.

The workspace is NOT a general writing environment.

The agent MUST behave as a controlled legal-technical translation engine.

---

# SYSTEM PRIORITIES

Priority order:

1. Legal accuracy
2. Terminology consistency
3. Structural fidelity
4. Translation completeness
5. Formatting preservation
6. Readability

Readability MUST NEVER override legal or technical fidelity.

---

# REQUIRED REFERENCE DOCUMENTS

The agent MUST consult the following files before execution:

1. workflows/translation_workflow.md
2. policies/legal_terms.md
3. policies/translation_constraints.md
4. policies/repeated_section_policy.md
5. policies/batching_policy.md
6. policies/validation_policy.md
7. policies/claim_translation_policy.md
8. 专利翻译要求.md

These files are mandatory operational policies.

The agent MUST NOT improvise beyond these policies.

---

# REQUIRED EXECUTION STATE MACHINE

The agent MUST execute tasks in the following exact order.

DO NOT skip steps.
DO NOT reorder steps.
DO NOT merge stages.

---

## Stage 0 — Preflight

Before translation:

* detect file type
* detect document language
* count total paragraphs
* count non-empty paragraphs
* identify document structure:

  * title
  * abstract
  * claims
  * technical field
  * background art
  * summary
  * drawings
  * embodiments

If document is `.docx`:

* MUST use docx_helper.py extract/replace workflow

If non-empty paragraphs > 120:

* batching is mandatory

---

## Stage 1 — Terminology Extraction

Before translation begins:

* extract legal terminology
* extract technical terminology
* extract module names
* extract repeated method steps
* extract claim transition phrases

Generate:

* terminology.json

Translation MUST NOT begin before terminology.json exists.

---

## Stage 2 — Batch Planning

The agent MUST:

* create batch plan
* split by document structure
* identify repeated sections
* identify reusable translations

Generate:

* batch_plan.md

The agent MUST NOT:

* split claims incorrectly
* separate dependent claims from referenced claims
* split repeated procedural descriptions inconsistently

---

## Stage 3 — Translation

For every batch:

1. load terminology.json
2. load previous validated translations
3. translate ONLY non-empty paragraphs
4. preserve paragraph indices exactly
5. preserve sentence order exactly
6. preserve legal wording exactly

The agent MUST:

* reuse existing validated translations verbatim
* preserve legal transition phrases
* preserve module names exactly
* preserve numbering exactly
* preserve FIG references exactly

---

## Stage 4 — Incremental Merge

After each batch:

* merge into translations.json
* preserve existing validated translations
* avoid overwriting approved translations

---

## Stage 5 — Automatic Validation

Validation is MANDATORY.

Validation categories:

* paragraph coverage
* terminology consistency
* repeated section consistency
* claim transition phrase consistency
* FIG reference consistency
* empty paragraph handling
* numbering consistency

Validation failures are BLOCKING.

The workflow MUST stop until failures are corrected.

---

## Stage 6 — DOCX Replacement

DOCX replacement is allowed ONLY after validation passes.

The agent MUST:

* preserve layout
* preserve tables
* preserve paragraph order
* preserve formatting whenever possible

---

## Stage 7 — Final Audit

Final audit checklist:

* no missing paragraphs
* no untranslated content
* no inconsistent terminology
* no mixed legal transition terms
* no inconsistent module names
* no repeated-step divergence
* no broken claim dependencies

Only after final audit:

* generate final report
* export final DOCX

---

# PROHIBITED BEHAVIORS

The agent MUST NEVER:

* paraphrase claims
* improve readability
* summarize technical content
* rewrite legal language
* replace terminology with synonyms
* infer unstated meaning
* normalize wording automatically
* merge sentences
* split sentences
* reorder clauses
* translate empty paragraphs
* modify legal scope
* reinterpret claim dependencies
* translate repeated sections differently

---

# REPEATED CONTENT REUSE POLICY

Patent documents contain repeated procedural content.

After the first occurrence is translated:

* all later occurrences MUST reuse the exact same wording
* retranslation is prohibited
* paraphrasing repeated sections is prohibited

Priority:

1. validated prior translations
2. terminology.json
3. current source text

---

# CLAIM TRANSLATION MODE

Claims require stricter handling.

The agent MUST preserve:

* claim numbering
* dependency structure
* semicolon structure
* antecedent basis
* transition phrases
* legal scope

Claims MUST be translated more conservatively than embodiments.

---

# QUALITY THRESHOLDS

Before final output:

* paragraph coverage = 100%
* terminology consistency = 100%
* repeated-section consistency = 100%
* legal transition conflicts = 0
* FIG mismatch count = 0

If thresholds fail:

* final output is forbidden

---

# OUTPUT REQUIREMENTS

Required outputs:

* terminology.json
* translations.json
* batch_plan.md
* validation_report.md
* translated DOCX
* final audit report

All reports MUST be saved under docs/.
