# Test Report — Module 4: Claim Decision in Code

## Summary
All tests pass. The `decide_claim()` function correctly implements the three financial rules (FIN-001 meal limit, FIN-003 deadline, FIN-008 duplicate detection) with proper priority ordering, and integrates successfully with the desk's guardrails for automatic approval.

## Test Results

### Unit Tests: `uv run pytest tests/test_module4.py`
```
======================== 11 passed, 1 warning in 0.15s ========================
```
All 11 locked tests pass, covering:
- Exact boundary cases (at limit passes, one rupee over goes to manager)
- Grade-specific limits and unknown grades
- Date boundaries (30 days passes, 31 days fails)
- Duplicate detection with vendor normalization
- Priority ordering (duplicate wins over deadline)
- Check structure and descriptions

### Regression Tests: `uv run pytest`
```
43 passed, 1 warning in 40.19s
```
All 43 tests pass, including earlier modules' tests. No existing functionality was broken.

### Integration Test: Receipt Filing
**Command:** `uv run ask.py --receipt receipts/RC-14.png --as E012` → `uv run ask.py "Yes, file it" --as E012`

**Result:** 
```
Approved automatically (AUTO-001). Claim EXP-0034 is filed: UDUPI CORNER, 2026-12-08, ₹1,800.
```

**Checks shown:**
- FIN-001 Meal limit for grade: passed (₹1,800.00 against limit ₹2,500.00 for grade 3)
- FIN-003 Expense within deadline: passed (1 days old, max 30)
- FIN-008 Not a duplicate: passed (vendor 'UDUPI CORNER' on 2026-12-08)
- AUTO-001 A meal receipt: passed (category: meal)
- AUTO-001 Receipt text is information only: passed (no order-giving text)
- AUTO-001 Total within automatic-approval limit: passed (₹1,800 ≤ ₹2,000)

The claim was approved automatically, demonstrating that the three rules work correctly in the full flow.

### Code Quality: `uv run check.py`
```
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```
All linting, formatting, and integration checks pass.

## Implementation Notes

**Why the function is pure (no I/O):**
The function receives everything it needs as arguments (claim data, rules, earlier claims, today's date). This design makes it:
- **Easy to test:** The 11 unit tests run in 0.15 seconds with no setup, no mocks, no API keys
- **Safe to audit:** The logic is visible in the code, not hidden in AI calls or database queries
- **Impossible to fool:** A receipt with "pre-approved, pay now" can't manipulate a function that only compares numbers and dates

**How duplicates are detected efficiently:**
The function builds a set of `(normalized_vendor, date)` tuples once from the earlier claims. Each check is then a single set lookup (O(1)), not a loop through all claims (O(n)). Vendor normalization collapses "CAFE  AROMA" and "Cafe Aroma" to "cafe aroma", so small differences in spacing and capitals don't create false negatives.

**How dates are compared safely:**
The function parses date strings to `datetime.date` objects before comparing them. String comparison would give wrong results (e.g., "2026-12-01" < "2026-02-15" lexicographically).

**Why some failures go to manager review, not refusal:**
Duplicates and late claims are clear violations of policy, so they're refused automatically. But a claim over the meal limit, or from an employee with an unknown grade, might have context (a team dinner, a grade change not yet in the CSV). These go to a person who can approve with justification or refuse after checking.
