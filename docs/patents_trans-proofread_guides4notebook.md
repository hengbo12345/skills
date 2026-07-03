# Patent Translation & Proofreading System Guide

This consolidated document combines the high-level system guidelines from [AGENTS.md](file:///home/work/code/patents/AGENTS.md) and all specific rule sets from the `rules/` directory: [claims.md](file:///home/work/code/patents/rules/claims.md), [proofreading.md](file:///home/work/code/patents/rules/proofreading.md), [terminology.md](file:///home/work/code/patents/rules/terminology.md), [translation.md](file:///home/work/code/patents/rules/translation.md), and [validation.md](file:///home/work/code/patents/rules/validation.md).

---

## Part 1: System Overview & Execution State Machine (AGENTS.md)

### 1.1 Priority & Foundations
This workspace is a deterministic patent translation system.
Priority:
1. Legal accuracy
2. Terminology consistency
3. Structural fidelity
4. Completeness

**Readability NEVER overrides legal fidelity.**

### 1.2 Execution State Machine
The agent MUST execute tasks in order:

#### Workflow A: Translation Task
1. Extract paragraphs
2. Build terminology
3. Plan batches
4. Translate batches
5. Validate
6. Replace DOCX
7. Final audit

#### Workflow B: Proofreading Task
1. Parse files (use pandoc for .docx or read text files directly to extract source and target text)
2. Load terminology (if available)
3. Sentence-by-sentence comparison (evaluate target against source)
4. Generate proofreading report

*DO NOT skip stages.*

### 1.3 Dynamic Rule Loading
Historically, rules were loaded only when needed:
* `rules/translation.md` → during translation
* `rules/claims.md` → when translating claims
* `rules/validation.md` → before validation
* `rules/terminology.md` → during terminology extraction
* `rules/proofreading.md` → during proofreading task

*In this unified guide, all rules are consolidated below.*

### 1.4 Translation Constraints
The agent MUST:
* Preserve sentence order
* Preserve legal meaning
* Preserve terminology
* Preserve numbering

The agent MUST NEVER:
* Paraphrase
* Summarize
* Rewrite claims
* Use synonyms
* Translate empty paragraphs

### 1.5 Repeated Section Policy
Repeated sections MUST reuse existing validated translations verbatim.
Retranslation is prohibited.

Priority:
1. Translation memory
2. Terminology
3. Source text

### 1.6 Batching
If non-empty paragraphs > 120:
* Batching is mandatory
Batches MUST follow document structure.

### 1.7 Validation Gate
DOCX replacement is forbidden before validation passes.
Required:
* 100% paragraph coverage
* Terminology consistency
* Claim consistency
* No forbidden legal terms

### 1.8 Runtime Files
* `runtime/terminology.json`
* `runtime/translation_memory.json`
* `runtime/batch_plan.md`
* `runtime/translations.json`

These files are the active working memory of the system.

---

## Part 2: Translation Rules (translation.md)

Literal legal-technical translation only.

### 2.1 Preservations
Preserve:
* Sentence order
* Legal meaning
* Technical meaning
* Numbering
* Reference numerals

### 2.2 Prohibited Actions (Never)
* Paraphrase
* Summarize
* Simplify
* Split sentences
* Merge sentences
* Improve readability

### 2.3 Empty Paragraphs
* Do not translate
* Do not include in `translations.json`

---

## Part 3: Claim Translation Rules (claims.md)

Claims require stricter handling.

### 3.1 Preservations
Preserve:
* Claim structure
* Dependency structure
* Semicolon structure
* Transition phrases
* Legal scope

### 3.2 Required Mappings

| Chinese | Required English |
| ------- | ----------------------------------- |
| 所述 | the |
| 其特征在于 | characterized in that |
| 包括 | comprising |
| 包含 | comprising |
| 其中 | wherein |
| 由此 | whereby |
| 多个 | a plurality of |
| 被配置为 | configured to |
| 根据权利要求 | according to claim |
| 权利要求 | claim |
| 说明书 | description |
| 摘要 | abstract |
| 技术领域 | technical field |
| 背景技术 | background art |
| 发明内容 | summary of the invention |
| 附图说明 | brief description of drawings |
| 具体实施方式 | detailed description of embodiments |

### 3.3 Strictly Prohibited
* Replacing "comprising" with "consisting of"
* Replacing legal transition phrases with stylistic variants
* Simplifying claim language
* Legal paraphrasing

**Legal consistency overrides readability.**

---

## Part 4: Terminology Rules (terminology.md)

* Use `terminology.json` as the single terminology authority.
* The same source term MUST always map to the same translation.
* Never replace terminology with synonyms.

### 4.1 Terminology Priority
1. Locked terminology
2. Validated translations
3. Source context

---

## Part 5: Validation Rules (validation.md)

### 5.1 Required Checks
* Paragraph coverage
* Terminology consistency
* Repeated section consistency
* Claim transition consistency
* FIG references

*Validation failure blocks final output.*

### 5.2 Required Thresholds
* Coverage = 100%
* Legal conflicts = 0

---

## Part 6: Proofreading Rules (proofreading.md)

This rule set applies ONLY to the independent Proofreading Task. The goal is to compare the source document and the translated target document, identify risks, and generate an actionable report.

### 6.1 Core Process
* **Sentence-by-Sentence Comparison**: You MUST compare the source text and the target text strictly sentence by sentence.
* **No Modification**: Do NOT modify the target document directly. Your sole output is a diagnostic report.

### 6.2 Strict Verification Checklist
During the comparison, you MUST evaluate the following aspects based on `专利翻译要求.md`:

#### A. Legal & Scope Risks (Highest Priority)
* **Transition Phrases**: Check if "包括/包含" is translated as "comprising" and NEVER as "consisting of".
* **Negative Limitations**: Verify that negative expressions (e.g., excluding, without, free of) in the source are NOT dropped or weakened.
* **Claim Dependencies**: Ensure references like "根据权利要求X" are correctly translated as "according to claim X".

#### B. Consistency & Accuracy
* **Terminology**: Check for internal consistency. The same source term MUST use the identical English translation throughout the claims, description, and abstract. NO synonym substitution is allowed.
* **Numbers & References**: Numbers, ranges, units, and reference numerals (FIG. numbers) MUST match the source exactly without omissions.
* **Untranslated Elements**: Verify that chemical formulas, mathematical expressions, and gene sequences remain in their original form.

#### C. Structural Fidelity
* Check if the sentence order, paragraph structure, and numbering system are preserved.
* Ensure there are no paraphrased summaries or omitted details.

### 6.3 Report Generation Standard
You MUST generate a Markdown report documenting your findings. The report MUST be saved as `docs/YYYY-MM-DD-ID-Proofread.md` and contain the following sections:

1. **Meta Information**: Date, Task Type (Proofreading), Source File Path, Target File Path.
2. **Terminology Analyzed**: A brief table of key terminology evaluated during the check.
3. **Issues Found & Suggestions**: A clear, itemized list of all errors or risks. For each issue, you MUST provide:
   * Location (e.g., Claim number or Paragraph index)
   * Source Sentence
   * Current Translated Sentence
   * Issue Description (e.g., "Terminology inconsistency", "Missing reference numeral")
   * Recommended Correction
4. **Summary**: A brief conclusion on the overall legal fidelity of the translation.
