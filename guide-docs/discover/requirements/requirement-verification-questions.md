# Requirements Verification Questions — Module 4

## Question 1: Vendor normalization in duplicate detection
When comparing vendors to detect duplicates, should we normalize other differences besides capitals and extra spaces?

**A.** Only normalize capitals and spaces (as specified: "CAFE AROMA" matches "Cafe  Aroma")  
**B.** Also normalize punctuation (e.g., "Café Aroma" matches "Cafe Aroma")  
**C.** Also normalize common abbreviations (e.g., "Cafe" matches "Café" matches "Coffee Shop")  
**D.** Other (please describe)

**Recommended:** A — The docstring specifies "ignoring capitals and extra spaces" only. Adding more normalization could match vendors that are actually different businesses.

[Answer]:A,
The given rules say that to compare vendors regards to capital or extra spaces 
---

## Question 2: Check order and early termination
Should `decide_claim()` check all three rules even after finding a failure, or stop at the first failed rule?

**A.** Check all three rules and populate all checks in the result, regardless of failures  
**B.** Stop at the first failure and only return checks up to that point  
**C.** Check duplicates first (FIN-008), then deadline (FIN-003), then meal limit (FIN-001), stopping on first failure  
**D.** Other (please describe)

**Recommended:** A — The tests expect all three checks in the `checks` list (`["FIN-001", "FIN-003", "FIN-008"]`), and the result shows which checks passed and which failed. This gives the manager full information if they need to review.

[Answer]:A-Its written in the documentation that check all three rules and populate all checks in the result,regardless of failures

---

## Question 3: Date comparison for FIN-003
How should we handle the date comparison for the 30-day deadline?

**A.** expense_date must be >= (today - 30 days): exactly 30 days old passes, 31 days fails  
**B.** The difference between today and expense_date must be < 30: 29 days passes, 30 days fails  
**C.** The difference must be <= 30: 30 days passes, 31 days fails  
**D.** Other (please describe)

**Recommended:** C — The test `test_thirty_days_old_passes` expects expense_date "2026-11-09" to pass with today "2026-12-09", which is exactly 30 days. The test `test_thirty_one_days_old_is_refused_by_fin_003` expects "2026-11-08" (31 days) to fail. So the rule is: age <= 30 days passes.

[Answer]:C-Its given that all differences must be less than or equal to 30 and at 31 days it must fail

---

## Question 4: Handling missing or malformed data
If the claim has unexpected data (missing fields, expense_date as text instead of a date object), should `decide_claim()` raise an error or return manager_review?

**A.** Raise an error (ValueError or TypeError) — the caller must provide clean data  
**B.** Return manager_review with decided_by "" — treat bad data as "not clearly fine"  
**C.** Try to convert date strings to date objects, raise error only if conversion fails  
**D.** Other (please describe)

**Recommended:** A — The docstring says the function is "plain Python" and receives structured arguments. The tests provide clean data. If the upstream code (`claim_decision.py`) passes bad data, that's a bug in the caller, not something to silently handle. Raising an error makes bugs visible.

[Answer]:A — The docstring says the function is "plain Python" and receives structured arguments.

---

## Question 5: What goes in the "checked" field for each check?
Each check needs a `"checked"` field describing what was compared. How detailed should this be?

**A.** Short and factual: `"₹2,600 against limit ₹2,500"` for FIN-001, `"31 days old, max 30"` for FIN-003, `"vendor 'Cafe Aroma' on 2026-12-07"` for FIN-008  
**B.** Very detailed with all data: include employee_id, grade, full rules dict  
**C.** Minimal: just the rule name, let the passed field speak for itself  
**D.** Other (please describe)

**Recommended:** A — The test `test_each_check_says_what_was_compared` expects `check["checked"]` to be a truthy string. Short, factual descriptions give the manager or auditor what they need without clutter. Looking at `claim_decision.py`, the desk's checks use this style too.

[Answer]: Short, factual "checked" descriptions

---

## Question 6: Assumptions I'm making

Based on the code and tests, I'm assuming:

1. **The `claim` dict always has these keys:** `employee_id`, `grade`, `vendor`, `expense_date`, `amount`. The tests construct them this way, and the docstring lists them.

2. **`expense_date` in the claim is a string** (like `"2026-12-07"`) that I need to parse into a `date` object for comparison with `today`.

3. **`earlier_claims` list items have `vendor` (string) and `expense_date` (string)** based on how `claims_store` and `claim_decision.py` work.

4. **The `checks` list must contain exactly three checks** in the order FIN-001, FIN-003, FIN-008, as the first test expects `[c["rule_id"] for c in result["checks"]] == ["FIN-001", "FIN-003", "FIN-008"]`.

5. **A claim with an unknown grade (empty string `""`) goes to manager_review**, not approval, as seen in `test_no_known_limit_for_the_grade_goes_to_the_manager`.

6. **Vendor comparison is case-insensitive and strips/collapses whitespace,** so "Cafe  Aroma " becomes "cafe aroma" for the lookup set.

Do any of these assumptions need correction?

[Answer]:no
