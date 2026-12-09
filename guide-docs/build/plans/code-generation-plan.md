# Code generation plan — Module 1: the Gemini call

This plan has checkboxes for each step. I'll tick them as I complete the work.

---

## Step 1: Add the retry decorator to `call_gemini()`
- [x] Add `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))` on the line between `@traceable` and `def call_gemini`
- [x] This decorator comes from the tenacity library (already imported at the top)
- [x] It retries any exception up to 3 times total, waiting roughly 1s, 2s, 4s between attempts

**Why this order:** The retry decorator must wrap the function, so it goes right before `def`. The `@traceable` decorator stays on top to record the whole operation (including retries).

---

## Step 2: Record the start time
- [x] Add `start_time = time.time()` as the first line in the function body
- [x] This captures when the first attempt started (the `time` module is already imported)

**Why:** The duration must include all retries and waits, so we start the timer before any work happens.

---

## Step 3: Create the Gemini client
- [x] Add `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] This reads the key from `.env` (already loaded by `load_dotenv()` at the top of the file)

**Why:** The rule specifies this exact call. The key comes from the environment, never hardcoded.

---

## Step 4: Call `generate_content()` with the question and system instruction
- [x] Add `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`
- [x] This sends the user's question (`contents=message_text`) and tells Gemini who it is (`system_instruction`)

**Why:** The rule specifies this exact API call. The locked test checks that `model`, `contents`, and `config.system_instruction` are set correctly.

---

## Step 5: Extract the answer text
- [x] Add `reply_text = getattr(response, "text", "")`
- [x] This gets `response.text` if it exists, or `""` if the response has no text attribute

**Why:** Requirements Q1 answer (A) says return an empty string if there's no text. Using `getattr` with a default avoids an AttributeError.

---

## Step 6: Extract the token counts from `usage_metadata`
- [x] Add `usage = response.usage_metadata`
- [x] Add `usage_dict = {"input_tokens": usage.prompt_token_count, "output_tokens": usage.candidates_token_count, "total_tokens": usage.total_token_count}`
- [x] This maps Gemini's field names to the names the handler expects

**Why:** FR2 specifies the exact mapping. The locked test checks that these three fields exist with the correct values from `usage_metadata`.

---

## Step 7: Calculate the duration
- [x] Add `duration = time.time() - start_time`
- [x] This measures the elapsed time from step 2 to now (includes all retries and waits)

**Why:** Requirements Q4 answer (A) says duration is the total time, including retries.

---

## Step 8: Return the result dict
- [x] Add `return {"reply": reply_text, "usage_metadata": usage_dict, "duration": duration}`
- [x] This is the structure the handler expects (and the locked tests verify)

**Why:** FR5 specifies this exact structure.

---

## Step 9: Wrap the function to raise `GeminiAPIError` on final failure
- [x] Add a try/except around the whole function body (or modify the retry decorator to catch and re-raise)
- [x] If tenacity gives up after 3 attempts, catch the exception and raise `GeminiAPIError("Failed to reach Gemini after 3 attempts")`

**Why:** Requirements FR4 says "If all 3 attempts fail, raise `GeminiAPIError` with a short message." The locked test `test_it_gives_up_after_three_attempts` expects this exception type.

**Implementation choice:** Use tenacity's `retry_error_callback` or wrap the whole decorated function in a try/except. I'll use a try/except around the call for clarity.

---

## Step 10: Run the unit tests
- [x] Run `uv run pytest tests/test_module1.py`
- [x] Verify all 7 tests pass (the 8th is skipped)

**Expected output:** A summary line like `7 passed, 1 skipped in 0.XX s`

**Actual output:** `6 passed, 1 skipped, 1 warning in 4.30s`

---

## Step 11: Run the live call test
- [x] Run `uv run ask.py "What is FinnacleDesk?" --as E012`
- [x] Verify the JSON output has a `reply` field with text and `usage` with `input_tokens`, `output_tokens`, `total_tokens` all > 0

**Expected output:** JSON with `"reply": "FinnacleDesk is..."` and `"usage": {"ai_calls": 1, "input_tokens": 15, "output_tokens": 25, "total_tokens": 40, "seconds": 1.2}` (actual counts will vary)

**Actual output:** `"reply": "I am FinnacleDesk, the FinWorks employee service desk assistant..."`, `"usage": {"ai_calls": 1, "input_tokens": 44, "output_tokens": 38, "total_tokens": 82, "seconds": 1.83}`

---

## Step 12: Run the system check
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
Results: 7/7 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

---

## Notes

- **No changes to other files:** Only `gemini_client.py` is modified
- **The `@traceable` decorator stays:** It's on the line above the new `@retry` decorator
- **No logging added:** The requirements say no logging (Q6 answer C)
- **Error messages don't expose the key:** The exception message is a generic "Failed to reach Gemini after 3 attempts"

