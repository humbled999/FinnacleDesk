# Module 5 Requirements: Signed Links and "First Click Wins"

## Goal
Enable managers to approve or reject expense claims through secure, time-limited links. Each link is cryptographically signed so it cannot be forged or altered, and the first decision recorded is final—duplicate or competing clicks change nothing.

## Functional Requirements

**FR1: Sign a payload with HMAC-SHA256**
- `sign(payload, key)` returns the HMAC-SHA256 of the payload (UTF-8 bytes) using the secret key, as 64 lowercase hexadecimal characters.
- The signature is computed using Python's `hmac` and `hashlib` modules.

**FR2: Create a signed token**
- `make_token(claim_id, decision, expires_at, key)` returns a token in the form `claim_id.decision.expires_at.signature`.
- The signature covers the first three parts joined by dots: `"claim_id.decision.expires_at"`.
- Example: `"EXP-0035.approve.1800172800.c4cc7040613084bd8ff103de8d4a19e38484fc1427fd9ca78c7308e21764bf9c"`

**FR3: Validate and check a token**
- `check_token(token, key, now)` returns `(outcome, claim_id, decision)` where outcome is `"ok"`, `"invalid"`, or `"expired"`.
- **Invalid** if any of these fail:
  - Token format is not four dot-separated parts
  - Claim ID doesn't match pattern `EXP-` followed by digits
  - Decision is not `"approve"` or `"reject"`
  - Expiry is not all digits
  - Signature is not exactly 64 hexadecimal characters
  - Signature doesn't match the recomputed HMAC
- **Expired** if the token is well-formed and correctly signed, but `now >= expires_at`.
- **OK** if the token is well-formed, correctly signed, and not expired.
- For `"invalid"`, return empty strings for claim_id and decision: `("invalid", "", "")`.
- For `"expired"`, return the parsed claim_id and decision: `("expired", "EXP-0035", "approve")`.

**FR4: Record the decision atomically**
- `record_decision(conn, claim_id, new_status)` records the manager's decision only if the claim is still waiting (`status = 'manager_review'`).
- Uses one UPDATE statement: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`.
- Returns `True` if the UPDATE changed a row (this click was first), `False` if it changed zero rows (already decided).
- Does not commit; the caller manages the transaction.

## Guardrails

**G1: Signatures cannot be forged**
- Every token's signature is validated by recomputing the HMAC with the secret key and comparing it to the token's signature using `hmac.compare_digest()`, never `==`. This prevents timing attacks where an attacker measures comparison time to learn partial signature values.
- Changing even one character in the claim_id, decision, or expiry breaks the signature and makes the token invalid.

**G2: Only the first click counts**
- The WHERE clause `status = 'manager_review'` ensures that only a claim still waiting can be decided. If two clicks arrive simultaneously, the database's atomicity guarantees exactly one will change the row.
- No separate read-then-write: the UPDATE's row count is the authority on whether this click was first.

**G3: Transaction safety**
- `record_decision()` performs only the UPDATE; it never starts, commits, or rolls back a transaction. The caller (`approvals.py`) owns transaction control. This keeps responsibility clear and allows the caller to combine the decision with other writes (like updating `approval_requests`) atomically.

**G4: Secret key never leaves approvals.py**
- The secret key is loaded only by `approvals.py` and passed to the functions. The functions never print, log, or store it. The key file `data/approval.key` is already in `.gitignore`.

## Testing

**Test FR1:** `test_the_signature_is_hmac_sha256_in_hex`
- `sign("EXP-0035.approve.1800172800", KEY)` returns the expected 64-character hex string.
- Different inputs or keys produce different signatures.
- All signature characters are `0-9a-f`.

**Test FR2:** `test_a_good_link_works`
- `make_token("EXP-0035", "approve", LATER, KEY)` returns a token starting with `"EXP-0035.approve."` with three dots.
- `check_token(token, KEY, NOW)` returns `("ok", "EXP-0035", "approve")`.

**Test FR3 (invalid):** `test_a_changed_letter_is_refused`, `test_a_link_signed_with_another_key_is_refused`, `test_a_badly_formed_token_is_refused`
- Changing any part of a valid token makes it invalid.
- A token signed with a different key is invalid.
- Malformed tokens (missing parts, wrong decision, nonsense) return `("invalid", "", "")`.

**Test FR3 (expired):** `test_an_expired_link_is_refused`
- A token with `expires_at < now` returns `("expired", claim_id, decision)`.
- A token with `expires_at == now` also returns `"expired"`.

**Test FR4:** `test_the_first_click_records_the_decision`, `test_a_second_click_changes_nothing`, `test_a_claim_that_is_not_waiting_is_never_changed`
- First call to `record_decision()` returns `True` and updates `status` and `decided_by`.
- Second call returns `False` and changes nothing.
- Calling `record_decision()` on a claim not in `'manager_review'` returns `False` and changes nothing.

**Integration tests:**
- `uv run approvals.py list` shows waiting claims with valid links.
- `uv run approvals.py decide "<link>"` prints "Decision recorded: approved" on first use, "Decision already recorded" on second use.
- `uv run check.py` passes all project checks.
