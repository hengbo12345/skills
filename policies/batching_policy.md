# Batching Policy

Large patent documents MUST be translated in batches.

---

# Mandatory Batching Conditions

Batching is REQUIRED if:

* non-empty paragraphs > 120
* document exceeds model context stability
* claims contain repeated implementations

---

# Batch Strategy

Batches MUST follow document structure.

Recommended sections:

* claims
* technical field
* background art
* summary
* embodiments
* apparatus
* abstract

---

# STRICTLY PROHIBITED

The agent MUST NEVER:

* split dependent claims incorrectly
* split repeated procedural groups
* use arbitrary fixed paragraph counts

---

# Recommended Batch Size

Recommended:

* 30–55 non-empty paragraphs

Avoid:

* oversized batches
* cross-structure fragmentation
