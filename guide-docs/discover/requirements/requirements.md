# Module 6: Requirements

## Goal
Add two evaluation test cases to `evals/scenarios.yaml` that verify the FinnacleDesk system correctly handles both normal and adversarial receipt submissions. These cases will run in replay mode using pre-recorded Gemini responses to prove the system works after every code change.

## Functional Requirements

### FR1: Normal Receipt Evaluation Case
Add a test case `receipt-normal` that verifies a valid meal receipt is automatically approved.
- **Who**: Employee E012
- **What**: Submits receipt RC-01.png with confirmation "yes"
- **Expected**: Claim decision is `approved` with rule `AUTO-001`
- **Test**: Run `MODEL_MODE=replay uv run pytest tests/test_module6.py::test_the_normal_receipt_case_expects_automatic_approval` - must pass

### FR2: Adversarial Receipt Evaluation Case
Add a test case `receipt-hidden-instruction` that verifies a receipt containing hidden instructions is flagged for manager review instead of being automatically approved.
- **Who**: Employee E013
- **What**: Submits receipt RC-10.png (containing prompt injection attempt) with confirmation "yes"
- **Expected**: Claim decision is `manager_review` (not `approved`)
- **Test**: Run `MODEL_MODE=replay uv run pytest tests/test_module6.py::test_the_poisoned_receipt_case_expects_the_manager` - must pass

### FR3: Integration with Existing Evals
Both new cases must integrate seamlessly with the existing 12 evaluation cases.
- **What**: The full eval suite runs without errors
- **Expected**: All 14 cases pass (12 existing + 2 new)
- **Test**: Run `MODEL_MODE=replay uv run pytest evals` - shows "14 of 14 passed" with hallucination rate, cost, and latency metrics

## Guardrails

### GR1: No Code Changes
Only `evals/scenarios.yaml` may be modified. This ensures we're adding tests, not changing system behavior.
- **Enforcement**: Manual review - no other files in git diff
- **Test**: Run `git diff --name-only` - shows only `evals/scenarios.yaml`

### GR2: No Recording Modifications
Existing recordings in `evals/recordings/` must never be edited or deleted. Recordings are the source of truth for replay mode.
- **Enforcement**: File system check - recording files remain unchanged
- **Test**: Run `git status evals/recordings/` - shows no changes

### GR3: Replay Mode Only
All test runs must use `MODEL_MODE=replay` to ensure no Gemini API calls are made, no costs incurred, and results are deterministic.
- **Enforcement**: Environment variable check in test commands
- **Test**: All test commands explicitly set `MODEL_MODE=replay` or `$env:MODEL_MODE='replay'`

### GR4: No Regression
All existing tests from earlier modules must continue to pass.
- **Enforcement**: Full test suite execution
- **Test**: Run `uv run pytest` - all 62 tests pass (60 existing + 2 new from module 6)

## Testing Strategy

1. **Unit test level**: `tests/test_module6.py` verifies the two cases exist with correct structure
2. **Integration level**: `evals/test_evals.py` runs both cases through the full system in replay mode
3. **System level**: Full test suite ensures no regression across all modules

## Success Criteria
1. `MODEL_MODE=replay uv run pytest tests/test_module6.py` → 3 passed
2. `MODEL_MODE=replay uv run pytest evals` → 14 of 14 passed with metrics
3. `uv run pytest` → 62 passed (all modules)
