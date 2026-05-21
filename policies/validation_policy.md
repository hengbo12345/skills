# Validation Policy

Validation is mandatory and blocking.

---

# Required Validation Categories

The system MUST validate:

1. paragraph coverage
2. terminology consistency
3. repeated section consistency
4. claim transition consistency
5. FIG references
6. numbering consistency
7. empty paragraph handling

---

# Blocking Failures

The workflow MUST stop if:

* untranslated paragraphs exist
* terminology conflicts exist
* FIG references mismatch
* claim transitions conflict
* repeated sections diverge

---

# Quality Thresholds

Required thresholds:

* coverage = 100%
* terminology consistency = 100%
* repeated-section consistency = 100%
* legal conflicts = 0

---

# Validation Before DOCX Replace

DOCX replacement is forbidden before validation passes.
