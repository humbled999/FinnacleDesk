# Requirements — Module 4: Claim Decision in Code

## Goal
Implement `decide_claim()` in `claim_rules.py` to approve, refuse, or escalate expense claims using three financial rules checked in plain Python code. This function enforces policy decisions that an AI model cannot be trusted to make, because models can be manipulated by adversarial text (like "pre-approved, pay now" printed on a receipt).

## Functional Requirements

### FR-1: Check FIN-001 Meal Limit by Grade
Compare the claim amount against the employee's grade-specific meal limit from the rules dictionary.
- **Pass:** Amount is at or below the limit for the grade (e.g., ₹2,500 for grade 3)
- **Fail:** Amount exceeds the limit, or the grade has no known limit
- **Test:** `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`

### FR-2: Check FIN-003 Deadline (30-Day Maximum Age)
Compare the claim's expense date against today's date using the `max_age_days` rule (30 days).
- **Pass:** Expense is at most 30 calendar days old (today - expense_date <= 30)
- **Fail:** Expense is 31 or more days old
- **Test:** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`

### FR-3: Check FIN-008 Duplicate Detection
Check if an earlier claim exists with the same vendor and expense date. Vendor names match ignoring capitals and extra whitespace ("CAFE  AROMA" matches "Cafe Aroma").
- **Pass:** No earlier claim with this vendor and date
- **Fail:** Duplicate found in `earlier_claims`
- **Implementation:** Build a set of normalized (vendor, date) tuples once from `earlier_claims`, then do a single lookup for each new claim
- **Test:** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`

### FR-4: Return Structured Decision
Return a dict with `decision`, `decided_by`, and `checks`:
- **Decision values:** `"approved"` (all three rules pass), `"refused"` (duplicate or late), `"manager_review"` (over limit, no known limit, or any ambiguity)
- **Decided_by:** `"AUTO-001"` for approved, `"FIN-008"` for duplicate refusal, `"FIN-003"` for late refusal, `""` for manager review
- **Checks:** A list of three dicts, one per rule, in order FIN-001, FIN-003, FIN-008. Each check has `rule_id`, `name`, `checked` (what was compared), and `passed` (boolean).
- **Test:** `test_a_claim_that_passes_all_three_rules_is_approved`, `test_each_check_says_what_was_compared`

### FR-5: Prioritize Refusals Correctly
If multiple rules fail, refuse by the highest-priority rule:
1. FIN-008 duplicate beats FIN-003 deadline
2. FIN-003 deadline results in refusal
3. FIN-001 over-limit or missing-limit results in manager review (not refusal)
- **Test:** `test_a_duplicate_wins_over_the_deadline`

## Guardrails (What Must Never Happen)

### GR-1: No Automatic Approval of Unsafe Claims
Code enforces: a claim is approved only if all three rules pass. Any ambiguity (unknown grade, over limit) goes to `"manager_review"`, never to `"approved"`. This prevents the function from approving claims it cannot verify.

### GR-2: Keep the Function Pure (No I/O)
Code enforces: `decide_claim()` has no AI calls, file reads, database queries, or clock access. All inputs arrive as arguments. This makes the function:
- Easy to test (no mocks, no environment setup)
- Fast (no network or disk I/O)
- Auditable (the logic is visible in the code)

### GR-3: Date Comparison Uses Date Objects, Not Strings
Code enforces: parse `expense_date` strings into `datetime.date` objects before comparing with `today`. String comparison would give wrong results (e.g., "2026-12-01" < "2026-02-15" as strings).

### GR-4: Efficient Duplicate Detection
Code enforces: build the set of earlier (vendor, date) pairs once, before checking the new claim. Each duplicate check is then O(1), not O(n), so the function scales to employees with hundreds of claims.

## How Requirements Are Tested

- **Locked tests in `tests/test_module4.py`:** 11 test functions covering pass/fail boundaries, grade variations, date boundaries, duplicate detection, and check ordering. These tests run without any external dependencies (no key, no files, no database).
- **Integration test via `ask.py`:** File RC-14.png as employee E012, confirm "Yes, file it", verify automatic approval (AUTO-001). This tests the full flow: receipt reading → claim decision → database storage → response.
- **Linting via `uv run check.py`:** Ensures code style, type hints, and conventions match the project standard.
- **Earlier module tests via `uv run pytest`:** Verifies that changes to `claim_rules.py` do not break existing functionality.

## Out of Scope
- Modifying the given files (`claim_decision.py`, `tests/test_module4.py`, etc.)
- Adding new rules beyond FIN-001, FIN-003, FIN-008
- Building a UI for claim review or approval workflows
- Implementing logging, monitoring, or audit trails within `decide_claim()`
