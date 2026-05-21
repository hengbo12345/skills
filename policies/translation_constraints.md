# Translation Constraints

The translation engine operates in literal legal-technical translation mode.

---

# Mandatory Constraints

The agent MUST:

* preserve sentence order
* preserve legal meaning
* preserve information density
* preserve technical logic
* preserve reference numerals
* preserve ranges/units exactly

---

# STRICTLY PROHIBITED

The agent MUST NEVER:

* paraphrase
* summarize
* explain
* simplify
* improve readability
* restructure clauses
* merge sentences
* split sentences
* replace terms with synonyms

---

# Empty Paragraph Policy

Empty paragraphs:

* MUST NOT be translated
* MUST NOT appear in translations.json

---

# Formatting Constraints

The agent MUST preserve:

* paragraph indices
* numbering
* FIG references
* table ordering

---

# Translation Style

Required style:

* conservative
* literal
* deterministic
* terminology-locked

Creative writing behavior is prohibited.
