# Execution plan — Module 1: the Gemini call

## Files to change

### 1. `gemini_client.py` — fill the body of `call_gemini()`

**What changes:**
- Replace the `raise NotImplementedError(...)` line with the implementation
- Add the retry decorator from tenacity above the function (between `@traceable` and `def call_gemini`)
- Inside the function:
  - Record the start time
  - Create the Gemini client with the API key from the environment
  - Call `generate_content()` with model, contents, and config
  - Extract the answer text (`.text` attribute, or empty string if missing)
  - Extract token counts from `.usage_metadata` (map to `input_tokens`, `output_tokens`, `total_tokens`)
  - Calculate duration
  - Return the dict with `reply`, `usage_metadata`, and `duration`
  - If all retry attempts fail, tenacity will raise the last exception; wrap the function so it raises `GeminiAPIError` instead

**What stays the same:**
- The imports at the top (all given)
- `MODEL_NAME = "gemini-3.5-flash-lite"`
- The `GeminiAPIError` class definition
- The `@traceable(...)` decorator line
- The function signature: `def call_gemini(message_text: str, system_instruction: str) -> dict:`
- The docstring

## Tests to write

None. The locked test file `tests/test_module1.py` already has 7 tests that use a fake Gemini client, and 1 live test (skipped by default). No new test file is needed unless you want to add extra checks (not required).

## Tests to run

After implementing the function:

1. **Unit tests:** `uv run pytest tests/test_module1.py` — all 7 tests must pass (the live test is skipped)
2. **Live call:** `uv run ask.py "What is FinnacleDesk?" --as E012` — must print JSON with a reply and token counts > 0
3. **System check:** `uv run check.py` — all 7 checks must show PASS

## What we will NOT do

- **No changes to handler.py, main.py, ask.py, check.py, ui/, or tests/test_module1.py** — these files are given and locked
- **No logging inside `call_gemini()`** — LangSmith's `@traceable` already records the call, and the requirements don't ask for logs
- **No special handling for specific exception types** — retry on any exception (the simplest approach, and what the tests expect)
- **No changes to pyproject.toml** — the library versions are given
- **No changes to .env** — the key is already there

## Order of work

1. Add the retry decorator to `call_gemini()` (above the function definition, below `@traceable`)
2. Implement the function body:
   - Start timer
   - Create client
   - Call Gemini
   - Extract text and token counts
   - Calculate duration
   - Return the dict
3. Add error handling so failed retries raise `GeminiAPIError`
4. Run the tests and verify output

## Why this plan is complete

This module has exactly one deliverable: the body of `call_gemini()`. The function signature, docstring, imports, and decorators are all given. The tests are locked. The handler, server, and CLI already work. All we're doing is filling in the 15–20 lines that call Gemini with retry logic and return the structured result.

