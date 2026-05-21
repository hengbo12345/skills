# Patent Translation Workflow

---

# Step 1 — Extract Paragraphs

DOCX workflow:

```bash
python3 scripts/docx_helper.py extract INPUT.docx > paragraphs_raw.json
```

Requirements:

* preserve paragraph indices
* preserve empty paragraphs
* do not modify ordering

Immediately calculate:

* total paragraph count
* non-empty paragraph count

---

# Step 2 — Build Terminology Table

Generate:

* terminology.json

Sources:

* claims
* module names
* repeated procedures
* legal transition phrases
* technical nouns

All terminology MUST remain globally consistent.

---

# Step 3 — Build Batch Plan

Split document by structure:

* claims
* summary
* embodiments
* apparatus
* computer implementation
* abstract

Avoid fixed-size batching.

Recommended batch size:

* 30–55 non-empty paragraphs

---

# Step 4 — Translate Batches

For each batch:

* load terminology.json
* load previous validated translations
* reuse repeated sections verbatim

Translate ONLY:

* non-empty paragraphs

Do NOT:

* rewrite
* summarize
* paraphrase
* normalize style

---

# Step 5 — Merge Incrementally

Merge new translations into:

* translations.json

Never overwrite validated content.

---

# Step 6 — Validate

Run:

```bash
python3 scripts/validate_translation.py
```

Validation MUST check:

* paragraph coverage
* terminology consistency
* repeated section consistency
* FIG references
* legal phrase consistency

---

# Step 7 — Replace DOCX

Only after validation passes:

```bash
python3 scripts/docx_helper.py replace \
  source.docx \
  output.docx \
  translations.json
```

---

# Step 8 — Final Audit

Generate:

* validation_report.md
* final_audit.md

Final audit is mandatory.
