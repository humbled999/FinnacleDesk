# Module 5: Code Generation Plan

## Step 1: Import required modules
- [x] Add `import hmac` at the top of `links.py`
- [x] Add `import hashlib` at the top of `links.py`
- [x] Add `import re` at the top of `links.py` (for claim ID pattern validation)

## Step 2: Implement `sign()` function
- [x] Remove the `raise NotImplementedError` line
- [x] Encode the payload string to UTF-8 bytes
- [x] Create HMAC using `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Return the hexadecimal digest in lowercase using `.hexdigest()`

## Step 3: Implement `make_token()` function
- [x] Remove the `raise NotImplementedError` line
- [x] Build the payload string: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(payload, key)` to get the signature
- [x] Return the complete token: `f"{payload}.{signature}"`

## Step 4: Implement `check_token()` function
- [x] Remove the `raise NotImplementedError` line
- [x] Split the token by dots and check there are exactly 4 parts
- [x] If not 4 parts, return `("invalid", "", "")`
- [x] Extract claim_id, decision, expiry_str, and signature from the parts
- [x] Validate claim_id matches pattern `^EXP-\d+$` using regex
- [x] Validate decision is either `"approve"` or `"reject"`
- [x] Validate expiry_str is all digits (use `.isdigit()`)
- [x] Validate signature is exactly 64 characters and all are hex digits (0-9a-f)
- [x] If any validation fails, return `("invalid", "", "")`
- [x] Rebuild the payload from the first three parts: `f"{claim_id}.{decision}.{expiry_str}"`
- [x] Compute the expected signature using `sign(payload, key)`
- [x] Compare signatures using `hmac.compare_digest(signature, expected_signature)`
- [x] If signatures don't match, return `("invalid", "", "")`
- [x] Convert expiry_str to int and check if `now >= expires_at`
- [x] If expired, return `("expired", claim_id, decision)`
- [x] Otherwise return `("ok", claim_id, decision)`

## Step 5: Implement `record_decision()` function
- [x] Remove the `raise NotImplementedError` line
- [x] Execute UPDATE statement: `UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = ?`
- [x] Parameters: `(new_status, "manager", claim_id, "manager_review")`
- [x] Get the cursor from the execute call
- [x] Get the row count using `cursor.rowcount`
- [x] Return `True` if rowcount == 1, `False` otherwise (use `cursor.rowcount == 1`)
- [x] Do not call `conn.commit()`

## Step 6: Run tests
- [x] Run `uv run pytest tests/test_module5.py -v` to verify all Module 5 tests pass
- [x] Run `uv run pytest` to ensure all earlier tests still pass

## Step 7: Integration testing
- [x] Run `uv run approvals.py list` to check for waiting claims with links
- [x] If no claims waiting and none were shown earlier, file RC-10 as E013
- [x] Copy one Approve link from the list output
- [x] Run `uv run approvals.py decide "<approve_link>"` and verify "Decision recorded: approved"
- [x] Run the same decide command again and verify "Decision already recorded"
- [x] Run `uv run check.py` and verify all checks pass

## Step 8: Write test report
- [x] Document all test results with actual quoted output
- [x] Verify against the Code and test run checklist in `checklists/module-5.md`
