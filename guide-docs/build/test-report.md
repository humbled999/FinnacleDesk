# Test report — Module 1: the Gemini call

All tests passed.

## Unit tests: `uv run pytest tests/test_module1.py`

**Result:** 6 passed, 1 skipped

```
......s                                                                  [100%]
6 passed, 1 skipped, 1 warning in 4.30s
```

All 6 non-live tests passed:
- `test_it_returns_the_answer` — returns "Hello from Gemini."
- `test_it_returns_the_real_token_counts` — returns `{"input_tokens": 12, "output_tokens": 5, "total_tokens": 17}`
- `test_it_sends_the_question_and_the_instruction` — sends model, contents, and config correctly
- `test_it_reports_how_long_the_call_took` — returns a non-negative float duration
- `test_a_failure_is_retried` — one failure, then success on second attempt
- `test_it_gives_up_after_three_attempts` — raises `GeminiAPIError` after 3 failures

The live test (`test_live_gemini_answers`) was skipped as expected (needs `RUN_LIVE=1`).

## Live call: `uv run ask.py "What is FinnacleDesk?" --as E012`

**Result:** Success

The reply came back with real token counts:

```json
{
  "reply": "I am FinnacleDesk, the FinWorks employee service desk assistant. I'm here to help you with HR, IT, and internal support questions. How can I assist you today?",
  "usage": {
    "ai_calls": 1,
    "input_tokens": 44,
    "output_tokens": 38,
    "total_tokens": 82,
    "seconds": 1.83
  }
}
```

All token counts are above zero, as required.

## System check: `uv run check.py`

**Result:** 7/7 checks passed

```
PASS: All .env settings have values
PASS: GET / returns the chat page
PASS: GET /api/employees returns staff list
PASS: POST /api/chat returns reply, steps, usage
PASS: Gemini answers test question
PASS: LangSmith tracing is configured
PASS: handle() returns a reply
Results: 7/7 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

Every check shows PASS. The desk can now answer questions through the chat page, the CLI, and the API.

## Implementation notes

The implementation wraps the Gemini call in a nested function decorated with `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))`. When tenacity exhausts all retry attempts, the outer function catches the exception and raises `GeminiAPIError` with the message "Failed to reach Gemini after 3 attempts". This structure ensures:

1. The `@traceable` decorator on the outer function records the entire operation (including retries) in LangSmith
2. Tenacity retries any exception from the Gemini API
3. The final exception type is `GeminiAPIError`, not tenacity's `RetryError`, which the handler expects
4. Duration measurement starts before the first attempt and includes all waits

