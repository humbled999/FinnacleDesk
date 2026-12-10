# Execution plan — Module 2: RAG over the handbook

## Files to change

### 1. `build_index.py` — fill `split_into_rules()`

**What changes:**
- Replace the `raise NotImplementedError(...)` line with the implementation
- Use the given `RULE_ID_PATTERN` to find all rule headings
- For each match, extract the rule ID, title, and text (from heading end to next heading or EOF)
- Return a list of dicts with `rule_id`, `title`, `text`, and `full_content`

**What stays the same:**
- The download logic, `clean_markdown()`, `embed_passages()`, `build_index()`, and `main()`
- The `RULE_ID_PATTERN` regex
- The function signature and docstring

### 2. `handbook_search.py` — fill `search()` and `found_rule_ids()`

**What changes for `search()`:**
- Replace the `raise NotImplementedError(...)` line with the implementation
- Call the given `embed_question(question)` to get the question vector
- Call the given `open_collection()` to get the Chroma collection
- Query Chroma with `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- Transform each result into a dict with rule_id, title, text, source (from metadata), and score (1 - distance, clamped to [0,1])
- Return the list (Chroma already sorts by distance, best first)

**What changes for `found_rule_ids()`:**
- Replace the `raise NotImplementedError(...)` line with the implementation
- Use the given `RULE_ID` regex to find all rule IDs in the reply
- Build a set of rule IDs that appear in passages
- Filter the found IDs to keep only those in the set, in the order first mentioned, with no duplicates
- Return the filtered list

**What stays the same:**
- `open_collection()`, `embed_question()`, `_fix_windows_stream_limit()`
- The `TOP_K` constant and `RULE_ID` regex
- The function signatures and docstrings

## Tests to write

None. The locked test file `tests/test_module2.py` already has 7 tests (plus 1 live test, skipped by default). No new test file is needed unless you want to add extra checks (not required).

## Tests to run

After implementing the three functions:

1. **Unit tests:** `uv run pytest tests/test_module2.py` — all 7 tests must pass (the live test is skipped)
2. **Build index:** `uv run build_index.py` — must end with "Rules indexed: 12"
3. **Live search (real rule):** `uv run ask.py "What is my meal limit?" --as E012` — must cite FIN-001
4. **Live search (fake rule):** `uv run ask.py "What does rule FIN-099 say?" --as E012` — must NOT cite FIN-099
5. **System check:** `uv run check.py` — all 7 checks must show PASS

## What we will NOT do

- **No changes to the given helpers:** `download_handbook()`, `clean_markdown()`, `embed_passages()`, `build_index()` in `build_index.py` stay as given
- **No changes to `open_collection()` or `embed_question()`** in `handbook_search.py`
- **No changes to handler.py, main.py, ui/, or tests/test_module2.py** — these files are locked
- **No special handling for missing index during search** — `open_collection()` already raises `FileNotFoundError` with a helpful message if the index is missing
- **No keyword search fallback** — if vector search fails, let the exception propagate; the handler has a try/except that continues without handbook context
- **No changes to chromadb version** — stay at 1.5.9 as pinned in `pyproject.toml`

## Order of work

1. Implement `split_into_rules()`:
   - Find all rule headings with `RULE_ID_PATTERN.finditer()`
   - For each match, extract rule_id, title, and calculate the text span
   - Build the list of rule dicts

2. Implement `search()`:
   - Embed the question
   - Open the collection
   - Query Chroma
   - Transform results into passage dicts with scores

3. Implement `found_rule_ids()`:
   - Extract rule IDs from reply with `RULE_ID.findall()`
   - Build set of IDs in passages
   - Filter and deduplicate, preserving order

4. Run the unit tests to verify the logic

5. Build the index with the real handbook

6. Run the live searches and system check

## Why this plan is complete

This module has exactly one deliverable: three functions that parse rules, search them, and filter citations. The handbook download, cleaning, embedding, and Chroma storage are already implemented. The handler already calls these functions and builds the response. All we're doing is filling in the 30–40 lines that extract rules from markdown, query a vector database, and filter a list of strings.

