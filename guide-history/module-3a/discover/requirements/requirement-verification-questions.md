# Requirement verification questions — Module 3a

These questions clarify how the claims tool should work, especially around security and data handling. Each has options A–D and a last "Other"; mark your choice on the `[Answer]:` line.

---

## Question 1: What should the tool return when there is no asker_id in the request's _meta?

**Options:**
- A. Return an empty list (treat it like an unknown employee)
- B. Raise an error that says the asker is missing
- C. Return all claims (default behavior)
- D. Log a warning and return an empty list

**Recommended:** B — raise an error that says the asker is missing. The locked test `test_a_call_with_no_asker_is_refused` expects this: it checks `result.isError` and that the error message contains "asker". This is a security requirement — a call without authentication must fail loudly, not silently.

**Why:** A missing asker means something is broken in the desk's setup. Returning an empty list would hide the problem. The error ensures the desk never accidentally calls the tool without authentication.

[Answer]: 

---

## Question 2: What does "newest first" mean for sorting claims?

**Options:**
- A. Sort by expense_date descending (most recent expense first)
- B. Sort by submitted_on descending (most recently submitted first)
- C. Sort by claim_id descending (highest claim number first)
- D. Sort by expense_date ascending (oldest expense first)

**Recommended:** A — sort by expense_date descending. The test `test_claims_come_newest_first` for E012 expects `["EXP-0031", "EXP-0027"]` in that order. Looking at the CSV: EXP-0031 has expense_date 2026-12-02, EXP-0027 has 2026-11-20. So EXP-0031 (newer expense) comes first.

**Why:** "Newest first" in the context of expenses means the most recent expense date, not submission date. Users care about when they spent the money, not when they filed the claim.

[Answer]: 

---

## Question 3: Should the tool return all CSV fields, or only some?

**Options:**
- A. All fields: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on
- B. Only the fields the AI needs: claim_id, expense_date, amount, status
- C. All fields except internal ones like decided_by
- D. All fields, but rename some (e.g., expense_date → date)

**Recommended:** A — all CSV fields. The locked test `test_each_claim_has_the_described_fields` checks for 8 specific fields: claim_id, employee_id, expense_date, vendor, category, amount, status, submitted_on. It doesn't check decided_by, but returning all fields is simpler and gives the AI more context.

**Why:** The test explicitly checks for these 8 fields. The tool description should document all returned fields so the AI knows what data is available.

[Answer]: 

---

## Question 4: What should the tool return for an unknown employee (e.g., E999)?

**Options:**
- A. Raise an error "Employee E999 not found"
- B. Return an empty list `[]`
- C. Return None
- D. Raise an error "No claims found for E999"

**Recommended:** B — return an empty list `[]`. The locked test `test_an_unknown_employee_gets_no_claims` expects `claims_for("E999") == []`. An employee with zero claims is not an error condition; they just don't have any expenses yet.

**Why:** Distinguishing between "unknown employee" and "employee with no claims" would require checking against employees.csv, which adds complexity. Returning an empty list for both cases is simpler and matches what the test expects.

[Answer]: 

---

## Question 5: How should the tool describe dates and amounts in its docstring for the AI model?

**Options:**
- A. "dates in YYYY-MM-DD format, amounts in rupees (numeric)"
- B. "dates as strings, amounts as numbers"
- C. "dates in ISO format, amounts as integers in INR"
- D. Don't specify — let the AI figure it out from the data

**Recommended:** A — "dates in YYYY-MM-DD format, amounts in rupees (numeric)". The module rules say "Write the tool's description for the AI model: what it returns, each field and its format (dates as YYYY-MM-DD, amounts in rupees)." Being explicit helps the AI format its responses correctly.

**Why:** The AI needs to know the data format to interpret and present it correctly to users. Saying "YYYY-MM-DD" and "rupees" is clearer than generic terms like "ISO format" or "INR."

[Answer]: 

---

## Question 6: Should the tool validate that the CSV file exists before reading it?

**Options:**
- A. Yes — check if the file exists and raise a helpful error if not
- B. No — let Python's file reading raise FileNotFoundError
- C. Yes — check and log a warning, then return an empty list
- D. Yes — check and create the file if missing

**Recommended:** B — let Python raise FileNotFoundError. If the CSV file is missing, something is seriously wrong with the deployment, and the natural Python error is clear enough. The MCP runtime will catch it and return an error result.

**Why:** Adding file existence checks is defensive programming that isn't required. The CSV file is test data that's always present. If it's missing in production, the error should be obvious.

[Answer]: 

---

## Assumptions I'm making

1. **The CSV files are in the correct location:** `data/expense_claims.csv` relative to the server.py file (or the project root). The path `Path("data/expense_claims.csv")` will work from the MCP server's working directory.

2. **CSV data is well-formed:** No missing fields, no malformed dates, amounts are numeric strings that can be parsed. The synthetic data in the given files is clean.

3. **The tool returns JSON:** The return type is `str` (JSON-encoded), following the pattern of `search_handbook` which returns `json.dumps(...)`.

4. **The Pydantic model for empty inputs:** Use `class GetMyExpenseClaimsInput(BaseModel): pass` with no fields, or even simpler, use `Context` as the only parameter (no Annotated input parameter).

5. **The tool description is the docstring:** FastMCP reads the function's docstring as the tool description that the AI model sees. It should be written for the model, not for developers.

6. **Standard error logging works:** The module rules say "Log to standard error only." Using Python's `logging.info()` already logs to stderr by default (if configured that way), or we can use `sys.stderr` explicitly.

7. **The decided_by field can be empty:** The CSV shows `decided_by` is empty for pending claims (EXP-0033). The JSON should represent this as an empty string or None.

8. **Multiple claims per employee are possible:** E012 has two claims (EXP-0031 and EXP-0027). The tool should return all of them in a list.

