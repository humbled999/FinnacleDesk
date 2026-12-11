# Module 5: Requirement Verification Questions

These questions clarify the security and behavior requirements before writing code.

## Q1: Token expiry boundary
When checking if a token is expired, should a token with `expires_at` exactly equal to `now` be considered expired or still valid?

**Options:**
- **A. Expired (recommended)** — The token expires at the timestamp, not after it. Simpler boundary condition.
- B. Still valid — Only tokens strictly in the past are expired.
- C. Other (please describe)

**Recommendation:** A. The test shows `check_token(make_token("EXP-0035", "reject", NOW, KEY), KEY, NOW)[0] == "expired"`, confirming that `now >= expires_at` means expired.

[Answer]:

---

## Q2: Invalid token return values
When a token is invalid (wrong format, bad signature, etc.), should `check_token()` return empty strings for both claim_id and decision?

**Options:**
- **A. Yes, return ("invalid", "", "") (recommended)** — Matches the docstring: "For 'invalid', return '' for claim_id and decision."
- B. Return the parsed values even if invalid.
- C. Other (please describe)

**Recommendation:** A. The docstring and test both confirm this behavior.

[Answer]:

---

## Q3: Claim ID format validation
Should `check_token()` validate that the claim_id follows the pattern `EXP-` followed by digits (like `EXP-0035`)?

**Options:**
- **A. Yes, validate the format (recommended)** — The docstring says "wrong form: claim IDs look like EXP-0035". This prevents accepting malformed tokens.
- B. No, accept any string as a claim_id.
- C. Other (please describe)

**Recommendation:** A. The docstring explicitly describes the expected format.

[Answer]:

---

## Q4: Decision validation
Should `check_token()` validate that the decision is exactly "approve" or "reject" (and nothing else)?

**Options:**
- **A. Yes, only "approve" or "reject" are valid (recommended)** — The docstring says "the decision is approve or reject". Any other value should make the token invalid.
- B. Accept any decision string.
- C. Other (please describe)

**Recommendation:** A. This matches the docstring specification.

[Answer]:

---

## Q5: Signature comparison timing
The requirement says to use `hmac.compare_digest()` instead of `==` to prevent timing attacks. Should this apply to the signature comparison only, or to other string comparisons too?

**Options:**
- **A. Signature only (recommended)** — Timing-safe comparison is critical for cryptographic values. Other validations (format checks) can use normal comparison.
- B. Use `hmac.compare_digest()` for all string comparisons in the token.
- C. Other (please describe)

**Recommendation:** A. The rule specifically mentions signature comparison, and timing attacks matter most for secret-dependent values.

[Answer]:

---

## Q6: Database transaction ownership
The rule says `record_decision()` doesn't commit because `approvals.py` manages the transaction. Should `record_decision()` even start or roll back a transaction, or just execute the UPDATE?

**Options:**
- **A. Just execute the UPDATE (recommended)** — Let the caller manage BEGIN, COMMIT, and ROLLBACK entirely. This is clearest separation of responsibility.
- B. Start a transaction but don't commit.
- C. Other (please describe)

**Recommendation:** A. The code in `approvals.py` shows it handles `BEGIN IMMEDIATE`, `COMMIT`, and `ROLLBACK` itself.

[Answer]:

---

## Assumptions

1. **The token format is fixed:** Four parts separated by dots: `claim_id.decision.expires_at.signature`. No variations or optional parts.

2. **HMAC-SHA256 produces 64 hex characters:** The signature is lowercase hexadecimal, exactly 64 characters (32 bytes in hex).

3. **The expiry timestamp is in seconds since Unix epoch (1970-01-01 UTC):** This is the standard for `int` timestamps.

4. **The WHERE clause guards against race conditions:** Using `status = 'manager_review'` in the WHERE clause ensures atomicity without explicit locking.

5. **Empty inputs should be handled gracefully:** `check_token()` should handle empty strings, None, and malformed inputs without crashing.

Please answer each question above by filling in the `[Answer]:` line, or confirm if the recommendations look correct.
