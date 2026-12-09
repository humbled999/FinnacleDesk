# G.U.I.D.E. state — Module 1 (the Gemini call)

- **Current stage:** Finish (Deploy) — key check, then commit
- **Stages done:** Start, Requirements, Execution plan, Code generation plan, Code and test run
- **Next stage:** (Module 1 complete; next module starts at Start)

## Summary

Implemented `call_gemini()` in `gemini_client.py` with:
- Gemini API call using `genai.Client` and `generate_content()`
- Retry logic: at most 3 attempts with exponential backoff (1s, 2s, 4s waits)
- Real token counts from `response.usage_metadata` mapped to `input_tokens`, `output_tokens`, `total_tokens`
- Duration measurement including all retries
- Raises `GeminiAPIError` after 3 failures

All tests pass:
- Unit tests: 6 passed, 1 skipped
- Live call: reply with real token counts (44 input, 38 output, 82 total)
- System check: 7/7 PASS
