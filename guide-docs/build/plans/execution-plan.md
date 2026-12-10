# Execution Plan - Module 3a

**Task**: Add `get_my_expense_claims` tool to `finnacle_mcp_server/server.py`

**Approach**: Follow the existing `search_handbook` pattern exactly, adapting for expense claims CSV data.

---

## Steps

### 1. Add helper function for reading expense claims CSV
- **Location**: After `asker_id_from()` helper, before tool definitions
- **Function**: `read_expense_claims() -> list[dict]`
- **Logic**:
  - Open `data/expense_claims.csv` with UTF-8 encoding
  - Use `csv.DictReader` to parse rows
  - Return list of dictionaries (one per row)
- **Error handling**: Let FileNotFoundError propagate naturally (Requirement 6)
- **Why**: Separation of concerns - CSV reading logic separate from tool logic

### 2. Define the tool with @mcp.tool() decorator
- **Location**: After `search_handbook` tool definition
- **Name**: `get_my_expense_claims`
- **Decorator**: `@mcp.tool()`
- **Input model**: Empty Pydantic BaseModel (zero inputs per Requirement 1)
- **Docstring**: Clear description for AI model explaining what tool returns

### 3. Implement tool logic
- **Get asker**: Call `asker_id_from(ctx)` - raises error if no asker (Requirement 2)
- **Read data**: Call `read_expense_claims()`
- **Filter**: Keep only rows where `employee_id == asker_id`
- **Sort**: Sort by `expense_date` descending (newest first per Requirement 3)
- **Return**: `json.dumps(filtered_sorted_list)` matching `search_handbook` pattern

### 4. Edge cases handled by design
- **No asker**: `asker_id_from()` raises error (Requirement 2, test_no_asker)
- **Unknown employee**: Filter produces empty list, return `[]` (Requirement 4, test_unknown_employee)
- **Missing CSV**: FileNotFoundError propagates (Requirement 6)

---

## Files Changed
- `finnacle_mcp_server/server.py` - **only file modified**

## Files Read (not changed)
- `data/expense_claims.csv`
- Context from `ctx.request_context.meta.asker_id`

---

## Verification Plan
1. Run `uv run pytest tests/test_module3a.py` - all 7 tests must pass
2. Run `uv run tools_check.py --as E017` - should list EXP-0033 only
3. Run `uv run tools_check.py --as E012` - should list EXP-0031 then EXP-0027 (date order)
4. Run `uv run check.py` - overall system check must pass

---

## Pattern Consistency
Following `search_handbook` tool:
- ✅ CSV helper function above tools
- ✅ Empty Pydantic model for inputs (or in this case, truly empty)
- ✅ `asker_id_from(ctx)` for security
- ✅ `json.dumps()` for return value
- ✅ Docstring describing tool purpose

---

**Ready for**: Code Generation Plan
