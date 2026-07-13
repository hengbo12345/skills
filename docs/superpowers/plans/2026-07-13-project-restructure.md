# Patent Translation Project Restructure Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace the duplicated, symlink-dependent workspace with one tested patent translation skill bundle, a mechanically enforced validation gate, and a deterministic cross-platform installer for Codex, Claude Code, and OpenCode.

**Architecture:** The authored product lives in `skills/patent-translation-proofreading/`; repository instructions and documentation point to it, while agent-specific installations are generated copies recorded by manifests. A small Python toolkit owns runtime state, DOCX I/O, terminology, direction-aware validation, assembly, and audit; TypeScript files only adapt those operations to OpenCode.

**Tech Stack:** Python 3.10+, `python-docx`, `pytest`, standard-library `argparse`/`dataclasses`/`hashlib`/`json`/`pathlib`/`shutil`, Bun, TypeScript, `@opencode-ai/plugin`.

## Global Constraints

- Preserve the translation workflow order: extract, terminology, batch plan, translate, validate, assemble, final audit.
- Preserve the proofreading workflow order: parse, terminology, sentence comparison, report.
- Legal accuracy outranks terminology consistency, structural fidelity, completeness, and readability in that order.
- Support Chinese-to-English and English-to-Chinese jobs; language direction is explicit and never inferred.
- Support Linux, macOS, and Windows without requiring symlink privileges.
- Keep one authored skill/rule/helper source; installed copies are generated outputs.
- `runtime/` is per-job generated state and must not be committed.
- DOCX assembly must fail unless a current hash-bound `PASS` receipt exists.
- Unsupported translatable OOXML content must block rather than disappear silently.
- The installer performs no network access; `update` and `upgrade` sync from the current checkout.
- Use English as the technical authority and maintain one concise Chinese quick start.
- Do not implement Patent IR, automatic translation, semantic batch planning, or automatic repair in this cycle.

---

## Target File Map

### Canonical Bundle

- `skills/patent-translation-proofreading/bundle.json`: bundle schema, release version, and required paths.
- `skills/patent-translation-proofreading/SKILL.md`: agent-facing workflow entrypoint.
- `skills/patent-translation-proofreading/agents/openai.yaml`: Codex presentation metadata.
- `skills/patent-translation-proofreading/references/requirements.md`: shared bidirectional legal requirements.
- `skills/patent-translation-proofreading/references/workflows.md`: the two mandatory state machines.
- `skills/patent-translation-proofreading/references/rules/*.md`: stage-specific rules.
- `skills/patent-translation-proofreading/scripts/patent_tool.py`: executable CLI entrypoint.
- `skills/patent-translation-proofreading/scripts/patent_toolkit/errors.py`: stable error and exit categories.
- `skills/patent-translation-proofreading/scripts/patent_toolkit/workspace.py`: runtime schemas, hashing, atomic writes, and stage transitions.
- `skills/patent-translation-proofreading/scripts/patent_toolkit/docx.py`: DOCX extraction, inventory, replacement, and output audit.
- `skills/patent-translation-proofreading/scripts/patent_toolkit/terminology.py`: direction-aware seed terms and candidate extraction.
- `skills/patent-translation-proofreading/scripts/patent_toolkit/validation.py`: deterministic validation and receipt creation.
- `skills/patent-translation-proofreading/opencode/tools/docx-extract.ts`: OpenCode extraction adapter.
- `skills/patent-translation-proofreading/opencode/tools/docx-replace.ts`: OpenCode validate-and-assemble adapter.

### Repository And Distribution

- `pyproject.toml`: Python dependencies, pytest configuration, and development extra.
- `package.json`: Bun scripts and OpenCode plugin development dependency.
- `tools/install.py`: manifest-aware cross-platform installer CLI.
- `templates/runtime/*`: valid empty runtime starters.
- `tests/*.py`: Python unit and integration tests.
- `tests/fixtures/`: generated DOCX and JSON fixtures kept small and deterministic.
- `tests/opencode/*.test.ts`: Bun adapter tests.
- `AGENTS.md`, `CLAUDE.md`, `README.md`, `INSTALL.md`: concise repository entrypoints.
- `docs/architecture.md`, `docs/quickstart.zh-CN.md`, `docs/roadmap/compiler-pipeline.md`: maintained documentation.

---

### Task 1: Establish Bundle Metadata And Test Harness

**Files:**
- Create: `pyproject.toml`
- Create: `package.json`
- Create: `.gitignore`
- Create: `skills/patent-translation-proofreading/bundle.json`
- Create: `skills/patent-translation-proofreading/scripts/patent_toolkit/__init__.py`
- Create: `skills/patent-translation-proofreading/scripts/patent_toolkit/errors.py`
- Move: `.codex/skills/patent-translation-proofreading/agents/openai.yaml` to `skills/patent-translation-proofreading/agents/openai.yaml`
- Move: `skills/patent-translation-proofreading/references/patent-translation-requirements.md` to `skills/patent-translation-proofreading/references/requirements.md`
- Move: `skills/patent-translation-proofreading/references/workflow.md` to `skills/patent-translation-proofreading/references/workflows.md`
- Modify: `skills/patent-translation-proofreading/SKILL.md`
- Create: `tests/test_bundle.py`

**Interfaces:**
- Produces: `PatentToolError(message: str)`, `UsageError(message: str)`, `ValidationFailure(message: str)`, and `DependencyFailure(message: str)`; each subclass exposes its class-level `exit_code`.
- Produces: bundle schema `1` with release version `0.1.0` and an exact required-path list.

- [ ] **Step 1: Write the failing bundle contract test**

```python
from json import loads
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUNDLE = ROOT / "skills" / "patent-translation-proofreading"


def test_bundle_manifest_names_every_required_component():
    manifest = loads((BUNDLE / "bundle.json").read_text(encoding="utf-8"))
    assert manifest["schema_version"] == 1
    assert manifest["version"] == "0.1.0"
    assert set(manifest["required_paths"]) == {
        "SKILL.md",
        "agents/openai.yaml",
        "references/requirements.md",
        "references/workflows.md",
        "references/rules/claims.md",
        "references/rules/proofreading.md",
        "references/rules/terminology.md",
        "references/rules/translation.md",
        "references/rules/validation.md",
        "scripts/patent_tool.py",
        "scripts/patent_toolkit/__init__.py",
        "scripts/patent_toolkit/errors.py",
        "scripts/patent_toolkit/workspace.py",
        "scripts/patent_toolkit/docx.py",
        "scripts/patent_toolkit/terminology.py",
        "scripts/patent_toolkit/validation.py",
        "opencode/tools/docx-extract.ts",
        "opencode/tools/docx-replace.ts",
    }
```

- [ ] **Step 2: Run the focused test and confirm the missing manifest failure**

Run: `python -m pytest tests/test_bundle.py -v`

Expected: FAIL because `bundle.json` does not exist.

- [ ] **Step 3: Add dependency metadata, error types, and bundle metadata**

Move the existing Codex metadata and shared reference files before writing `bundle.json`, then update `SKILL.md` references in the same change:

```bash
mkdir -p skills/patent-translation-proofreading/agents
git mv .codex/skills/patent-translation-proofreading/agents/openai.yaml skills/patent-translation-proofreading/agents/openai.yaml
git mv skills/patent-translation-proofreading/references/patent-translation-requirements.md skills/patent-translation-proofreading/references/requirements.md
git mv skills/patent-translation-proofreading/references/workflow.md skills/patent-translation-proofreading/references/workflows.md
```

Use this `pyproject.toml` contract:

```toml
[project]
name = "patent-translation-proofreading"
version = "0.1.0"
requires-python = ">=3.10"
dependencies = ["python-docx>=1.1,<2"]

[project.optional-dependencies]
dev = ["pytest>=8,<9"]

[tool.pytest.ini_options]
testpaths = ["tests"]
pythonpath = ["skills/patent-translation-proofreading/scripts", "."]
```

Use this error API:

```python
class PatentToolError(Exception):
    exit_code = 2


class UsageError(PatentToolError):
    exit_code = 2


class ValidationFailure(PatentToolError):
    exit_code = 3


class DependencyFailure(PatentToolError):
    exit_code = 4
```

Set `package.json` to private ESM with scripts `test:opencode` = `bun test tests/opencode` and `typecheck` = `bunx tsc --noEmit`; declare `@opencode-ai/plugin` and `typescript` as development dependencies. Ignore `.venv/`, Python caches, `.pytest_cache/`, `node_modules/`, and `/runtime/` in `.gitignore`.

- [ ] **Step 4: Install declared development dependencies**

Run: `python -m pip install -e '.[dev]'`

Expected: the local project and Python test dependencies install successfully.

Run: `bun install`

Expected: Bun resolves the declared development dependencies and writes its lock file.

- [ ] **Step 5: Run the test and metadata parsers**

Run: `python -m pytest tests/test_bundle.py -v`

Expected: PASS.

Run: `python -c "import json; json.load(open('skills/patent-translation-proofreading/bundle.json', encoding='utf-8'))"`

Expected: exit 0 with no output.

- [ ] **Step 6: Commit the harness**

```bash
git add -A .codex skills .gitignore pyproject.toml package.json bun.lock tests/test_bundle.py
git commit -m "build: add bundle metadata and test harness"
```

---

### Task 2: Implement Runtime Schemas And State Transitions

**Files:**
- Create: `skills/patent-translation-proofreading/scripts/patent_toolkit/workspace.py`
- Create: `templates/runtime/job.json`
- Create: `templates/runtime/paragraphs.json`
- Create: `templates/runtime/terminology.json`
- Create: `templates/runtime/translation_memory.json`
- Create: `templates/runtime/batch_plan.md`
- Create: `templates/runtime/translations.json`
- Test: `tests/test_workspace.py`

**Interfaces:**
- Produces: `sha256_file(path: Path) -> str`.
- Produces: `atomic_write_json(path: Path, value: object) -> None`.
- Produces: `init_job(runtime_dir: Path, input_path: Path, task: str, source_lang: str, target_lang: str, replace: bool = False) -> dict`.
- Produces: `load_job(runtime_dir: Path) -> dict`, `record_artifact(runtime_dir: Path, name: str, path: Path) -> dict`, and `advance_stage(runtime_dir: Path, expected: str, next_stage: str) -> dict`.

- [ ] **Step 1: Write failing tests for initialization, overwrite protection, hashing, and transitions**

```python
import json
from pathlib import Path

import pytest

from patent_toolkit.errors import UsageError
from patent_toolkit.workspace import advance_stage, init_job, load_job, record_artifact, sha256_file


def test_init_job_records_explicit_direction_and_input_hash(tmp_path: Path):
    source = tmp_path / "source.docx"
    source.write_bytes(b"source")
    job = init_job(tmp_path / "runtime", source, "translation", "zh", "en")
    assert job["stage"] == "initialized"
    assert job["source_lang"] == "zh"
    assert job["target_lang"] == "en"
    assert job["input_sha256"] == sha256_file(source)
    assert load_job(tmp_path / "runtime") == job


def test_init_job_refuses_existing_runtime(tmp_path: Path):
    source = tmp_path / "source.docx"
    source.write_bytes(b"source")
    init_job(tmp_path / "runtime", source, "translation", "zh", "en")
    with pytest.raises(UsageError, match="already exists"):
        init_job(tmp_path / "runtime", source, "translation", "zh", "en")


def test_stage_transition_requires_expected_stage(tmp_path: Path):
    source = tmp_path / "source.docx"
    source.write_bytes(b"source")
    init_job(tmp_path / "runtime", source, "translation", "zh", "en")
    with pytest.raises(UsageError, match="expected extracted"):
        advance_stage(tmp_path / "runtime", "extracted", "terminology_built")
```

- [ ] **Step 2: Run tests and verify imports fail**

Run: `python -m pytest tests/test_workspace.py -v`

Expected: FAIL because `patent_toolkit.workspace` does not exist.

- [ ] **Step 3: Implement schema validation and atomic state writes**

Define these constants exactly:

```python
LANGUAGES = {"zh", "en"}
TASKS = {"translation", "proofreading"}
TRANSLATION_STAGES = (
    "initialized",
    "extracted",
    "terminology_built",
    "batches_planned",
    "translated",
    "validated",
    "assembled",
    "audited",
)
PROOFREADING_STAGES = (
    "initialized",
    "parsed",
    "terminology_loaded",
    "compared",
    "reported",
)
```

`init_job` must resolve the input path, require an existing regular file, reject equal languages, create the runtime directory, copy the valid template artifacts, and atomically write schema version `1`, UTC timestamps, and an empty `artifacts` object. `atomic_write_json` writes UTF-8 JSON with `ensure_ascii=False`, indentation 2, a trailing newline, `fsync`, and `os.replace` from a sibling temporary file. `record_artifact` stores a runtime-relative path and SHA-256 hash. `advance_stage` rejects a mismatched current stage.

- [ ] **Step 4: Add valid, data-free runtime templates**

Use `{}` for `translations.json`; use schema version `1` plus empty `terms`/`entries` objects for terminology and memory; use `[]` for paragraphs; and include only headings/table headers in `batch_plan.md`. `job.json` is a documented example schema with empty path/hash values and is copied then replaced by `init_job`.

- [ ] **Step 5: Run runtime tests**

Run: `python -m pytest tests/test_workspace.py -v`

Expected: PASS.

- [ ] **Step 6: Commit runtime state management**

```bash
git add skills/patent-translation-proofreading/scripts/patent_toolkit/workspace.py templates/runtime tests/test_workspace.py
git commit -m "feat: add deterministic runtime state"
```

---

### Task 3: Make DOCX Extraction And Replacement Deterministic

**Files:**
- Create: `skills/patent-translation-proofreading/scripts/patent_toolkit/docx.py`
- Create: `tests/fixture_factory.py`
- Create: `tests/test_docx.py`

**Interfaces:**
- Produces: frozen dataclasses `Segment(index: int, location: str, text: str, source_text_sha256: str)`, `InventoryIssue(code: str, part: str, detail: str, blocking: bool)`, and `ExtractionResult(segments: tuple[Segment, ...], issues: tuple[InventoryIssue, ...])`.
- Produces: `extract_docx(path: Path) -> ExtractionResult`.
- Produces: `replace_docx(input_path: Path, output_path: Path, translations: dict[str, str], expected_input_sha256: str) -> None`.
- Produces: `audit_docx(output_path: Path, source_segments: list[dict], translations: dict[str, str]) -> list[str]`.

- [ ] **Step 1: Generate focused DOCX fixtures in tests**

Implement fixture helpers that create: body paragraphs; a table containing a nested table; a paragraph with two runs; a paragraph containing a hyperlink XML element; and a paragraph without a run. Add separate ZIP-level fixtures containing header text, footer text, `w:txbxContent`, `w:ins`, and `w:del`.

- [ ] **Step 2: Write failing extraction and inventory tests**

```python
def test_extract_visits_nested_table_paragraphs_once(tmp_path):
    path = build_nested_table_docx(tmp_path / "nested.docx")
    result = extract_docx(path)
    texts = [segment.text for segment in result.segments]
    assert texts.count("nested cell") == 1
    assert texts == ["body", "outer cell", "nested cell", "after table"]


def test_extract_blocks_text_in_unsupported_story_parts(tmp_path):
    path = build_header_text_docx(tmp_path / "header.docx")
    result = extract_docx(path)
    assert [(issue.code, issue.blocking) for issue in result.issues] == [
        ("unsupported-header-text", True)
    ]
```

- [ ] **Step 3: Run extraction tests and verify failure**

Run: `python -m pytest tests/test_docx.py -k 'extract' -v`

Expected: FAIL because the DOCX module is missing.

- [ ] **Step 4: Implement direct-child block traversal and OOXML inventory**

Traverse only direct `w:body` children. Recurse through direct `w:tr`/`w:tc` children for each table, and recurse into nested direct `w:tbl` children; never use a descendant-wide row/cell loop. Build stable locations such as `document/p[0]`, `document/tbl[0]/tr[0]/tc[0]/p[0]`. Hash each original text with SHA-256.

Open the DOCX as ZIP for inventory. Add blocking issues when text exists in `word/header*.xml`, `word/footer*.xml`, `word/footnotes.xml`, or `word/endnotes.xml`, or when the main document contains text boxes, inserted/deleted tracked text, simple fields, or instruction text. Sort issues by `(part, code, detail)`.

- [ ] **Step 5: Write failing replacement and audit tests**

```python
def test_replace_clears_all_stale_text_nodes(tmp_path):
    source = build_multi_run_hyperlink_docx(tmp_path / "source.docx")
    extracted = extract_docx(source)
    output = tmp_path / "output.docx"
    replace_docx(source, output, {"0": "translated once"}, sha256_file(source))
    result = extract_docx(output)
    assert result.segments[0].text == "translated once"
    assert "old" not in result.segments[0].text


def test_replace_rejects_changed_input(tmp_path):
    source = build_basic_docx(tmp_path / "source.docx", ["source"])
    old_hash = sha256_file(source)
    source.write_bytes(source.read_bytes() + b"changed")
    with pytest.raises(UsageError, match="input hash changed"):
        replace_docx(source, tmp_path / "out.docx", {"0": "target"}, old_hash)
```

- [ ] **Step 6: Implement replacement and audit**

For each translated paragraph, collect all descendant `w:t` nodes, write the complete target into the first node, set `xml:space="preserve"`, and clear every remaining node. If no `w:t` exists, create a direct `w:r/w:t`. Reject an existing output path, equal resolved input/output paths, a changed input hash, invalid keys, and nonstring or blank target values. Save to a sibling temporary DOCX and publish with `os.replace`.

`audit_docx` re-extracts output, compares segment count/order, compares translated indices to exact target strings, and compares untranslated indices to original source strings. Return a sorted list of diagnostic strings; return an empty list on success.

- [ ] **Step 7: Run DOCX tests**

Run: `python -m pytest tests/test_docx.py -v`

Expected: PASS.

- [ ] **Step 8: Commit deterministic DOCX handling**

```bash
git add skills/patent-translation-proofreading/scripts/patent_toolkit/docx.py tests/fixture_factory.py tests/test_docx.py
git commit -m "feat: harden DOCX extraction and replacement"
```

---

### Task 4: Build Direction-Aware Terminology

**Files:**
- Create: `skills/patent-translation-proofreading/scripts/patent_toolkit/terminology.py`
- Test: `tests/test_terminology.py`

**Interfaces:**
- Produces: `build_terminology(paragraphs: list[dict], source_lang: str, target_lang: str) -> dict`.
- Terminology schema: `{"schema_version": 1, "source_lang": "zh", "target_lang": "en", "terms": {source: {"target": str, "status": "locked|approved|unresolved", "category": str}}}`.

- [ ] **Step 1: Write failing bidirectional and unresolved-term tests**

```python
def test_zh_en_seeds_distinct_claim_transitions():
    data = build_terminology([{"index": 0, "text": "包括；由这些部件组成"}], "zh", "en")
    assert data["terms"]["包括"]["target"] == "comprising"
    assert data["terms"]["由这些部件组成"]["status"] == "unresolved"


def test_en_zh_seeds_closed_transition():
    data = build_terminology([{"index": 0, "text": "consisting of A and B"}], "en", "zh")
    assert data["terms"]["consisting of"]["target"] == "由……组成"
    assert data["terms"]["consisting of"]["status"] == "locked"


def test_generated_module_name_is_not_fake_translated():
    data = build_terminology([{"index": 0, "text": "数据处理模块数据处理模块"}], "zh", "en")
    term = data["terms"]["数据处理模块"]
    assert term == {"target": "", "status": "unresolved", "category": "module"}
```

- [ ] **Step 2: Run tests and verify failure**

Run: `python -m pytest tests/test_terminology.py -v`

Expected: FAIL because the terminology module is missing.

- [ ] **Step 3: Implement exact legal seeds and conservative candidates**

Lock only unambiguous mappings, including the three transition types, claim dependency phrases, `wherein`, `whereby`, `configured to`, and figure labels. Add candidates only when present in source. Mark extracted module names and repeated technical candidates unresolved with an empty target. Never generate an English target by appending `module` to untranslated Chinese.

Validate input segment shape, supported directions, and deterministic source ordering. Sort `terms` by source string before returning.

- [ ] **Step 4: Run terminology tests**

Run: `python -m pytest tests/test_terminology.py -v`

Expected: PASS.

- [ ] **Step 5: Commit terminology support**

```bash
git add skills/patent-translation-proofreading/scripts/patent_toolkit/terminology.py tests/test_terminology.py
git commit -m "feat: add bidirectional terminology builder"
```

---

### Task 5: Implement Source-Aware Validation Receipts

**Files:**
- Create: `skills/patent-translation-proofreading/scripts/patent_toolkit/validation.py`
- Test: `tests/test_validation.py`

**Interfaces:**
- Produces: frozen `Issue(code: str, segment: int | None, message: str)` and `ValidationResult(status: str, failures: tuple[Issue, ...], warnings: tuple[Issue, ...])`.
- Produces: `validate_translation(paragraphs: list[dict], translations: dict, terminology: dict, memory: dict, source_lang: str, target_lang: str) -> ValidationResult`.
- Produces: `write_validation_receipt(runtime_dir: Path, result: ValidationResult, artifact_paths: dict[str, Path]) -> dict`.
- Produces: `require_current_pass(runtime_dir: Path, artifact_paths: dict[str, Path]) -> dict`.

- [ ] **Step 1: Write failing coverage, terminology, repeat, and legal-transition tests**

Define the complete test-data helpers before the assertions:

```python
def empty_terms(source_lang, target_lang):
    return {"schema_version": 1, "source_lang": source_lang,
            "target_lang": target_lang, "terms": {}}


def locked_terms(source_lang, target_lang, mappings):
    return {"schema_version": 1, "source_lang": source_lang,
            "target_lang": target_lang,
            "terms": {source: {"target": target, "status": "locked",
                                "category": "claim-transition"}
                      for source, target in mappings.items()}}


def empty_memory():
    return {"schema_version": 1, "entries": {}}
def test_coverage_rejects_missing_extra_and_blank_entries():
    result = validate_translation(
        paragraphs=[{"index": 0, "text": "A"}, {"index": 1, "text": "B"}],
        translations={"0": "", "2": "extra"},
        terminology=empty_terms("en", "zh"),
        memory=empty_memory(),
        source_lang="en",
        target_lang="zh",
    )
    assert {issue.code for issue in result.failures} == {
        "blank-translation", "extra-index", "missing-index"
    }


def test_closed_transition_is_required_not_globally_forbidden():
    result = validate_translation(
        paragraphs=[{"index": 0, "text": "a device consisting of A and B"}],
        translations={"0": "一种由A和B组成的装置"},
        terminology=locked_terms("en", "zh", {"consisting of": "由……组成"}),
        memory=empty_memory(),
        source_lang="en",
        target_lang="zh",
    )
    assert result.status == "PASS"
```

Also cover: unresolved present terminology; absent terminology not required; identical repeated sources with divergent targets; validated memory mismatch; number/range/unit mismatch; figure mismatch; and claim dependency mismatch in both directions.

- [ ] **Step 2: Run tests and verify failure**

Run: `python -m pytest tests/test_validation.py -v`

Expected: FAIL because the validation module is missing.

- [ ] **Step 3: Implement deterministic checks**

Implement independent check functions returning `list[Issue]`:

```python
check_coverage(paragraphs, translations)
check_terminology(paragraphs, translations, terminology)
check_repeated_sections(paragraphs, translations)
check_translation_memory(paragraphs, translations, memory)
check_numbers_units_figures(paragraphs, translations)
check_claim_language(paragraphs, translations, source_lang, target_lang)
```

Normalize whitespace only for repeated-source grouping; require exact normalized target equality. Apply terminology only to segments containing the source term. Treat present `unresolved` terms as failures. Entries categorized as `claim-transition` are validated by `check_claim_language` because canonical Chinese display forms such as `1&&�` are patterns, not literal target substrings. Extract ordered numeric/range/unit/figure tokens from each source/target segment and compare token classes. Legal checks must be triggered by source patterns and verify the corresponding target pattern; they must not require phrases absent from the source.

- [ ] **Step 4: Implement receipt creation and staleness rejection**

The receipt schema is:

```json
{
  "schema_version": 1,
  "status": "PASS",
  "artifacts": {
    "input": {"path": "...", "sha256": "..."},
    "paragraphs": {"path": "...", "sha256": "..."},
    "terminology": {"path": "...", "sha256": "..."},
    "translation_memory": {"path": "...", "sha256": "..."},
    "translations": {"path": "...", "sha256": "..."}
  },
  "failures": [],
  "warnings": []
}
```

`write_validation_receipt` writes `validation.json` and `validation-report.md` atomically. `require_current_pass` rejects missing/non-PASS receipts, missing artifacts, path differences, and hash differences with `ValidationFailure`.

- [ ] **Step 5: Run validation tests**

Run: `python -m pytest tests/test_validation.py -v`

Expected: PASS.

- [ ] **Step 6: Commit validation**

```bash
git add skills/patent-translation-proofreading/scripts/patent_toolkit/validation.py tests/test_validation.py
git commit -m "feat: enforce source-aware validation receipts"
```

---

### Task 6: Wire The State-Machine CLI And End-To-End Gate

**Files:**
- Create: `skills/patent-translation-proofreading/scripts/patent_tool.py`
- Create: `tests/test_cli.py`

**Interfaces:**
- Consumes: Tasks 2-5 public functions.
- Produces: `main(argv: list[str] | None = None) -> int` and subcommands `init`, `extract`, `terminology`, `mark`, `validate`, `assemble`, `audit`.

- [ ] **Step 1: Write failing CLI workflow tests**

```python
def test_assemble_refuses_missing_validation_receipt(tmp_path):
    source = build_basic_docx(tmp_path / "source.docx", ["包括A"])
    runtime = tmp_path / "runtime"
    assert main(["init", "--runtime", str(runtime), "--input", str(source),
                 "--task", "translation", "--source-lang", "zh", "--target-lang", "en"]) == 0
    assert main(["extract", "--runtime", str(runtime)]) == 0
    assert main(["terminology", "--runtime", str(runtime)]) == 0
    atomic_write_json(runtime / "translations.json", {"0": "comprising A"})
    assert main(["assemble", "--runtime", str(runtime),
                 "--output", str(tmp_path / "out.docx")]) == 3
    assert not (tmp_path / "out.docx").exists()
```

Add a full successful test that advances manual stages with `mark --stage batches_planned` and `mark --stage translated`, validates, assembles, audits, and ends at `audited`.

- [ ] **Step 2: Run CLI tests and verify failure**

Run: `python -m pytest tests/test_cli.py -v`

Expected: FAIL because `patent_tool.py` is missing.

- [ ] **Step 3: Implement argparse commands and stable exits**

`init` requires task, input, runtime, source language, and target language. `extract` blocks when inventory has blocking issues and writes `paragraphs.json`. `terminology` writes the direction-aware schema. Add `mark --stage` only for the agent-produced boundaries `batches_planned`, `translated`, `terminology_loaded`, `compared`, and `reported`, and enforce the immediately preceding stage.

`validate` loads all runtime artifacts, writes a receipt/report, and advances only on PASS. `assemble` calls `require_current_pass` before `replace_docx`. `audit` returns exit 3 when any diagnostic exists. Catch `PatentToolError`, print one `ERROR: ...` line to stderr, and return its stable exit code; unexpected exceptions print a traceback only with `--debug` and otherwise return 4.

- [ ] **Step 4: Run CLI and complete Python tests**

Run: `python -m pytest tests/test_cli.py -v`

Expected: PASS.

Run: `python -m pytest -q`

Expected: all current tests pass.

- [ ] **Step 5: Commit CLI orchestration**

```bash
git add skills/patent-translation-proofreading/scripts/patent_tool.py tests/test_cli.py
git commit -m "feat: enforce translation workflow in CLI"
```

---

### Task 7: Replace OpenCode Adapters With Installed-Bundle Tools

**Files:**
- Modify: `skills/patent-translation-proofreading/opencode/tools/docx-extract.ts`
- Modify: `skills/patent-translation-proofreading/opencode/tools/docx-replace.ts`
- Create: `tests/opencode/docx-tools.test.ts`
- Create: `tsconfig.json`

**Interfaces:**
- Extraction args: `{ inputDocx: string, runtimeDir: string, sourceLang: "zh" | "en", targetLang: "zh" | "en" }`.
- Replacement args: `{ outputDocx: string, runtimeDir: string, translationsJson: string }` where `translationsJson` is either a JSON object string or a `.json` file path.
- Tools resolve the project helper at `<context.worktree>/.agents/skills/patent-translation-proofreading/scripts/patent_tool.py`, falling back to `<home>/.agents/skills/patent-translation-proofreading/scripts/patent_tool.py` for a user-scope install.\n- Produces: `resolvePatentTool(worktree: string) -> Promise<string>`.

- [ ] **Step 1: Write failing Bun tests for path and inline JSON inputs**

Mock `Bun.$`, `Bun.write`, and filesystem existence checks. Verify extraction prefers `context.worktree/.agents/skills/.../patent_tool.py`, falls back to `os.homedir()/.agents/skills/.../patent_tool.py`, and fails clearly when neither exists. Verify extraction invokes `init` then `extract` with quoted path arguments. Verify replacement reads a `.json` path when supplied, parses inline JSON when supplied, rejects arrays/nonobject JSON, writes `runtime/translations.json`, runs `mark --stage translated`, `validate`, `assemble`, and never invokes assemble after a nonzero validation result.

- [ ] **Step 2: Run Bun tests and verify current adapter failure**

Run: `bun test tests/opencode`

Expected: FAIL because the current tool treats inline JSON as a filename and resolves the Python helper through the consuming workspace.

- [ ] **Step 3: Implement adapters around the canonical CLI**

Create `resolvePatentTool(context)` in each adapter or one importable helper colocated with the tools. It checks the project `.agents` path first and the user-home `.agents` path second with `Bun.file(path).exists()`, then raises an actionable error listing both checked paths. Validate runtime-relative paths with `path.resolve`, parse translations with `JSON.parse`, require a plain object of nonblank strings, and write canonical indented JSON. Use Bun's tagged command template for arguments; do not construct shell command strings.

The replacement tool must validate before assembly and propagate stderr/exit failures as tool errors. Its success return includes only the resolved output path and audit status.

- [ ] **Step 4: Run Bun verification**

Run: `bun test tests/opencode`

Expected: PASS.

Run: `bunx tsc --noEmit`

Expected: PASS.

- [ ] **Step 5: Commit OpenCode adapters**

```bash
git add package.json tsconfig.json skills/patent-translation-proofreading/opencode/tools tests/opencode
git commit -m "fix: make OpenCode DOCX tools self-contained"
```

---

### Task 8: Implement Manifest-Aware Install, Update, And Uninstall

**Files:**
- Create: `tools/__init__.py`
- Create: `tools/install.py`
- Create: `tests/test_installer.py`

**Interfaces:**
- Produces: `InstallTarget(agent: str, scope: str, skill_dir: Path, tools_dir: Path | None)`.
- Produces: `resolve_targets(agents: set[str], scope: str, project: Path, home: Path, xdg_config_home: Path | None) -> tuple[InstallTarget, ...]`.
- Produces: `install_bundle(source_bundle: Path, targets: tuple[InstallTarget, ...], dry_run: bool = False) -> dict`.\n- Produces: `update_bundle(source_bundle: Path, targets: tuple[InstallTarget, ...], backup_and_replace: bool = False, dry_run: bool = False) -> dict`.\n- Produces: `check_bundle(source_bundle: Path, targets: tuple[InstallTarget, ...]) -> dict`.\n- Produces: `uninstall_bundle(targets: tuple[InstallTarget, ...], dry_run: bool = False) -> dict`.
- Installer manifest filename: `.patent-translation-proofreading.install.json` inside each installed skill directory; OpenCode tool ownership is also listed in that manifest.

- [ ] **Step 1: Write failing project/user destination tests**

```python
def test_resolve_all_project_targets_shares_agents_skill(tmp_path):
    targets = resolve_targets({"codex", "claude", "opencode"}, "project", tmp_path, tmp_path / "home", None)
    by_agent = {target.agent: target for target in targets}
    assert by_agent["codex"].skill_dir == tmp_path / ".agents/skills/patent-translation-proofreading"
    assert by_agent["opencode"].skill_dir == by_agent["codex"].skill_dir
    assert by_agent["claude"].skill_dir == tmp_path / ".claude/skills/patent-translation-proofreading"
    assert by_agent["opencode"].tools_dir == tmp_path / ".opencode/tools"
```

Add user-scope assertions for `~/.agents/skills`, `~/.claude/skills`, and `${XDG_CONFIG_HOME:-~/.config}/opencode/tools`.

- [ ] **Step 2: Run destination tests and verify failure**

Run: `python -m pytest tests/test_installer.py -k resolve -v`

Expected: FAIL because the installer module does not exist.

- [ ] **Step 3: Implement target resolution, source validation, and dry-run plans**

Validate `bundle.json`, required paths, skill name, scope, and agent names. Deduplicate the shared Codex/OpenCode skill destination. Every mutating action produces a sorted plan first. The CLI supports `--agent codex|claude|opencode|all`, `--scope project|user`, `--project`, `--home` for tests/advanced use, and `--dry-run`.

- [ ] **Step 4: Write failing lifecycle and modification-safety tests**

Cover fresh install, identical install refusal/no-op classification, update after source change, `upgrade` alias, modified installed file conflict, `--backup-and-replace`, failed staged validation leaving the old bundle intact, check states, and uninstall preserving a modified file.

- [ ] **Step 5: Implement staged copy and manifest ownership**

Manifest fields are schema version, bundle version, source root, agent set, scope, installation timestamp, and sorted `{relative_path: sha256}` maps for skill and OpenCode tool files. Stage into a sibling temporary directory, validate all hashes and metadata, move the prior owned directory to a temporary backup, publish with `os.replace`, then remove the backup. Restore the backup on any publish failure.

`update` compares recorded installed hashes before reading new source hashes. On modifications it fails unless `--backup-and-replace` is present; that option copies modified files to a timestamped sibling backup directory. `upgrade` calls the same function. No code path opens a URL, invokes Git, or runs a package manager.

`uninstall` removes only files whose current hash matches the manifest. It preserves and reports modified files and never removes shared parent directories.

- [ ] **Step 6: Run installer lifecycle tests**

Run: `python -m pytest tests/test_installer.py -v`

Expected: PASS.

- [ ] **Step 7: Commit installer lifecycle**

```bash
git add tools tests/test_installer.py
git commit -m "feat: add manifest-aware cross-agent installer"
```

---

### Task 9: Add Check And Doctor Compatibility Diagnostics

**Files:**
- Modify: `tools/install.py`
- Create: `tests/test_doctor.py`

**Interfaces:**
- Produces: status values `current`, `stale`, `modified`, `incomplete`, `incompatible`, and `absent`.
- Produces: `doctor_installation(agents: set[str], scope: str, project: Path, home: Path, xdg_config_home: Path | None) -> list[Diagnostic]` with frozen `Diagnostic(code: str, severity: str, message: str, remediation: str)`.

- [ ] **Step 1: Write failing check/doctor tests**

```python
def test_doctor_reports_opencode_duplicate_discovery(tmp_path, monkeypatch):
    source_bundle = ROOT / "skills/patent-translation-proofreading"
    agents = {"codex", "claude", "opencode"}
    targets = resolve_targets(agents, "project", tmp_path, tmp_path / "home", None)
    install_bundle(source_bundle, targets)
    monkeypatch.delenv("OPENCODE_DISABLE_CLAUDE_CODE_SKILLS", raising=False)
    diagnostics = doctor_installation(
        agents, "project", tmp_path, tmp_path / "home", None
    )
    issue = next(item for item in diagnostics if item.code == "opencode-duplicate-skill")
    assert issue.severity == "error"
    assert "OPENCODE_DISABLE_CLAUDE_CODE_SKILLS=1" in issue.remediation
```

Also test missing `python-docx`, missing optional agent binaries as `skip/info`, invalid skill frontmatter, stale bundle version, missing tool file, and OpenCode helper path resolution.

- [ ] **Step 2: Run diagnostics tests and verify failure**

Run: `python -m pytest tests/test_doctor.py -v`

Expected: FAIL because doctor diagnostics are not implemented.

- [ ] **Step 3: Implement deterministic classifications and diagnostics**

`check` uses manifest/source/installed hashes to return exactly one status. `doctor` checks Python version, importability of `docx`, bundle schema, required paths, install manifests, tool helper paths, duplicate OpenCode discovery, and `shutil.which` for agent CLIs. Missing Codex/Claude/OpenCode binaries are informational skipped checks, not successes. Output text sorts errors, warnings, and information by code and ends with counts.

- [ ] **Step 4: Run installer and diagnostics tests**

Run: `python -m pytest tests/test_installer.py tests/test_doctor.py -v`

Expected: PASS.

- [ ] **Step 5: Commit compatibility diagnostics**

```bash
git add tools/install.py tests/test_doctor.py
git commit -m "feat: add installer check and doctor actions"
```

---

### Task 10: Consolidate Instructions, Rules, Templates, And Documentation

**Files:**
- Modify: `AGENTS.md`
- Replace: `CLAUDE.md`
- Replace: `README.md`
- Replace: `INSTALL.md`
- Modify: `skills/patent-translation-proofreading/SKILL.md`
- Modify: `skills/patent-translation-proofreading/references/requirements.md`
- Modify: `skills/patent-translation-proofreading/references/workflows.md`
- Modify: `skills/patent-translation-proofreading/references/rules/claims.md`
- Modify: `skills/patent-translation-proofreading/references/rules/proofreading.md`
- Modify: `skills/patent-translation-proofreading/references/rules/terminology.md`
- Modify: `skills/patent-translation-proofreading/references/rules/translation.md`
- Modify: `skills/patent-translation-proofreading/references/rules/validation.md`
- Create: `docs/architecture.md`
- Create: `docs/quickstart.zh-CN.md`
- Create: `docs/roadmap/compiler-pipeline.md`
- Create: `tests/test_repository_layout.py`
- Delete: `.codex/skills/patent-translation-proofreading/SKILL.md`
- Delete: `.codex/skills/patent-translation-proofreading/references`
- Delete: `.codex/skills/patent-translation-proofreading/scripts`
- Delete: `.claude/skills/patent-translation-proofreading/SKILL.md`
- Delete: `.claude/skills/patent-translation-proofreading/references`
- Delete: `.claude/skills/patent-translation-proofreading/scripts`
- Delete: `.opencode/tools`
- Delete: `rules/claims.md`
- Delete: `rules/proofreading.md`
- Delete: `rules/terminology.md`
- Delete: `rules/translation.md`
- Delete: `rules/validation.md`
- Delete: `scripts/build_terminology.py`
- Delete: `scripts/docx_helper.py`
- Delete: `scripts/validate_translation.py`
- Delete: `scripts/docx-helper-guide.md`
- Delete: `scripts/docx-helper-guide.en.md`
- Delete: `runtime/batch_plan.md`
- Delete: `runtime/terminology.json`
- Delete: `runtime/translation_memory.json`
- Delete: `runtime/translations.json`
- Delete: `专利翻译要求.md`
- Delete: `docs/patent-translation-workflow.md`
- Delete: `promote.md`

**Interfaces:**
- Consumes: all completed CLI and installer commands.
- Produces: one instruction authority and one canonical reference tree.

- [ ] **Step 1: Write failing repository-layout checks before deleting copies**

Define the Git helper used by every repository assertion:

```python
import subprocess


def git_lines(*args):
    result = subprocess.run(["git", *args], cwd=ROOT, check=True,
                            text=True, capture_output=True)
    return result.stdout.splitlines()
def test_no_generated_or_legacy_adapter_paths_are_tracked():
    tracked = set(git_lines("ls-files"))
    assert not any(path.startswith(".codex/skills/") for path in tracked)
    assert not any(path.startswith(".claude/skills/") for path in tracked)
    assert ".opencode/tools" not in tracked
    assert not any(path.startswith("runtime/") for path in tracked)


def test_claude_imports_agents_without_redefining_workflow():
    text = (ROOT / "CLAUDE.md").read_text(encoding="utf-8")
    assert text.strip() == "@AGENTS.md"
```

Add checks that no authored Python/rule files have duplicate SHA-256 hashes, every Markdown relative link resolves, and every `bundle.json` required path exists. Scan active entrypoints (`README.md`, `INSTALL.md`, `AGENTS.md`, `CLAUDE.md`, `skills/`, and `docs/architecture.md`/`docs/quickstart.zh-CN.md`) for stale absolute paths, obsolete Codex skill directories, the nonexistent Go helper reference, or unsupported full-format-preservation claims; exclude historical design, plan, and roadmap records from this assertion.

- [ ] **Step 2: Run layout tests and capture expected failures**

Run: `python -m pytest tests/test_repository_layout.py -v`

Expected: FAIL on current symlinks, tracked runtime examples, duplicate rules/helpers, and stale documentation.

- [ ] **Step 3: Rewrite the instruction authority and canonical skill references**

Keep `AGENTS.md` under 200 lines. It must state priorities, both exact workflow orders, dynamic reference loading using `skills/patent-translation-proofreading/references/...`, validation/assembly prohibition, repeated-section reuse, batching threshold, runtime artifact names, and verification commands. Set `CLAUDE.md` to exactly `@AGENTS.md` plus a trailing newline.

Update `SKILL.md` to use only canonical relative paths, explicit direction inputs, CLI commands, proofreading non-modification, and validation receipt requirements. Consolidate English requirements and five stage rules; remove the global ban on legally required closed transitions.

- [ ] **Step 4: Rewrite user documentation and preserve only the roadmap value**

`README.md` contains overview, prerequisites, a six-command local quick start, workflow table, install link, architecture link, Chinese guide link, and roadmap link. `INSTALL.md` documents dependency installation and every installer action, including `git pull` then `update`, `upgrade` alias semantics, dry run, backup-and-replace, OpenCode duplicate resolution, and uninstall safety.

`docs/architecture.md` documents ownership, runtime schemas, receipt hashes, supported DOCX surface, exit codes, and platform destinations. `docs/quickstart.zh-CN.md` is concise and points to English authority. Move the compiler essay into `docs/roadmap/compiler-pipeline.md` with a first-paragraph notice that it is unimplemented future work.

- [ ] **Step 5: Remove tracked duplicates and stale artifacts**

Use `git rm` only for the exact legacy paths listed in this task. Confirm `runtime/` contains no untracked user work before removal; if it does, move that user data outside the repository deletion set and report it. Do not remove any path not listed or any modified external installation.

- [ ] **Step 6: Run layout and complete tests**

Run: `python -m pytest tests/test_repository_layout.py -v`

Expected: PASS.

Run: `python -m pytest -q`

Expected: all Python tests pass.

Run: `bun test tests/opencode && bunx tsc --noEmit`

Expected: all Bun tests and type checking pass.

- [ ] **Step 7: Commit canonical repository migration**

```bash
git add -A
git commit -m "refactor: consolidate patent translation workspace"
```

---

### Task 11: Run Bidirectional End-To-End And Installation Verification

**Files:**
- Create: `tests/test_end_to_end.py`
- Create: `tests/test_install_integration.py`
- Modify only if failures prove a defect: files introduced in Tasks 1-10

**Interfaces:**
- Verifies the complete contracts without adding a new production interface.

- [ ] **Step 1: Add Chinese-to-English and English-to-Chinese end-to-end tests**

Create two small DOCX jobs. Each test must call the real CLI entrypoint through init, extract, terminology, manual stage marks, translation artifact write, validation, assembly, and audit. Assert a `PASS` receipt, exact output text, stage `audited`, and source file byte hash unchanged. Include open and closed claim transitions across the two directions.

- [ ] **Step 2: Add installed-copy integration tests**

Install all agents into a temporary project. Run the installed Python CLI from `.agents/skills/...`, assert the Claude copy has the same canonical source hashes, assert OpenCode tools point to the installed `.agents` helper, run `check`, modify canonical test source, run `update`, assert new hashes, then run `uninstall` and assert only manifest-owned files disappear.

- [ ] **Step 3: Run the new tests and fix only proven integration defects**

Run: `python -m pytest tests/test_end_to_end.py tests/test_install_integration.py -v`

Expected: PASS. If a failure occurs, add a focused regression assertion to the failing test before changing production code.

- [ ] **Step 4: Run the full verification matrix**

Run: `python -m pytest -q`

Expected: all Python tests pass.

Run: `bun test tests/opencode`

Expected: all Bun tests pass.

Run: `bunx tsc --noEmit`

Expected: exit 0.

Run: `python tools/install.py doctor --agent all --scope project --project /tmp/patent-install-smoke --dry-run`

Expected: dependency and bundle checks pass; unavailable agent CLIs are explicitly reported as skipped; the OpenCode duplicate-discovery remediation is reported when the environment variable is absent.

Run: `git diff --check`

Expected: exit 0 with no output.

Run: `git status --short`

Expected: only the implementation-plan file may remain uncommitted; no runtime, cache, generated adapter, or test output appears.

- [ ] **Step 5: Commit final integration coverage**

```bash
git add tests/test_end_to_end.py tests/test_install_integration.py
git commit -m "test: verify bidirectional workflow and installs"
```

---

## Final Review Checklist

- [ ] Map every acceptance criterion in the design spec to a passing automated test.
- [ ] Confirm no test treats a missing optional agent CLI as a pass.
- [ ] Confirm `assemble` cannot be called through Python or OpenCode without a current receipt.
- [ ] Confirm `consisting of` passes only when required by the source and fails when substituted for an open transition.
- [ ] Confirm unresolved present terminology blocks both directions.
- [ ] Confirm nested table and hyperlink fixtures contain no duplicated or stale output text.
- [ ] Confirm project and user installer destinations match current official conventions.
- [ ] Confirm `update` and `upgrade` are local-only aliases and preserve modified installed files.
- [ ] Confirm OpenCode duplicate discovery has an explicit diagnostic and remediation.
- [ ] Confirm the repository contains one authored skill/rule/helper source.
- [ ] Confirm English docs are authoritative and the Chinese quick start contains no competing rules.
