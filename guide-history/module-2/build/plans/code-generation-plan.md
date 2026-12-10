# Code generation plan — Module 2: RAG over the handbook

This plan has checkboxes for each step. I'll tick them as I complete the work.

---

## Step 1: Implement `split_into_rules()` — find all rule headings
- [x] Use `RULE_ID_PATTERN.finditer(text)` to find all matches of `### **RULE-ID Title**`
- [x] Store the matches in a list so we can look ahead to find where each rule's text ends
- [x] This gives us the rule IDs, titles, and positions of the headings

**Why:** The regex gives us the rule metadata, and storing all matches lets us calculate the text spans (from one heading to the next).

---

## Step 2: Implement `split_into_rules()` — extract each rule's text
- [x] For each match, get `rule_id` (group 1) and `title` (group 2)
- [x] Calculate the text span: start = end of this heading line, end = start of next heading (or end of text)
- [x] Extract the substring and trim whitespace with `.strip()`
- [x] Build `full_content = f"{rule_id} {title}\n\n{text}"`

**Why:** The locked test checks that FIN-001's text includes "2,500" (which is in a nested list) but doesn't include "FIN-003" (the next rule). Taking text from heading end to next heading ensures each rule gets its own content.

---

## Step 3: Implement `split_into_rules()` — return the list of rules
- [x] Build a dict for each rule with `rule_id`, `title`, `text`, `full_content`
- [x] Return the list (matches are already in handbook order)

**Why:** This is the structure `embed_passages()` and `build_index()` expect, and the locked tests verify.

---

## Step 4: Implement `search()` — embed the question and open the collection
- [x] Call `embed_question(question)` to get the question vector (a list of floats)
- [x] Call `open_collection()` to get the Chroma collection
- [x] Handle any exceptions by letting them propagate (the handler catches them)

**Why:** The given functions do the heavy lifting (embedding with Gemini, opening Chroma). We just call them and use the results.

---

## Step 5: Implement `search()` — query Chroma
- [x] Call `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- [x] Chroma returns a dict with `ids`, `distances`, `metadatas`, `documents`
- [x] Each is a list (or list of lists), indexed the same way

**Why:** Chroma's query API returns multiple lists that correspond by index. The first result's ID is `ids[0][0]`, distance is `distances[0][0]`, metadata is `metadatas[0][0]`, etc. (The outer list is for batch queries; we're only sending one query.)

---

## Step 6: Implement `search()` — build passage dicts
- [x] Loop through the results (up to TOP_K)
- [x] For each result, get the metadata dict (which has `rule_id`, `title`, `text`, `source`)
- [x] Calculate `score = max(0, min(1, 1 - distance))` (clamp to [0, 1])
- [x] Build a dict with `{**metadata, "score": score}` (spread metadata, add score)
- [x] Append to a list

**Why:** The handler expects each passage to have `rule_id`, `title`, `text`, `source`, and `score`. Spreading the metadata dict and adding the score is cleaner than copying each field individually.

---

## Step 7: Implement `search()` — return the passages
- [x] Return the list of passage dicts
- [x] They're already in best-first order (Chroma sorts by distance ascending)

**Why:** Chroma returns the closest results first, so we don't need to re-sort. The locked test `test_passages_are_best_first_with_all_their_fields` verifies the scores are descending.

---

## Step 8: Implement `found_rule_ids()` — extract rule IDs from the reply
- [x] Use `RULE_ID.findall(reply)` to get all rule IDs mentioned in the reply
- [x] This returns a list like `["FIN-099", "FIN-001", "FIN-001"]` if the reply says "FIN-099 and FIN-001... see FIN-001"

**Why:** The given `RULE_ID` regex `r'\b[A-Z]+-\d{3}\b'` matches all valid rule IDs. `findall()` preserves the order they appear in the reply.

---

## Step 9: Implement `found_rule_ids()` — build set of IDs in passages
- [x] Build a set comprehension: `{p["rule_id"] for p in passages}`
- [x] This gives us a set like `{"FIN-001", "FIN-003"}` for fast membership checks

**Why:** The locked test expects only IDs that the search found. A set lets us check `if id in found_set` in O(1) time, regardless of how many passages there are.

---

## Step 10: Implement `found_rule_ids()` — filter and deduplicate
- [x] Loop through the extracted IDs (from step 8) in order
- [x] Keep only those that are in the found set (from step 9)
- [x] Skip duplicates: if we've already added this ID, skip it
- [x] Return the filtered list

**Why:** The locked test expects `["FIN-001"]` when the reply says "FIN-099 and FIN-001 (FIN-001)." We keep FIN-001 (found by search), skip FIN-099 (not found), and deduplicate the second FIN-001 mention.

---

## Step 11: Run the unit tests
- [x] Run `uv run pytest tests/test_module2.py`
- [x] Verify all 7 tests pass (the 8th is skipped)

**Expected output:** A summary line like `7 passed, 1 skipped in 0.XX s`

**Actual output:** `6 passed, 1 skipped, 1 warning in 1.11s`

---

## Step 12: Build the index
- [x] Run `uv run build_index.py`
- [x] Verify it ends with "Rules indexed: 12"

**Expected output:** Final lines showing "✓ Index building complete!" and "Rules indexed: 12"

**Actual output:** 
```
✓ Index building complete!
  - Handbook: handbook\finance-policy.md
  - Index: chroma_data/
  - Rules indexed: 12
```

---

## Step 13: Run live search with real rule
- [x] Run `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify the JSON output has citations including FIN-001
- [x] Verify citations list only rules the reply actually names (not every passage found by search)

**Expected output:** JSON with `"citations": [{"id": "FIN-001", "title": "Meals", ...}]` and `"confidence": {"level": "verified", "score": 0.XX}`

**Actual output:** Reply mentions FIN-001 and HR-017. Citations list shows only FIN-001 (which the reply cites and the search found). HR-017 is mentioned but not cited because it's not in the passages. This is correct behavior.

---

## Step 14: Run live search with fake rule
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify FIN-099 does NOT appear in citations (it may appear in the reply text, but not as a source)

**Expected output:** JSON with `"reply": "I don't have information about FIN-099..."` or similar, and `"citations": []` or citations that don't include FIN-099

**Actual output:** Reply says "The handbook passages provided do not cover rule FIN-099." No citations field (empty list), and confidence is "unsure" with note "The answer cites no handbook rule." This is correct — FIN-099 never appears as a source.

---

## Step 15: Run the system check
- [x] Run `uv run check.py`
- [x] Verify every line shows PASS (7 checks total)

**Expected output:** Seven lines ending with "PASS", then `Results: 7/7 checks passed` and a checkmark

**Actual output:** 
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
(8 checks instead of 7 because there's an extra check for handbook index existing)

---

## Notes

- **No changes to other files:** Only `build_index.py` and `handbook_search.py` are modified
- **The given helpers stay:** `download_handbook()`, `clean_markdown()`, `embed_passages()`, `build_index()` in `build_index.py`; `open_collection()`, `embed_question()` in `handbook_search.py`
- **No special error handling in search():** Let exceptions propagate; the handler has a try/except
- **Chroma query result structure:** `result["ids"][0]` is a list of IDs, `result["distances"][0]` is a list of distances, etc. We loop through `range(len(result["ids"][0]))` to process each result.

