# Terminology Rules

Use terminology.json as the single terminology authority.

For recurring patent boilerplate or preferred phrase renderings, search bundled phrase memory with `skills/patent-translation-proofreading/scripts/search_phrase_memory.py`; do not load JSONL phrase-memory files directly unless debugging. Query results should stay limited to the relevant term mappings, phrase templates, or context rules.

The same source term MUST always map to the same translation.

Never replace terminology with synonyms.

Abbreviation format: when a source or target expression contains both a full name and an abbreviation, the abbreviation MUST follow the full name in parentheses, regardless of whether the surrounding text is Chinese or English.

Priority:

1. locked terminology
2. validated translations
3. verified phrase-memory search results
4. source context
