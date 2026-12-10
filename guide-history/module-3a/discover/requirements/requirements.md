# Requirements — Module 3a: the claims tool

## Goal

Add `get_my_expense_claims` tool to the MCP server so the AI agent can retrieve an employee's own expense claims. This is the first tool for private data, with a critical security requirement: an employee must never see someone else's claims, no matter how the AI phrases the request.

## Functional requirements

### FR1: Return only the asker's expense claims

**Function:** `get_my_expense_claims` in `finnacle_mcp_server/server.py`

- Read `data/expense_claims.csv` and filter to only rows where `employee_id` matches the asker
- The asker's ID comes from `getattr(ctx.request_context.meta, "asker_id", None)` — set by the desk, not the model
- Return claims as a JSON-encoded list of dicts, newest first (sorted by `expense_date` descending)
- Each claim includes all CSV fields: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`

**Test:** 
- Locked test `test_an_employee_sees_only_their_own_claims` checks E017 returns only `["EXP-0033"]`
- Locked test `test_claims_come_newest_first` checks E012 returns `["EXP-0031", "EXP-0027"]` (EXP-0031 has expense_date 2026-12-02, EXP-0027 has 2026-11-20, so newer comes first)

### FR2: The tool accepts zero inputs

**Security requirement:** The tool must have no input parameters (except `Context`), so the AI model has no way to specify an employee ID.

- Use a Pydantic model with no fields to validate the input, or don't use an Annotated parameter at all (just `ctx: Context`)
- The locked test `test_the_tool_takes_no_inputs` checks `tool.inputSchema.get("properties")` is empty

**Why:** The AI model writes the tool's arguments. If the tool accepted `employee_id` as input, a malicious or confused model could request another employee's data. By forcing the tool to read the asker from the request metadata (controlled by the desk), we enforce access control at the system level.

**Test:** Locked test `test_the_tool_takes_no_inputs` verifies `inputSchema` has no properties.

### FR3: Return all claim fields in the documented format

**Data format:**
- `claim_id`: string (e.g., "EXP-0031")
- `employee_id`: string (e.g., "E012")
- `expense_date`: string in YYYY-MM-DD format (e.g., "2026-12-02")
- `vendor`: string (e.g., "Cafe Aroma")
- `category`: string (e.g., "meal", "local_conveyance", "client_entertainment")
- `amount`: numeric (rupees, e.g., 1840)
- `status`: string (e.g., "approved", "pending")
- `decided_by`: string (e.g., "AUTO-001" or empty for pending)
- `submitted_on`: string in YYYY-MM-DD format

**Test:** Locked test `test_each_claim_has_the_described_fields` checks all 8 fields are present and `expense_date` is formatted as "2026-12-07".

### FR4: Describe the tool for the AI model

**Tool description (docstring):** Must state:
- What the tool returns (the calling employee's expense claims)
- That it takes no input
- Each field and its format (dates as YYYY-MM-DD, amounts in rupees)
- That claims are sorted newest first

**Why:** The AI model only sees the tool name, description, and input schema. The description must be written for the model, not for developers, so it knows what data it can access and how to interpret it.

**Test:** Manual inspection of the tool description when running `tools_check.py`.

### FR5: Reject calls with no asker

**Security requirement:** If `asker_id` is missing from `ctx.request_context.meta`, raise an error that says so.

- Check if `asker_id` is `None` or empty
- Raise a clear error: `ValueError("No asker ID provided")` or similar
- This error propagates to the MCP client as an error result

**Why:** A missing asker means the desk didn't authenticate the request. Silently returning an empty list would hide a security hole. The error ensures misconfigured calls fail loudly.

**Test:** Locked test `test_a_call_with_no_asker_is_refused` checks `result.isError` and that the error message contains "asker".

### FR6: Return empty list for unknown employees

**Behavior:** If the asker's `employee_id` doesn't appear in `expense_claims.csv`, return `[]` (not an error).

**Why:** An employee with zero claims is not an error condition. They might be new or haven't filed expenses yet. Distinguishing "unknown employee" from "no claims" would require checking `employees.csv`, which adds complexity for no benefit.

**Test:** Locked test `test_an_unknown_employee_gets_no_claims` checks `claims_for("E999") == []`.

## Guardrails (what must never happen)

### G1: An employee must never see another employee's claims

- The tool reads the asker from `ctx.request_context.meta`, which the desk controls
- The tool accepts no inputs that could specify an employee ID
- The CSV filter is `employee_id == asker_id`, not user-provided data
- **Enforcement:** No input parameter for employee ID (checked by locked test). The asker comes from the system, not the model.

### G2: A call without authentication must fail

- If `asker_id` is `None` or missing, raise an error immediately
- Never return data (not even an empty list) for an unauthenticated request
- **Enforcement:** Check `if not asker_id: raise ValueError(...)` at the start of the tool. Locked test verifies the error.

### G3: Standard output must stay clean for MCP protocol

- Use `logger.info()` for logging (goes to stderr by default)
- Never use `print()` without `file=sys.stderr`
- **Enforcement:** The MCP server communicates over stdout using JSON-RPC. A single print statement breaks the protocol. Use Python's logging module, which the given code already configures.

### G4: The given files must not be changed

- Only `finnacle_mcp_server/server.py` changes (add one tool function)
- `mcp_runtime.py`, `tests/test_module3a.py`, `tools_check.py`, and data files are locked
- **Enforcement:** The execution plan checklist requires "Only `finnacle_mcp_server/server.py` changes (plus any extra test file of your own)."

### G5: The MCP library version must stay pinned

- Use `mcp` 1.30.0 as specified in `pyproject.toml`
- Don't upgrade or change the version
- **Enforcement:** The code generation plan checklist requires "`mcp` stays at 1.30.0, as pinned."

## How each requirement will be tested

1. **Unit tests:** `uv run pytest tests/test_module3a.py` runs 7 locked tests that verify:
   - The tool exists
   - E017 sees only EXP-0033
   - E012 sees EXP-0031 and EXP-0027, newest first
   - Each claim has the 8 required fields
   - The tool has zero inputs
   - Calls without asker fail with an error
   - Unknown employee (E999) gets empty list

2. **CLI check for E017:** `uv run tools_check.py --as E017` calls the tool through MCP and prints the result. Must show EXP-0033 and no other employee's claims.

3. **CLI check for E012:** `uv run tools_check.py --as E012` must show only E012's claims (EXP-0031 and EXP-0027).

4. **System check:** `uv run check.py` runs all system checks including the new tool. All must show PASS.

5. **Key safety:** At Finish, the command `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` checks staged files for API keys; it must print nothing.

## Summary

This module adds the first tool for private data. The critical innovation is that **the tool accepts no inputs** — the AI model writes tool arguments, so giving it an `employee_id` parameter would let it request anyone's data. Instead, the tool reads the asker from the system (the desk sets it in `_meta`), enforcing access control outside the AI's control. This pattern is essential for any tool that accesses private data.

