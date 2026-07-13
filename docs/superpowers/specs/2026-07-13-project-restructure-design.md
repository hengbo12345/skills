# Patent Translation Project Restructure Design

Date: 2026-07-13

## Summary

Restructure the repository around one canonical patent translation and proofreading skill. Preserve the existing mandatory workflows while removing authored duplication, enforcing validation before DOCX assembly, adding direction-aware checks, and providing deterministic cross-platform installation for Codex, Claude Code, and OpenCode.

This cycle is a foundation cleanup. It does not implement the Patent IR, structural compiler, automatic repair engine, or LLM translation executor described in the current roadmap.

## Priorities

The existing priority order remains mandatory:

1. Legal accuracy
2. Terminology consistency
3. Structural fidelity
4. Completeness

Readability never overrides legal fidelity.

## Goals

- Keep one authored source for the skill, rules, helpers, and agent metadata.
- Make the repository directly usable as a patent workspace.
- Install the same workflow into other workspaces at project or user scope.
- Support Linux, macOS, and Windows without requiring symlink privileges.
- Support Chinese-to-English and English-to-Chinese translation and proofreading.
- Enforce the validation gate mechanically before DOCX assembly.
- Make DOCX limitations observable instead of silently omitting content.
- Add automated tests for the Python helpers, OpenCode adapters, installer, and complete workflow.
- Use English as the technical authority and retain a concise Chinese quick start.

## Non-Goals

- No Patent AST or IR.
- No automatic semantic batch planner.
- No embedded LLM client or model selection.
- No automatic translation or proofreading engine.
- No automatic repair of legal language.
- No remote updater. Repository updates remain explicit Git operations.
- No promise to preserve unsupported OOXML content or all intra-paragraph formatting.

## Current-State Findings

### Authored Duplication

The following root files are byte-identical to files in `skills/patent-translation-proofreading/`:

- `AGENTS.md` and `references/workflow.md`
- `专利翻译要求.md` and `references/patent-translation-requirements.md`
- Every file under `rules/` and `references/rules/`
- `scripts/docx_helper.py`, `scripts/build_terminology.py`, and `scripts/validate_translation.py` and their skill copies
- `scripts/docx-helper-guide.en.md` and the skill reference copy

The `.claude/skills/`, `.codex/skills/`, and `.opencode/tools` trees are symlink adapters. They avoid some content duplication on Unix but are not a cross-platform installation design.

### Conflicting Or Stale Guidance

- `CLAUDE.md` assigns highest priority to a separate requirements file instead of sharing the `AGENTS.md` authority chain.
- The long project-specific workflow describes five stages, while the mandatory workflow has seven.
- The root README is a future compiler-pipeline essay rather than a current project entry point.
- Helper guides mention a nonexistent Go backend and claim fuller formatting preservation than the implementation provides.
- Installation instructions use `.codex/skills`, while current Codex documentation uses `.agents/skills` for repository and user skills.
- OpenCode now discovers Agent Skills directly, but its custom tools still depend on workspace-level `scripts/` links.

### Runtime And Implementation Defects

- Tracked `runtime/translations.json` contains empty translations prohibited by the rules.
- Tracked runtime files contain example job data rather than valid reusable templates.
- The OpenCode replacement tool accepts an inline-JSON argument in its schema but passes it to Python as a filename.
- The OpenCode tools locate helpers through the consuming workspace instead of the installed skill bundle.
- Validation requires three English claim phrases even when they do not occur in the source or the target language is Chinese.
- Validation globally forbids `consisting of`, although it is required when the source uses a closed transition.
- Terminology validation counts an empty target as present, while terminology generation creates empty targets.
- Coverage can be misreported when extra indices are present.
- DOCX traversal can mishandle nested structures and silently ignores text-bearing OOXML parts outside its supported surface.
- There is no test suite or dependency manifest.

## Architecture And Ownership

The canonical distributable bundle remains:

```text
skills/patent-translation-proofreading/
  SKILL.md
  bundle.json
  agents/
    openai.yaml
  references/
    requirements.md
    workflows.md
    rules/
  scripts/
    patent_tool.py
    patent_toolkit/
      docx.py
      terminology.py
      validation.py
      workspace.py
  opencode/
    tools/
```

The repository structure becomes:

```text
AGENTS.md
CLAUDE.md
README.md
INSTALL.md
pyproject.toml
package.json
skills/patent-translation-proofreading/
templates/runtime/
tools/install.py
docs/
  architecture.md
  quickstart.zh-CN.md
  roadmap/compiler-pipeline.md
tests/
  fixtures/
```

### Instruction Authority

1. `AGENTS.md` defines repository-wide priorities, mandatory state-machine order, gates, and ownership.
2. `SKILL.md` defines how an agent executes translation or proofreading work.
3. Stage-specific references define requirements used only at the applicable stage.
4. Platform adapters contain no legal rules and no alternative workflows.

`CLAUDE.md` imports `AGENTS.md` with `@AGENTS.md` and contains only genuinely Claude-specific notes, if any. OpenCode and Codex read `AGENTS.md` directly.

### Source Versus Installed Output

Only the canonical bundle is authored. Agent-specific installed copies and manifests are generated output. They are not committed to this repository and are never edited as sources.

Root copies under `rules/` and `scripts/` are removed after unique content is consolidated into the bundle. The Codex `agents/openai.yaml` file moves into the canonical skill. OpenCode adapters resolve the helper relative to the installed skill rather than the consuming workspace.

`bundle.json` is the installer authority for the bundle schema version and release version. It also identifies required bundle paths. Content hashes remain installer-generated so the manifest can distinguish a new build of the same declared version from an unchanged installation.

The clone remains usable as a workspace after its Python dependencies are installed: agents follow `AGENTS.md`/`CLAUDE.md` and run the CLI from the canonical bundle. Running the project-scope installer is required only for native skill discovery and OpenCode custom-tool registration.

## Dependencies

- Python 3.10 or newer
- `python-docx`, declared in `pyproject.toml`
- `pytest` and related test-only dependencies in the development extra
- Bun for OpenCode adapter tests and OpenCode custom-tool execution
- `@opencode-ai/plugin`, declared in `package.json` for local type checking and tests; OpenCode supplies it in its runtime
- `pandoc` remains optional and is used only when proofreading conversion requires it

Lock files are committed when produced by the selected package managers. Dependency installation instructions are explicit and do not run implicitly from the cross-agent installer.

## Mandatory Workflows

### Translation

The existing order is unchanged:

1. Extract paragraphs.
2. Build terminology.
3. Plan batches.
4. Translate batches.
5. Validate.
6. Replace DOCX.
7. Perform the final audit.

### Proofreading

The existing order is unchanged:

1. Parse source and target files.
2. Load terminology when available.
3. Compare sentence by sentence.
4. Generate a proofreading report without modifying the target.

Batch planning, translation, legal judgment, and sentence-level proofreading remain agent responsibilities. Deterministic tooling creates, validates, and assembles artifacts around those actions.

## Runtime Contract

`runtime/` is generated per-job state and is ignored by Git. Valid starters live in `templates/runtime/`.

```text
runtime/
  job.json
  paragraphs.json
  terminology.json
  translation_memory.json
  batch_plan.md
  translations.json
  validation.json
  validation-report.md
```

`job.json` records:

- Schema version
- Task type
- Explicit source and target languages
- Input path and SHA-256 hash
- Current workflow stage
- Artifact paths and hashes
- Creation and update timestamps

Language direction is required input and is never inferred. Runtime writers use temporary files plus atomic replacement. Initialization refuses to overwrite an existing job unless the user explicitly chooses resume or replacement.

## CLI Contract

One bundled CLI exposes deterministic operations:

```text
patent_tool.py init
patent_tool.py extract
patent_tool.py terminology
patent_tool.py validate
patent_tool.py assemble
patent_tool.py audit
```

Each command validates its inputs and the expected current state. Stable exit categories distinguish success, invalid input or state, validation failure, and dependency or I/O failure. Normal failures produce concise diagnostics; tracebacks require an explicit verbose/debug option.

## Validation Gate

Validation is source-aware and direction-aware.

Required checks:

- Every non-empty source segment has exactly one non-empty string translation.
- Translation keys are canonical numeric indices within the extracted range.
- Empty, extra, duplicate, malformed, or out-of-range entries fail.
- Only terminology present in a source segment is required in its target segment.
- Blank or unresolved terminology is a blocking error.
- Repeated normalized source segments use identical validated translations.
- Validated translation-memory matches are reused verbatim.
- Numbers, ranges, units, figure references, formulas, and reference numerals are compared per segment.
- Claim dependencies and transition phrases are checked only where their source concepts occur.
- Legal transitions use direction-specific mappings. `comprising`, `consisting of`, and `consisting essentially of` are not interchangeable, but none is globally forbidden when required by the source.
- Claim consistency checks compare corresponding claim text and repeated claim-derived sections.

A pass writes `validation.json` containing the result and hashes of the input document, extracted segments, terminology, translation memory, and translations. It is a validation receipt, not a cryptographic signature.

`assemble` refuses to run unless the receipt is `PASS` and every recorded hash is current. Any artifact edit invalidates the receipt and requires validation again.

## DOCX Handling And Final Audit

The helper must:

- Traverse body paragraphs and nested table paragraphs exactly once in deterministic order.
- Preserve paragraph and table structure.
- Handle single-run, multi-run, hyperlink-contained, and no-run paragraphs without retaining stale text.
- Record enough source identity to reject assembly against a changed input document.
- Avoid overwriting the input document by default.

The helper inventories headers, footers, text boxes, tracked changes, fields, footnotes/endnotes, and other text-bearing OOXML parts. Content outside the supported replacement surface produces a blocking diagnostic when it may require translation. Documentation states the supported surface and formatting limitations precisely.

After assembly, `audit` re-extracts the output and verifies:

- Segment count and order
- Expected translated text
- Unchanged skipped or empty segments
- Input/output path separation
- No stale validation receipt

## Installer Design

The installer is standard-library Python and supports:

```text
install
update
upgrade
check
doctor
uninstall
```

`upgrade` is an alias of `update`. Both synchronize from the current checkout and perform no network access. The documented repository upgrade is `git pull` followed by installer `update`.

### Scopes And Destinations

The installer supports project and user scope:

- Codex: `.agents/skills/` or `~/.agents/skills/`
- Claude Code: `.claude/skills/` or `~/.claude/skills/`
- OpenCode skill: reuse the `.agents/skills/` copy
- OpenCode tools: `.opencode/tools/` or `~/.config/opencode/tools/`

OpenCode discovers both `.agents/skills` and `.claude/skills`. For combined Codex, Claude Code, and OpenCode installations, `doctor` detects duplicate discovery. The supported resolution is to use the `.agents` copy in OpenCode and launch OpenCode with `OPENCODE_DISABLE_CLAUDE_CODE_SKILLS=1`. The installer does not create a third `.opencode/skills` copy.

### Manifest And Ownership

Each installation records:

- Installer schema version
- Source bundle version
- Source checkout identity when available
- Agent and scope
- Destination paths
- File hashes
- Installation timestamp

The installer only replaces or removes files owned by its manifest. Existing unowned destinations are conflicts, not overwrite targets.

### Install

`install` validates the source bundle and destination, displays the plan, creates a staged copy, validates hashes and metadata, then publishes the bundle atomically. Existing unowned files stop installation.

### Update And Upgrade

`update`:

1. Loads and validates the installed manifest.
2. Compares installed files with their recorded hashes.
3. Compares the current checkout bundle with the installed version.
4. Returns a no-op result when identical.
5. Stops with a conflict report when installed files were modified.
6. With an explicit backup-and-replace option, preserves modified files before continuing.
7. Stages and validates the new bundle.
8. Atomically publishes it and writes the new manifest.

A failed stage or verification leaves the prior installation intact.

### Check And Doctor

`check` classifies an installation as current, stale, modified, incomplete, incompatible, or absent. `doctor` additionally checks dependencies, native directory conventions, duplicate skill discovery, OpenCode tool-to-helper resolution, manifest consistency, and optional agent CLI availability.

### Uninstall

`uninstall` removes only unchanged, manifest-owned files. Modified files are preserved and reported. Empty owned directories may be removed; shared parent directories are retained.

## Documentation Plan

- Rewrite `README.md` as a concise English overview, quick start, workflow summary, and documentation index.
- Keep `INSTALL.md` focused on project/user install, update, check, doctor, and uninstall actions.
- Add `docs/architecture.md` for component and runtime contracts.
- Add `docs/quickstart.zh-CN.md` as the concise Chinese user guide.
- Move the current README compiler essay to `docs/roadmap/compiler-pipeline.md` and label it non-active future work.
- Consolidate the long project-specific workflow into current generic references or remove it.
- Remove `promote.md`, duplicated helper guides, stale absolute paths, nonexistent Go references, and false formatting claims.
- Include a dated platform compatibility matrix and direct links to official documentation.

Relevant current conventions:

- Codex skills: https://developers.openai.com/codex/skills
- Codex `AGENTS.md`: https://developers.openai.com/codex/guides/agents-md
- Claude Code skills: https://code.claude.com/docs/en/skills
- Claude Code project memory and `AGENTS.md` import: https://code.claude.com/docs/en/memory
- OpenCode Agent Skills: https://opencode.ai/docs/skills
- OpenCode custom tools: https://opencode.ai/docs/custom-tools/
- OpenCode rules and compatibility: https://opencode.ai/docs/rules

## Testing Strategy

### Unit Tests

- Runtime schema and state transitions
- DOCX traversal and replacement
- Terminology generation and unresolved-term handling
- Direction-specific legal mappings
- Coverage, repeated-section, memory, number, unit, and figure validation
- Validation receipt hash invalidation
- Installer manifest and ownership behavior

### Fixtures

- Chinese-to-English and English-to-Chinese claims
- Open, closed, and semi-closed transitions
- Dependent claims
- Repeated specification and claim-derived sections
- Nested tables
- Single-run, multi-run, hyperlink, and no-run paragraphs
- Headers, footers, text boxes, tracked changes, and unsupported OOXML diagnostics

### Integration Tests

- Extract to validate to assemble to audit in both directions
- Validation failure blocks assembly
- Artifact changes invalidate a prior pass
- OpenCode file-path and inline-JSON adapter inputs
- OpenCode helper resolution from installed project and user scopes
- Project/user install, update, no-op update, modified-install conflict, backup-and-replace, check, doctor, and uninstall
- Temporary POSIX and Windows-style destination layouts

### Repository Checks

- No byte-identical authored rule or helper copies
- No generated runtime artifacts tracked
- No broken internal documentation links
- No stale platform paths
- Valid Agent Skills metadata and directory naming
- Canonical bundle and installed-fixture manifests match

Optional CLI smoke tests run only when Codex, Claude Code, or OpenCode is installed. Missing binaries are reported as skipped, never as passes.

## Migration

1. Add tests around current intended behavior and known defects.
2. Create the canonical CLI modules and runtime templates.
3. Move unique rules and metadata into the canonical bundle.
4. Implement validation receipts and the assembly gate.
5. Implement the installer and verify it against temporary destinations.
6. Replace root documentation and instruction adapters.
7. Remove duplicate root helpers, rules, tracked runtime examples, and committed symlinks.
8. Run repository, Python, Bun, and end-to-end verification.

Migration never deletes an existing user installation or active runtime job without an explicit action. Current symlinks are removed only when they match known repository adapters. Unknown or modified paths are reported for manual resolution.

## Acceptance Criteria

- One authored skill bundle contains all legal rules, helpers, and agent metadata.
- `CLAUDE.md` imports `AGENTS.md`; no conflicting workflow authority remains.
- Translation and proofreading workflows retain their mandatory stage order.
- Bidirectional fixtures pass direction-aware validation.
- Invalid or stale artifacts cannot be assembled into DOCX.
- Unsupported translatable OOXML content cannot be silently skipped.
- Project and user installs work without symlinks on POSIX and Windows-style paths.
- Install, update/upgrade, check, doctor, and uninstall are manifest-aware and safe around user modifications.
- OpenCode adapters handle JSON paths and inline JSON correctly and resolve the bundled helper.
- Documentation contains no stale absolute project paths, obsolete platform locations, or unsupported preservation claims.
- All required automated tests pass; unavailable optional agent CLIs are explicitly skipped.
