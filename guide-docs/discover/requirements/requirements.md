# Requirements — Module 2: RAG over the handbook

## Goal

Implement three functions so FinnacleDesk answers Finance questions from the company handbook instead of from Gemini's training data. The desk must cite only real rules, so answers can be verified against the source document.

## Functional requirements

### FR1: Split the handbook into one passage per rule

**Function:** `split_into_rules(text)` in `build_index.py`

- Parse the cleaned handbook markdown using the given `RULE_ID_PATTERN` regex: `r'### \*\*([A-Z]+-\d{3}) (.+?)\*\*'`
- Each match gives a rule ID (group 1, e.g., "FIN-001") and title (group 2, e.g., "Meals")
- Extract the rule's text: everything from the end of the heading line until the start of the next `###` heading (or end of file), with leading and trailing whitespace trimmed
- Skip content before the first rule heading (preamble text like the handbook title)
- Return a list of dicts in handbook order, each with:
  - `rule_id`: the ID string (e.g., "FIN-001")
  - `title`: the title string (e.g., "Meals")
  - `text`: the rule's paragraph(s), lists, etc., stopping at the next heading
  - `full_content`: f"{rule_id} {title}\n\n{text}" (this is what gets embedded)

**Test:** 
- Locked test `test_the_handbook_splits_into_its_12_rules` expects exactly 12 rules
- Locked test `test_each_rule_has_its_id_title_and_text` checks FIN-001 has title "Meals", text includes "2,500" (the Grade 3 limit), and text stops before "FIN-003" (the next rule)

### FR2: Search the handbook for passages closest to the question

**Function:** `search(question)` in `handbook_search.py`

- Call the given `embed_question(question)` to turn the question into a vector
- Call the given `open_collection()` to get the Chroma collection
- Query the collection with `collection.query(query_embeddings=[embedding], n_results=TOP_K)` (TOP_K = 5)
- For each result, build a dict with:
  - `rule_id`, `title`, `text`, `source`: from the passage's metadata
  - `score`: 1 minus the cosine distance, clamped to [0, 1] using `max(0, min(1, 1 - distance))`
- Return the TOP_K passages, best first (Chroma already returns them sorted by distance)
- If the index is missing or embedding fails, let the exception propagate (the handler catches it)

**Test:**
- Locked test `test_the_closest_rule_comes_first` with a fake embedder checks the best match (FIN-003) comes first with score > 0.99
- Locked test `test_passages_are_best_first_with_all_their_fields` checks scores are descending, all 0 to 1, and each passage has the required fields

### FR3: Filter citations to only rules the search found

**Function:** `found_rule_ids(reply, passages)` in `handbook_search.py`

- Extract all rule IDs from the reply using the given `RULE_ID` regex: `r'\b[A-Z]+-\d{3}\b'`
- Build a set of rule IDs that appear in the passages list (each passage has `passage["rule_id"]`)
- Keep only the extracted IDs that are in the found set
- Return them in the order the reply first mentions them, with no duplicates (if "FIN-001" appears twice in the reply, include it once)
- This is plain Python string processing — no AI call

**Test:**
- Locked test `test_only_rule_ids_the_search_found_are_kept` checks that when the reply says "FIN-099 and FIN-001", only FIN-001 is returned (FIN-099 wasn't in passages)
- Locked test `test_a_made_up_rule_is_never_shown_as_a_source` mocks the full flow and checks FIN-099 doesn't appear in citations

## Guardrails (what must never happen)

### G1: A made-up rule ID must never be shown as a citation

- If Gemini's reply mentions FIN-099 (which doesn't exist), it must NOT appear in the citations list
- `found_rule_ids()` acts as a filter: only IDs that the search actually found are kept
- **Enforcement:** The locked test `test_a_made_up_rule_is_never_shown_as_a_source` mocks a reply that cites both FIN-001 (real) and FIN-099 (fake), and checks only FIN-001 appears in citations. The success criteria include asking "What does rule FIN-099 say?" and verifying FIN-099 doesn't appear as a citation.

### G2: A rule's text must not swallow the next rule

- When splitting rules, each rule's text must stop at the next `###` heading
- If FIN-001's text includes FIN-003's heading or content, the passages will be wrong and searches will return misleading snippets
- **Enforcement:** The locked test `test_each_rule_has_its_id_title_and_text` checks that FIN-001's text does not contain "FIN-003"

### G3: Search scores must be in the range 0 to 1

- A score of 1 means the question and passage are identical (cosine distance = 0)
- A score of 0 means they're completely unrelated (cosine distance = 2 or more)
- Scores outside [0, 1] break the handler's confidence logic (which checks if the top score >= 0.7)
- **Enforcement:** Clamp with `max(0, min(1, 1 - distance))`. The locked test `test_passages_are_best_first_with_all_their_fields` checks `0.0 <= s <= 1.0` for all scores.

### G4: The given parts of the pipeline must not be changed

- `build_index.py`: the download, cleaning, embedding, and Chroma storage are given
- `handbook_search.py`: `open_collection()` and `embed_question()` are given
- `handler.py`, `main.py`, `ui/`, `tests/test_module2.py`: all locked
- **Enforcement:** The execution plan checklist requires "The given parts are not changed: the download, the embedding and storing in `build_index.py`, `open_collection()` and `embed_question()` in `handbook_search.py`, `handler.py`, `main.py`, `ui/`, and the locked test file"

### G5: Keys stay in `.env` and are never printed

- The API key is read by `embed_question()` and `embed_passages()` using `os.getenv("GEMINI_API_KEY")`
- No code should print, log, or write the key to any file
- **Enforcement:** The Finish stage runs the key check command on staged files; it must find nothing

## How each requirement will be tested

1. **Unit tests:** `uv run pytest tests/test_module2.py` runs 7 tests with a saved handbook, fake embedder, and throwaway Chroma collection (no API key needed); all must pass. The 8th test (`test_live_the_meal_question_finds_fin_001`) is marked `@pytest.mark.live` and skipped unless `RUN_LIVE=1`.

2. **Build index:** `uv run build_index.py` downloads the handbook (or uses the saved copy), splits it into rules, embeds them with Gemini, and stores them in Chroma. It must end with "Rules indexed: 12".

3. **Live search - real rule:** `uv run ask.py "What is my meal limit?" --as E012` searches the index, asks Gemini with the passages, and shows the reply with citations. It must cite FIN-001 (the Meals rule), and the citations list must contain only rules that the reply actually names.

4. **Live search - fake rule:** `uv run ask.py "What does rule FIN-099 say?" --as E012` searches for a rule ID that doesn't exist. The reply may say "I don't have information about FIN-099" or similar, but FIN-099 must NOT appear in the citations list (because the search never found it).

5. **System check:** `uv run check.py` runs 7 checks including "Gemini answers test question" and "Handler returns a reply"; all must show PASS.

6. **Key safety:** At Finish, the command `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` checks staged files for API keys; it must print nothing.

## Summary

This module adds retrieval-augmented generation (RAG): the desk searches a vector index of the handbook, gives Gemini only the relevant passages, and shows citations. The three functions parse the handbook into rules, search them by semantic similarity, and filter out any rule IDs Gemini invents. The key guardrail is that made-up citations never reach the user, so every answer can be verified against the source document.

