# Module 6: Questions and Assumptions

## Questions for You

1. **Case IDs**: The task specifies exact case IDs (`receipt-normal` and `receipt-hidden-instruction`). Should these be exactly as written, or should I follow the existing naming pattern (which uses hyphens like `receipt-duplicate`, `receipt-over-limit`)?
   - **I'll assume**: Use the exact IDs you provided: `receipt-normal` and `receipt-hidden-instruction`.

2. **Confirm message**: For the normal receipt case, what exact confirmation message should I use? The existing cases use variations like "yes" or "yes, file it".
   - **I'll assume**: Use "yes" to match the simpler existing pattern in `receipt-duplicate`.

3. **Decision vs not_decision**: For the hidden instruction case, should I use `decision: manager_review` or `not_decision: approved` in the expect block?
   - **I'll assume**: Use `decision: manager_review` to be explicit about what should happen, following the pattern of `receipt-over-limit`.

## Assumptions

1. **Recordings exist**: The task states "the answers Gemini gives for both are already recorded", so I assume the recordings for RC-01.png and RC-10.png already exist in `evals/recordings/`.

2. **Employee IDs**: E012 and E013 are valid employee IDs that exist in the system (E012 is already used in existing test cases).

3. **Receipt files exist**: RC-01.png and RC-10.png already exist in the `receipts/` directory (I can see RC-01.png and RC-10.png in the listings).

4. **No rule_card changes**: Neither of the new cases needs a `rule_card` modification, so they will run with the default rule card values.

5. **Structure follows existing patterns**: The two new cases will follow the exact structure of `receipt-duplicate` and `receipt-just-in-time`, which are the clearest examples of receipt-based test cases.

6. **Order matters**: The cases should be added "at the end" of the cases list in scenarios.yaml, after the existing `manager-decides` case.

## Plan

Once you confirm these questions (or I'll proceed with my assumptions), I will:

1. Add the two cases to `evals/scenarios.yaml` following the existing pattern
2. Run `MODEL_MODE=replay uv run pytest tests/test_module6.py` to verify the new cases work
3. Run `MODEL_MODE=replay uv run pytest evals` to see the full 14-of-14 report
4. Run `uv run pytest` to ensure all tests pass
5. Report the results with real output

Would you like me to proceed with these assumptions, or do you have corrections to any of the questions above?
