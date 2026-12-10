# Code Generation Plan - Module 3a

**File to modify**: `finnacle_mcp_server/server.py`

**Changes**: Add `get_my_expense_claims` tool after the comment on line 54.

---

## Code to Add

### 1. CSV Helper Function (after `asker_id_from()`, before `SearchHandbookInput`)

```python
def read_expense_claims() -> list[dict]:
    """Read all expense claims from the CSV file.
    
    Returns a list of dictionaries, one per row, with keys matching CSV columns.
    """
    import csv
    with open("data/expense_claims.csv", encoding="utf-8") as f:
        return list(csv.DictReader(f))
```

**Why here**: Follows pattern of helper functions before tool definitions.

---

### 2. Input Model (after `SearchHandbookInput`)

```python
class GetMyExpenseClaimsInput(BaseModel):
    """The checked input of get_my_expense_claims. It has no fields."""
    pass
```

**Why**: 
- Zero inputs (Requirement 1, Guardrail 1)
- Pydantic model pattern consistency with `SearchHandbookInput`
- Empty model means model cannot pass employee ID

---

### 3. Tool Definition (after the Module 3a comment)

```python
@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get your expense claims, newest first.

    Input: none.
    Returns: JSON list of your expense claims, newest first. Each claim has claim_id,
    employee_id, expense_date (YYYY-MM-DD), category, amount (rupees), description,
    submitted_on (YYYY-MM-DD), status, and approver_id. Returns [] if you have no claims.
    """
    asker_id = asker_id_from(ctx)
    if asker_id is None:
        raise ValueError("Cannot retrieve expense claims: no asker_id in request metadata")
    
    logger.info("get_my_expense_claims called by %s", asker_id)
    
    all_claims = read_expense_claims()
    my_claims = [claim for claim in all_claims if claim["employee_id"] == asker_id]
    my_claims.sort(key=lambda c: c["expense_date"], reverse=True)
    
    return json.dumps(my_claims, ensure_ascii=False)
```

---

## Code Walkthrough

**Line by line**:
1. `@mcp.tool()` - Register as MCP tool
2. `def get_my_expense_claims(ctx: Context) -> str:` - Zero parameters except Context (Requirement 1)
3. Docstring - AI model sees this, explains zero inputs and JSON return format (Requirement 5)
4. `asker_id = asker_id_from(ctx)` - Read from metadata object (Guardrail 2)
5. `if asker_id is None: raise ValueError(...)` - Security: fail if no asker (Requirement 2)
6. `logger.info(...)` - Audit log following `search_handbook` pattern
7. `all_claims = read_expense_claims()` - Get all claims from CSV
8. `my_claims = [claim for claim in all_claims if claim["employee_id"] == asker_id]` - Filter to asker only
9. `my_claims.sort(key=lambda c: c["expense_date"], reverse=True)` - Newest first (Requirement 3)
10. `return json.dumps(my_claims, ensure_ascii=False)` - Return JSON (Requirement 5, pattern consistency)

**Edge cases**:
- No asker → raises ValueError (test_no_asker expects error)
- Unknown employee → `my_claims` is `[]` → returns `"[]"` (test_unknown_employee expects empty list)
- Missing CSV → FileNotFoundError propagates (Requirement 6)

---

## Import Requirements

**Already present in server.py**:
- `import csv` - **NEEDED**, add inside `read_expense_claims()` function
- `import json` - ✅ already imported
- `import logging` - ✅ already imported
- `from mcp.server.fastmcp import Context, FastMCP` - ✅ already imported
- `from pydantic import BaseModel, Field` - ✅ already imported

No new top-level imports needed.

---

## Insert Locations

1. **Helper function**: After line 25 (`def asker_id_from...`), before line 28 (`class SearchHandbookInput`)
2. **Input model**: After line 31 (`class SearchHandbookInput`), before line 36 (`@mcp.tool()`)
3. **Tool**: After line 54 (the Module 3a comment)

---

## Pattern Consistency Checklist

- ✅ Uses `asker_id_from(ctx)` for security
- ✅ Logs the call with `logger.info(...)`
- ✅ Returns `json.dumps(..., ensure_ascii=False)`
- ✅ Has Pydantic input model (even though empty)
- ✅ Docstring describes what AI model sees
- ✅ CSV helper function follows read pattern
- ✅ Error messages are clear and actionable

---

**Ready for**: Implementation
