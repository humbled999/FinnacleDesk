# Requirement verification questions — Module 1

These questions clarify what `call_gemini()` must do when things go wrong or when the response is unusual. Each has options A–D and a last "Other"; mark your choice on the `[Answer]:` line.

---

## Question 1: What should `call_gemini()` do if the response has no `.text` attribute (empty answer)?

**Options:**
- A. Return `{"reply": "", "usage_metadata": {...}, "duration": ...}` (empty string, but counts are real)
- B. Raise `GeminiAPIError("No text in response")`
- C. Retry the call (count it as a failure)
- D. Return `{"reply": "I couldn't generate an answer.", "usage_metadata": {...}, "duration": ...}`

**Recommended:** A — the handler expects `reply` to exist; an empty string is valid, and the desk decides how to show it. The token counts are still real and must be recorded for LangSmith cost tracking.

**Why:** The docstring says `reply: the answer's text ("" if there is none)`, so an empty string is the correct representation. The handler and tests both check for `result["reply"]`, so the key must exist.

[Answer]: A the handler expects `reply` to exist; an empty string is valid, and the desk decides how to show it. The token counts are still real and must be recorded for LangSmith cost tracking.

---

## Question 2: Which exceptions should trigger a retry?

**Options:**
- A. All exceptions (any failure means "try again")
- B. Only network-related exceptions (timeouts, connection errors, 503)
- C. Only exceptions from the `google.genai` library
- D. Only `RuntimeError` and `httpx` exceptions

**Recommended:** A — the tests show `RuntimeError("503 The model is overloaded")` is retried, and in real use any failure (network, rate limit, server error) is temporary and worth retrying. Retrying a non-retryable error wastes at most 2 extra attempts, but *not* retrying a retryable error breaks the desk.

**Why:** Tenacity's `@retry` decorator retries all exceptions by default unless you specify which to catch. The tests don't restrict exception types, and the task says "if a call fails, try again" without naming specific exceptions.

[Answer]: A the tests show `RuntimeError("503 The model is overloaded")` is retried, and in real use any failure (network, rate limit, server error) is temporary and worth retrying. Retrying a non-retryable error wastes at most 2 extra attempts, but *not* retrying a retryable error breaks the desk.

---

## Question 3: Should the retry wait times be exactly 1s, 2s, 4s, or is "about that long" acceptable?

**Options:**
- A. Exactly 1, 2, 4 seconds (use `wait_fixed` or precise exponential settings)
- B. "About that long" is fine (exponential backoff with jitter is standard)
- C. Wait times don't matter as long as there are 3 attempts
- D. No wait at all (retry immediately)

**Recommended:** B — the rule says "waiting a little longer each time" and suggests `wait_exponential(multiplier=1, min=1, max=4)`, which gives roughly 1s, 2s, 4s but adds jitter (randomness) to avoid thundering herd problems when many clients retry at once. The tests don't measure wait times, only that retries happen.

**Why:** Exponential backoff with jitter is a best practice for retries. The exact wait time isn't part of the success criteria or the locked tests.

[Answer]: B-the rule says "waiting a little longer each time" and suggests `wait_exponential(multiplier=1, min=1, max=4)`, which gives roughly 1s, 2s, 4s but adds jitter (randomness) to avoid thundering herd problems when many clients retry at once. The tests don't measure wait times, only that retries happen.


---

## Question 4: How should `duration` be measured when retries happen?

**Options:**
- A. Total time from first attempt to final success or failure (includes all wait times)
- B. Only the time the successful call took (exclude failed attempts)
- C. Sum of all attempt durations (exclude wait times between attempts)
- D. The longest single attempt duration

**Recommended:** A — the docstring says "the seconds the call took, including any retries", and `handler.py` shows this as the AI step's duration, so the user sees how long they waited in total. LangSmith also expects the full duration of the traced operation.

**Why:** "Including any retries" means the whole operation, start to finish. The user cares about total latency, not just the final successful call.

[Answer]: A — the docstring says "the seconds the call took, including any retries", and `handler.py` shows this as the AI step's duration, so the user sees how long they waited in total. LangSmith also expects the full duration of the traced operation.
---

## Question 5: What exception message should `GeminiAPIError` have after 3 failures?

**Options:**
- A. The last exception's message (e.g., "503 The model is overloaded")
- B. A short custom message like "Gemini unavailable after 3 attempts"
- C. The full traceback of the last failure
- D. "AI call failed" (what the handler shows the user)

**Recommended:** B — the rule says "raise GeminiAPIError with a short message", and the handler already has its own friendly message for the user ("I'm having trouble connecting right now"). The exception message is for logs, so it should say what happened (3 attempts, all failed) without exposing raw errors.

**Why:** The handler catches `GeminiAPIError` and doesn't use its message; the message is for the developer reading logs. A short, clear message like "Failed after 3 attempts" is more useful than raw server errors.

[Answer]: B — the rule says "raise GeminiAPIError with a short message", and the handler already has its own friendly message for the user ("I'm having trouble connecting right now"). The exception message is for logs, so it should say what happened (3 attempts, all failed) without exposing raw errors.


---

## Question 6: Should `call_gemini()` log anything (attempts, failures, duration)?

**Options:**
- A. Yes, log every attempt and the final result at INFO level
- B. Yes, but only log failures at WARNING or ERROR level
- C. No logging; tenacity and LangSmith already record the attempts
- D. Log only the final success or failure at INFO level

**Recommended:** C — the module already has `logger` configured and tenacity can log retries if asked, but the tests don't check for logs, and LangSmith's tracing records the call. Adding logs risks printing sensitive data (the message text or the key) and isn't part of the requirements.

**Why:** The success criteria don't mention logs, the tests don't verify them, and the `@traceable` decorator already sends data to LangSmith. Keep it simple.

[Answer]: C — the module already has `logger` configured and tenacity can log retries if asked, but the tests don't check for logs, and LangSmith's tracing records the call. Adding logs risks printing sensitive data (the message text or the key) and isn't part of the requirements.

---

## Assumptions I'm making

1. **The model name `gemini-3.5-flash-lite` in `gemini_client.py` is correct** as given, even though I haven't verified it exists on the Gemini API (I'll trust the student pack setup).
2. **The library versions in `pyproject.toml` are correct** (I'll check PyPI for `google-genai` and `tenacity` before coding if something seems wrong).
3. **The `.env` file already has a valid `GEMINI_API_KEY`** because the success criteria include running `ask.py` live.
4. **The `@traceable` decorator automatically reads `usage_metadata` from the returned dict** (the comment says "It reads the token counts from the 'usage_metadata' in the dict you return", so I don't need to call LangSmith APIs directly).
5. **The response from `genai.Client(...).models.generate_content(...)` is the object format shown in the locked tests**: it has `.text` and `.usage_metadata` with `prompt_token_count`, `candidates_token_count`, `total_token_count`.

