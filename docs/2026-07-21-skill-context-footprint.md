# Patent Translation Skill Context Footprint

Date: 2026-07-21
Skill: `skills/patent-translation-proofreading`

## Scope

This report estimates context loaded by the patent translation/proofreading skill at each workflow stage.

Included:

- `SKILL.md`
- `references/patent-translation-requirements.md`, because the skill currently loads it for every translation or proofreading task
- Dynamic rule files only at the stage where they apply

Excluded by default:

- Source DOCX/text content
- Runtime JSON contents such as `runtime/terminology.json` and `runtime/translations.json`
- Conversation history
- Script source, because scripts are executed rather than loaded into model context
- Phrase-memory JSONL files, because the skill requires searching them and loading only returned candidates
- `AGENTS.md`, because this report measures skill context specifically

Token estimates use `characters / 4`; real tokenizer counts may differ, especially for Chinese-heavy text.

## Fixed File Footprint

| File | Bytes | Chars | Lines | Est. Tokens |
|---|---:|---:|---:|---:|
| `SKILL.md` | 4,093 | 4,093 | 91 | ~1,023 |
| `references/patent-translation-requirements.md` | 2,188 | 1,042 | 63 | ~260 |
| `references/rules/terminology.md` | 833 | 833 | 19 | ~208 |
| `references/rules/translation.md` | 574 | 574 | 28 | ~144 |
| `references/rules/claims.md` | 1,474 | 1,358 | 42 | ~340 |
| `references/rules/validation.md` | 268 | 268 | 17 | ~67 |
| `references/rules/proofreading.md` | 2,678 | 2,646 | 38 | ~662 |

## Phrase-Memory Resources

These files should not be loaded directly during normal work. Use `scripts/search_phrase_memory.py` and load only the returned candidates.

| File | Lines | Size |
|---|---:|---:|
| `references/phrase-memory/term-mappings.jsonl` | 76 | ~12 KB |
| `references/phrase-memory/phrase-patterns.jsonl` | 39 | ~13 KB |
| `references/phrase-memory/context-rules.jsonl` | 20 | ~3.7 KB |

Directly loading all phrase-memory files would add roughly ~6.4K estimated tokens and should be avoided.

## Translation Workflow

| Stage | Loaded Skill Context | Est. Tokens |
|---|---|---:|
| A1 Extract paragraphs | `SKILL.md` + requirements | ~1,284 |
| A2 Build terminology | base + terminology rules | ~1,492 |
| A3 Plan batches | base | ~1,284 |
| A4 Translate batch, no claims | base + translation rules | ~1,427 |
| A4 Translate batch, claims | base + translation + claims rules | ~1,767 |
| A5 Validate, no claims | base + validation rules | ~1,351 |
| A5 Validate, claims | base + validation + claims rules | ~1,690 |
| A6 Replace DOCX | base | ~1,284 |
| A7 Final audit, no claims | base + validation rules | ~1,351 |
| A7 Final audit, claims | base + validation + claims rules | ~1,690 |

## Proofreading Workflow

| Stage | Loaded Skill Context | Est. Tokens |
|---|---|---:|
| B1 Parse files | `SKILL.md` + requirements | ~1,284 |
| B2 Load terminology | base + terminology rules | ~1,492 |
| B3 Sentence comparison | base + proofreading rules | ~1,945 |
| B4 Report generation | base + proofreading rules | ~1,945 |

## Findings

The current dynamic loading design is mostly healthy. The largest always-loaded cost is `SKILL.md`, not the phrase-memory resources.

The phrase-memory redesign is only context-efficient if agents obey the retrieval boundary: call `search_phrase_memory.py`, inspect a small number of results, and avoid opening the JSONL resources directly.

The main remaining optimization target is `SKILL.md`. It contributes about ~1K estimated tokens to every task. Some workflow detail could move into `references/workflow.md` if lower base overhead becomes important.
