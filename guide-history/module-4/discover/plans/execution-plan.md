# Execution Plan — Module 4: Claim Decision in Code

## Files to Change
1. **`claim_rules.py`** — Fill in the `decide_claim()` function body (currently raises `NotImplementedError`)

## Files to Add
None. The locked tests in `tests/test_module4.py` are sufficient.

## Implementation Order

### Step 1: Parse and Normalize Input Data
- Parse `claim["expense_date"]` from string to `datetime.date` object
- Build a set of normalized (vendor, date) tuples from `earlier_claims`:
  - Normalize vendor: lowercase, collapse multiple spaces to single space, strip leading/trailing space
  - Parse `expense_date` from string to `datetime.date`
- Extract the meal limit for the claim's grade from `rules["meal_limit"]`

### Step 2: Run the Three Checks
Execute checks in order FIN-001, FIN-003, FIN-008, collecting results:

**FIN-001 (Meal Limit):**
- Check if the grade has a known limit in `rules["meal_limit"]`
- If limit exists, check if `claim["amount"] <= limit`
- Record: rule_id, name, what was checked (amount vs limit), passed (True/False)

**FIN-003 (Deadline):**
- Calculate age in days: `(today - expense_date).days`
- Check if age <= `rules["max_age_days"]`
- Record: rule_id, name, what was checked (age vs max), passed (True/False)

**FIN-008 (Duplicate):**
- Normalize the claim's vendor
- Check if `(normalized_vendor, expense_date)` exists in the earlier claims set
- Record: rule_id, name, what was checked (vendor and date), passed (True/False)

### Step 3: Determine Decision and Decided_by
Apply priority rules:
1. If FIN-008 fails (duplicate): `decision = "refused"`, `decided_by = "FIN-008"`
2. Else if FIN-003 fails (late): `decision = "refused"`, `decided_by = "FIN-003"`
3. Else if FIN-001 fails (over limit or no limit): `decision = "manager_review"`, `decided_by = ""`
4. Else all pass: `decision = "approved"`, `decided_by = "AUTO-001"`

### Step 4: Return Structured Result
Return dict with keys: `decision`, `decided_by`, `checks`

## Tests to Run
1. **Unit tests:** `uv run pytest tests/test_module4.py` — must pass all 11 tests
2. **Regression tests:** `uv run pytest` — must pass all earlier module tests
3. **Integration test:** `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012` — must show "Approved automatically (AUTO-001)"
4. **Code quality:** `uv run check.py` — must pass all checks

## What We Will Not Do
- Modify any of the given files (`claim_decision.py`, `tests/test_module4.py`, etc.)
- Add logging or print statements in `decide_claim()` (keep it pure)
- Implement additional rules beyond FIN-001, FIN-003, FIN-008
- Create extra test files (the locked tests are comprehensive)
- Add type hints beyond what already exists (the function signature is given)
