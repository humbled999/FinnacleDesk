# Module 5 Execution Plan

## Files to Change

### 1. `links.py` (modify)
Fill in the four empty functions:

1. **`sign(payload, key)`**
   - Import `hmac` and `hashlib` at the top of the file
   - Compute HMAC-SHA256 of payload (as UTF-8 bytes) with the key
   - Return the digest as lowercase hexadecimal (64 characters)

2. **`make_token(claim_id, decision, expires_at, key)`**
   - Build the payload: `f"{claim_id}.{decision}.{expires_at}"`
   - Call `sign(payload, key)` to get the signature
   - Return `f"{payload}.{signature}"`

3. **`check_token(token, key, now)`**
   - Parse the token into four parts by splitting on dots
   - Validate the format:
     - Exactly four parts
     - Claim ID matches pattern `EXP-\d+` (using regex)
     - Decision is `"approve"` or `"reject"`
     - Expiry is all digits
     - Signature is exactly 64 hex characters
   - If any validation fails, return `("invalid", "", "")`
   - Recompute the signature for the first three parts
   - Compare using `hmac.compare_digest()` (not `==`)
   - If signatures don't match, return `("invalid", "", "")`
   - Check expiry: if `now >= int(expiry)`, return `("expired", claim_id, decision)`
   - Otherwise return `("ok", claim_id, decision)`

4. **`record_decision(conn, claim_id, new_status)`**
   - Execute one UPDATE: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
   - Get the row count from the cursor
   - Return `True` if row count is 1 (first click), `False` if 0 (already decided)
   - Do not commit

## Tests to Write

No new test files needed. The module's tests are in `tests/test_module5.py` (locked, not to be changed).

## Tests to Run

1. `uv run pytest tests/test_module5.py` — verify all Module 5 tests pass
2. `uv run pytest` — ensure earlier modules' tests still pass
3. `uv run approvals.py list` — verify a claim is waiting with links (or quote earlier output if already decided)
4. `uv run approvals.py decide "<approve_link>"` — verify "Decision recorded: approved" message
5. Run the same decide command again — verify "Decision already recorded" message
6. `uv run check.py` — verify all project checks pass

## What We Will Not Do

- Not changing any given files: `approvals.py`, `approval_pages.py`, or `tests/test_module5.py`
- Not adding logging or printing inside the four functions
- Not adding extra validation beyond what the requirements specify
- Not creating any additional test files (unless we find a gap during testing, then we'd add it in a separate file)
- Not modifying the transaction handling (the caller manages BEGIN/COMMIT/ROLLBACK)
