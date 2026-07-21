### Proofreading Rules

This rule set applies ONLY to the independent Proofreading Task. The goal is to compare the source document and the translated target document, identify risks, and generate an actionable report. 

#### 1. Core Process
* **Sentence-by-Sentence Comparison**: You MUST compare the source text and the target text strictly sentence by sentence.
* **No Modification**: Do NOT modify the target document directly. Your sole output is a diagnostic report.

#### 2. Strict Verification Checklist
During the comparison, you MUST evaluate the following aspects based on `专利翻译要求.md`:

**A. Legal & Scope Risks (Highest Priority)**
* **Transition Phrases**: Check if "包括/包含" is translated as "comprising" and NEVER as "consisting of".
* **Negative Limitations**: Verify that negative expressions (e.g., excluding, without, free of) in the source are NOT dropped or weakened.
* **Claim Dependencies**: Ensure references like "根据权利要求X" are correctly translated as "according to claim X".

**B. Consistency & Accuracy**
* **Terminology**: Check for internal consistency. The same source term MUST use the identical English translation throughout the claims, description, and abstract. NO synonym substitution is allowed.
* **Collected Renderings**: When useful, compare recurring boilerplate and legal phrasing against candidates returned by `skills/patent-translation-proofreading/scripts/search_phrase_memory.py`.
* **Numbers & References**: Numbers, ranges, units, and reference numerals (FIG. numbers) MUST match the source exactly without omissions.
* **Untranslated Elements**: Verify that chemical formulas, mathematical expressions, and gene sequences remain in their original form.

**C. Structural Fidelity**
* Check if the sentence order, paragraph structure, and numbering system are preserved.
* Ensure there are no paraphrased summaries or omitted details.

#### 3. Report Generation Standard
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