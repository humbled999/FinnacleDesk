# Requirements — Module 1: the Gemini call

## Goal

Implement `call_gemini(message_text, system_instruction)` in `gemini_client.py` so FinnacleDesk can send each employee's question to Google's Gemini API, get back an answer with accurate token usage counts, and handle failures by retrying up to 3 times.

## Functional requirements

### FR1: Call Gemini with the question and system instruction

- Use `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` to create a client
- Call `client.models.generate_content()` with:
  - `model=MODEL_NAME` (the string `"gemini-3.5-flash-lite"` already defined in the file)
  - `contents=message_text` (the user's question)
  - `config=types.GenerateContentConfig(system_instruction=system_instruction)` (tells Gemini who it is: "You are FinnacleDesk...")
- Return the answer text as the `reply` field (empty string if the response has no `.text` attribute)

**Test:** The locked test `test_it_sends_the_question_and_the_instruction` verifies the model, contents and config are passed correctly.

### FR2: Read and return the real token counts

- Extract three counts from `response.usage_metadata`:
  - `prompt_token_count` → return as `input_tokens`
  - `candidates_token_count` → return as `output_tokens`
  - `total_token_count` → return as `total_tokens`
- These counts come from Gemini's billing system; never estimate or invent them
- LangSmith reads these from the returned dict's `usage_metadata` field to calculate cost

**Test:** The locked test `test_it_returns_the_real_token_counts` checks that the returned dict has `{"input_tokens": 12, "output_tokens": 5, "total_tokens": 17}` when the fake Gemini returns those counts.

### FR3: Measure and return the call duration

- Record the time from the first attempt to the final success or failure, including all retry waits
- Return it as `duration` in seconds (a float)
- The handler shows this as "AI step took X seconds" in the chat page

**Test:** The locked test `test_it_reports_how_long_the_call_took` checks that `duration` exists and is a non-negative number.

### FR4: Retry on any failure, up to 3 attempts total

- If the call raises any exception (network error, rate limit, server overload, etc.), try again
- Make at most 3 attempts in total (not 3 retries; if the first call fails, make 2 more attempts)
- Wait between attempts with exponential backoff: use tenacity's `wait_exponential(multiplier=1, min=1, max=4)`, which waits roughly 1s, then 2s, then 4s (jitter is acceptable and standard)
- If all 3 attempts fail, raise `GeminiAPIError` with a short message like "Failed to reach Gemini after 3 attempts"

**Test:** 
- `test_a_failure_is_retried` checks that one failure leads to a second attempt that succeeds
- `test_it_gives_up_after_three_attempts` checks that 3 failures raise `GeminiAPIError` and that exactly 3 calls were made

### FR5: Return a dict with reply, usage_metadata and duration

The returned dict has this structure:

```python
{
    "reply": "Hello from Gemini.",  # or "" if no text
    "usage_metadata": {
        "input_tokens": 12,
        "output_tokens": 5,
        "total_tokens": 17
    },
    "duration": 1.23  # seconds, including retries
}
```

The handler expects all three fields to exist on success.

**Test:** Every locked test checks this structure.

## Guardrails (what must never happen)

### G1: The API key must never be printed, logged or written to any file

- The key comes from `os.getenv("GEMINI_API_KEY")`, which reads `.env`
- No code should print it, write it to a log file, or include it in error messages
- **Enforcement:** The Finish stage runs `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` on staged files; it must find nothing

### G2: Token counts must come from Gemini's response, never estimated

- The returned `usage_metadata` must be read from `response.usage_metadata`, not guessed or calculated
- LangSmith uses these counts to calculate the cost shown in its dashboard
- **Enforcement:** The locked test `test_it_returns_the_real_token_counts` asserts that the counts match what the fake Gemini returned, with a message: "Read the counts from the response's usage_metadata; never make them up."

### G3: The given files must not be changed

- Only `gemini_client.py` changes (the body of `call_gemini()`; the imports, `MODEL_NAME`, `GeminiAPIError` and `@traceable` stay as given)
- `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, and `tests/test_module1.py` are locked
- **Enforcement:** The execution plan checklist requires "Only `gemini_client.py` changes (plus any extra test file of your own)"

### G4: The @traceable decorator must stay in place

- The line `@traceable(run_type="llm", name="gemini_call", metadata={...})` above `call_gemini()` sends every call to LangSmith
- It must not be removed, changed, or moved
- **Enforcement:** The code generation plan checklist requires "The given `@traceable` line above `call_gemini()` stays as it is"

## How each requirement will be tested

1. **Automated tests:** `uv run pytest tests/test_module1.py` runs 7 tests with a fake Gemini client (no API key needed); all must pass. The 8th test (`test_live_gemini_answers`) is marked `@pytest.mark.live` and skipped unless `RUN_LIVE=1`.

2. **Live call:** `uv run ask.py "What is FinnacleDesk?" --as E012` sends a real question to Gemini and prints JSON with `reply`, `steps`, and `usage` (which includes `input_tokens`, `output_tokens`, `total_tokens` all above zero).

3. **Full system check:** `uv run check.py` runs 7 checks including "Gemini API" (makes a live call) and "Handler Function" (calls `handler.handle()`, which calls `call_gemini()`); every line must show PASS.

4. **Key safety check:** At Finish, the command `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` checks staged files for Gemini or LangSmith keys; it must print nothing (exit code 1 means "no match found", which is what we want).

## Summary

This module adds one piece of resilient API communication: `call_gemini()` sends a question to Gemini, retries on failure, and returns the answer with accurate token counts and timing. The handler already turns `GeminiAPIError` into a friendly message, and LangSmith already traces the call with the `@traceable` decorator, so the function only needs to call the API correctly and handle retries.

