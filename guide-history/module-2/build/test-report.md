# Test report — Module 2: RAG over the handbook

All tests passed.

## Unit tests: `uv run pytest tests/test_module2.py`

**Result:** 6 passed, 1 skipped

```
......s                                                                  [100%]
6 passed, 1 skipped, 1 warning in 1.11s
```

All 6 non-live tests passed:
- `test_the_handbook_splits_into_its_12_rules` — handbook has 12 rules with valid rule IDs
- `test_each_rule_has_its_id_title_and_text` — FIN-001 has title "Meals", text includes "2,500", stops before "FIN-003"
- `test_the_closest_rule_comes_first` — fake embedder points at FIN-003, which comes first with score > 0.99
- `test_passages_are_best_first_with_all_their_fields` — scores descending, all 0 to 1, passages have all required fields
- `test_only_rule_ids_the_search_found_are_kept` — reply says "FIN-099 and FIN-001", only FIN-001 returned (FIN-099 not in passages)
- `test_a_made_up_rule_is_never_shown_as_a_source` — reply cites FIN-001 and FIN-099, only FIN-001 appears in citations

The live test (`test_live_the_meal_question_finds_fin_001`) was skipped as expected (needs `RUN_LIVE=1`).

## Build index: `uv run build_index.py`

**Result:** Success - Rules indexed: 12

The script downloaded the handbook (3916 characters), split it into 12 rules, generated embeddings with Gemini (12 API calls), and stored them in ChromaDB. Final output:

```
✓ Index building complete!
  - Handbook: handbook\finance-policy.md
  - Index: chroma_data/
  - Rules indexed: 12
```

## Live search - real rule: `uv run ask.py "What is my meal limit?" --as E012`

**Result:** Success - FIN-001 cited correctly

The reply mentions FIN-001 (the Meals rule) and HR-017 (mentioned in FIN-001's text). Citations list shows only FIN-001:

```json
{
  "reply": "Your meal limit depends on your grade, which is set out in HR-017 (FIN-001):\n\n* **Grade 1:** ₹1,500 (FIN-001)\n* **Grade 2:** ₹2,000 (FIN-001)\n* **Grade 3:** ₹2,500 (FIN-001)",
  "citations": [
    {
      "id": "FIN-001",
      "title": "Meals",
      "text": "A meal for FinWorks staff only, during business travel or a working day spent on client work, up to your grade's limit per meal (the whole bill):\n\n* Grade 1: ₹1,500  \n* Grade 2: ₹2,000  \n* Grade 3: ₹2,500\n\nYour grade is set out in HR-017. If a client eats with you, it is client entertainment (FIN-007), not a meal.",
      "source": "FinWorks Finance Policy",
      "score": 0.72
    }
  ],
  "confidence": {
    "level": "verified",
    "score": 0.72
  }
}
```

HR-017 is mentioned in the reply but not cited (it's not in the passages the search found). This is correct behavior — only rules the search found can be cited.

The search found 5 passages with best match score 0.72. Confidence is "verified" (score >= 0.7). Total time: 13.57 seconds (0.89s search + 12.68s Gemini).

## Live search - fake rule: `uv run ask.py "What does rule FIN-099 say?" --as E012`

**Result:** Success - FIN-099 NOT cited

The reply correctly says the handbook doesn't cover FIN-099. No citations field (empty list), and confidence is "unsure":

```json
{
  "reply": "The handbook passages provided do not cover rule FIN-099. Please ask the Finance team.",
  "confidence": {
    "level": "unsure",
    "score": 0.75,
    "note": "The answer cites no handbook rule."
  }
}
```

FIN-099 never appears as a source, even though it's mentioned in the question. This proves the citation filter works — made-up rule IDs are excluded.

## System check: `uv run check.py`

**Result:** 8/8 checks passed

```
PASS: All .env settings have values
PASS: GET / returns the chat page
PASS: GET /api/employees returns staff list
PASS: POST /api/chat returns reply, steps, usage
PASS: Gemini answers test question
PASS: LangSmith tracing is configured
PASS: handle() returns a reply
PASS: Handbook index exists
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

Every check shows PASS. The desk can now answer questions using the handbook.

## Implementation notes

The three functions work together as a RAG pipeline:

1. **`split_into_rules()`** parses the handbook markdown by finding all headings with `RULE_ID_PATTERN.finditer()`, then extracting each rule's text from the heading end to the next heading (or EOF). Each rule becomes a dict with `rule_id`, `title`, `text`, and `full_content` (what gets embedded).

2. **`search()`** embeds the question with `embed_question()`, queries Chroma with `collection.query()`, and transforms the results into passage dicts. The score is `max(0, min(1, 1 - distance))` to clamp cosine distance (0 to 2) into a similarity score (0 to 1).

3. **`found_rule_ids()`** extracts rule IDs from the reply with `RULE_ID.findall()`, builds a set of IDs in passages, filters to keep only found IDs, and deduplicates while preserving order. This ensures made-up rule IDs like FIN-099 never appear as citations.

The handler uses these functions to search the handbook, give passages to Gemini, and build citations from only the rules the reply mentions that the search actually found.

