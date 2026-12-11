# Code Generation Plan — Module 4: Claim Decision in Code

## Implementation Steps

- [x] **Step 1:** Create helper function `_normalize_vendor(vendor: str) -> str` that converts vendor name to lowercase and collapses whitespace (multiple spaces become one, strip edges)

- [x] **Step 2:** Parse `claim["expense_date"]` string to `datetime.date` object using `datetime.strptime()` with format `"%Y-%m-%d"`

- [x] **Step 3:** Build the duplicate-detection set by iterating through `earlier_claims`:
  - For each earlier claim, normalize its vendor
  - Parse its expense_date string to date object
  - Add tuple `(normalized_vendor, date_obj)` to a set

- [x] **Step 4:** Extract the meal limit for the claim's grade from `rules["meal_limit"].get(claim["grade"])` (returns None if grade not found)

- [x] **Step 5:** Initialize empty list `checks = []` to collect the three check results

- [x] **Step 6:** Implement FIN-001 check (Meal Limit):
  - Determine if limit exists for the grade
  - Check if `claim["amount"] <= limit` (only if limit exists)
  - Append check dict with rule_id="FIN-001", name="Meal limit for grade", checked="{amount} against limit {limit} for grade {grade}", passed=True/False

- [x] **Step 7:** Implement FIN-003 check (Deadline):
  - Calculate `age_days = (today - expense_date).days`
  - Check if `age_days <= rules["max_age_days"]`
  - Append check dict with rule_id="FIN-003", name="Expense within deadline", checked="{age_days} days old, max {max_age_days}", passed=True/False

- [x] **Step 8:** Implement FIN-008 check (Duplicate):
  - Normalize the new claim's vendor
  - Check if `(normalized_vendor, expense_date)` exists in the earlier claims set
  - Append check dict with rule_id="FIN-008", name="Not a duplicate", checked="vendor '{vendor}' on {date}", passed=True/False

- [x] **Step 9:** Determine `decision` and `decided_by` based on priority:
  - If FIN-008 passed is False: decision="refused", decided_by="FIN-008"
  - Elif FIN-003 passed is False: decision="refused", decided_by="FIN-003"
  - Elif FIN-001 passed is False: decision="manager_review", decided_by=""
  - Else all passed: decision="approved", decided_by="AUTO-001"

- [x] **Step 10:** Return dict with keys `decision`, `decided_by`, `checks`

- [x] **Step 11:** Remove the `raise NotImplementedError(...)` line from the function

- [x] **Step 12:** Run `uv run pytest tests/test_module4.py` and verify all 11 tests pass

- [x] **Step 13:** Run `uv run pytest` and verify all earlier module tests still pass

- [x] **Step 14:** Run integration test: `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012`, verify approval (AUTO-001)

- [x] **Step 15:** Run `uv run check.py` and verify all checks pass
