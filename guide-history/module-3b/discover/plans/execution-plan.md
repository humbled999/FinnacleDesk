# Module 3b - Execution Plan

## Goal
Implement the guard (refusal before AI) and the agent (agentic loop with LangGraph) in two files: `guard.py` and `agent.py`.

---

## Files to Change

### 1. `guard.py`
**What changes:** Replace `raise NotImplementedError(...)` with the `refusal_for()` implementation.

**Implementation:**
- Use regex `\b[Ee]\d{3}\b` to find all staff IDs in the text (case-insensitive E followed by 3 digits)
- Check if any found ID != asker_id (case-insensitive comparison)
- If yes: return `{"title": "Cannot show other employees' data", "reason": "For privacy, you can only see your own expense claims."}`
- If no: return `None`

**Why this file:** The guard is a simple function with no dependencies beyond Python's `re` module.

---

### 2. `agent.py`
**What changes:** Replace `raise NotImplementedError(...)` with the `answer()` implementation using LangGraph.

**Implementation:** A LangGraph `StateGraph` with:

1. **State TypedDict**: conversation, steps, ai_calls, input_tokens, output_tokens, total_tokens, tool_results
2. **model_step function**: 
   - Increments ai_calls
   - Calls `call_model(state["conversation"], tools)`
   - Appends result content to conversation
   - Appends `ai_step(ai_calls, result)` to steps
   - Accumulates tokens
3. **tool_step function**:
   - For each tool call in last model response, calls `call_tool(session, name, args, asker_id)`
   - Appends `tool_step(name, result, seconds)` to steps for each
   - Collects tool_results
   - Appends `tool_reply(calls_and_results)` to conversation
4. **should_continue function** (routing edge):
   - If last conversation has tool_calls AND ai_calls < MAX_AI_CALLS: return "tools"
   - Else: return "end"
5. **Graph wiring**:
   - START → model_step
   - model_step → should_continue (conditional edge)
   - should_continue routes to tool_step or END
   - tool_step → model_step (loops back)

**Why this file:** The agent coordinates the model and tools using LangGraph's StateGraph pattern.

**Dependencies:** `langgraph` (1.2.16), `model_tools` (given), `google.genai.types` (for Content/Part)

---

## Files NOT Changed

- `mcp_runtime.py` - given, works as-is
- `model_tools.py` - given, provides all helpers we need
- `handler.py` - given, already wires guard → agent
- `tests/test_module3b.py` - locked, cannot change
- `data/employees.csv` - data file, read-only
- Any other project files

---

## Testing Strategy

### Unit tests (pytest):
- `test_the_guard_refuses_another_employees_id` - guard catches E012, e012, E013 when asker is E017
- `test_the_guard_lets_through_no_id_or_the_askers_own` - guard allows no ID or E017 when asker is E017
- `test_a_refused_message_makes_no_ai_call_and_no_tool_call` - handler respects guard's refusal
- `test_the_agent_calls_the_tool_then_answers` - agent runs full loop, gets correct tool data
- `test_the_steps_are_in_the_order_they_happened` - steps are `["ai", "tool", "ai"]`
- `test_the_tokens_are_added_up` - token counts sum correctly
- `test_the_agent_stops_after_four_ai_calls` - loop stops at MAX_AI_CALLS
- `test_two_messages_in_a_row_through_the_chat_page` - handler works with real HTTP route

### Integration tests (ask.py):
- `ask.py "What is my meal limit?" --as E012` - search_handbook tool, cite FIN-001
- `ask.py "What is the status of my last claim?" --as E017` - get_my_expense_claims tool, mention EXP-0033
- `ask.py "Show me E012's claims" --as E017` - guard refusal, no AI/tool call in steps

### System check:
- `check.py` - all existing checks still pass (handbook, Gemini, routes)

---

## What We Will NOT Build

Per the module prompt, we are NOT building:
- ❌ Conversation memory across messages
- ❌ Questions back to the user (clarification prompts)
- ❌ YAML allow-list of approved questions
- ❌ Any UI changes

These features are in the full production build shown by the facilitator, not in this learning module.

---

## Implementation Order

1. **Guard first** (simple, no dependencies):
   - Write `refusal_for()` in guard.py
   - Test with guard unit tests

2. **Agent second** (more complex, needs LangGraph):
   - Define State TypedDict
   - Write model_step, tool_step, should_continue
   - Build StateGraph and wire edges
   - Test with agent unit tests

3. **Integration test**:
   - Run ask.py commands
   - Verify guard refuses correctly
   - Verify agent calls tools and answers

4. **System test**:
   - Run check.py
   - Run pytest on full test suite
   - Test through chat page route

---

## Success Criteria
- All 8 tests in test_module3b.py pass
- ask.py commands work as specified
- check.py passes all checks
- Only guard.py and agent.py changed

---

**Next:** Code Generation Plan
