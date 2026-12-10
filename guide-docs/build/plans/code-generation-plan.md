# Module 3b - Code Generation Plan

## Overview
Implement guard.py (simple regex check) and agent.py (LangGraph StateGraph) with checkboxes for each step.

---

## Part 1: Guard Implementation

### Step 1: Import required modules in guard.py
- [x] Import `re` for regex pattern matching

### Step 2: Implement refusal_for() function
- [x] Write regex pattern `r'\b[Ee]\d{3}\b'` to find staff IDs (case-insensitive E + 3 digits)
- [x] Use `re.findall()` to extract all matches from text
- [x] Loop through matches and check if any match != asker_id (case-insensitive)
- [x] If found other employee's ID: return `{"title": "Cannot show other employees' data", "reason": "For privacy, you can only see your own expense claims."}`
- [x] Otherwise: return `None`

**Why this works:** The regex `\b` word boundaries prevent matching inside larger numbers. Case-insensitive comparison handles both E012 and e012. The function is pure - no side effects, no AI calls.

---

## Part 2: Agent Implementation

### Step 3: Import required modules in agent.py
- [x] Import `time` for timing tool calls
- [x] Import `TypedDict` from `typing` for state structure
- [x] Import `StateGraph, START, END` from `langgraph.graph`
- [x] Import `Content, Part` from `google.genai.types`
- [x] Import all helpers from `model_tools`: `list_tools, call_model, call_tool, tool_reply, ai_step, tool_step`
- [x] Keep existing `MAX_AI_CALLS = 4` constant

### Step 4: Define State TypedDict
- [x] Create `AgentState(TypedDict)` with fields:
  - `conversation: list[Content]` - the message history with model
  - `steps: list[dict]` - chronological "what I did" entries
  - `ai_calls: int` - count of call_model() invocations
  - `input_tokens: int` - cumulative input tokens
  - `output_tokens: int` - cumulative output tokens
  - `total_tokens: int` - cumulative total tokens
  - `tool_results: list[dict]` - for citation tracking
  - `session: ClientSession` - passed through, not modified
  - `asker_id: str` - passed through, not modified
  - `tools: list[dict]` - passed through, not modified

**Why TypedDict:** LangGraph uses it for type hints and state structure. Each field tracks what we need to return.

### Step 5: Implement model_step function
- [x] Define `def model_step(state: AgentState) -> AgentState:`
- [x] Increment `state["ai_calls"] += 1`
- [x] Call `result = await call_model(state["conversation"], state["tools"])`
- [x] Append `result["content"]` to `state["conversation"]`
- [x] Append `ai_step(state["ai_calls"], result)` to `state["steps"]`
- [x] Add tokens to running totals (input_tokens, output_tokens, total_tokens)
- [x] Return modified state

**Why this works:** We modify state inside the node. ai_calls increments before the call so the first call is numbered 1. The model's Content must be appended to keep conversation context.

### Step 6: Implement tool_step function
- [x] Define `def tool_step(state: AgentState) -> AgentState:`
- [x] Get the last conversation Content (the model's response with tool calls)
- [x] Extract tool_calls from that Content's parts
- [x] For each tool_call:
  - [x] Record start time
  - [x] Call `result = await call_tool(state["session"], call.name, call.args, state["asker_id"])`
  - [x] Calculate elapsed seconds
  - [x] Append `tool_step(call.name, result, seconds)` to `state["steps"]`
  - [x] Append `{"name": call.name, "data": result}` to `state["tool_results"]`
  - [x] Collect (call, result) tuple for tool_reply
- [x] Append `tool_reply(calls_and_results)` to `state["conversation"]`
- [x] Return modified state

**Why this works:** We call all tools requested in one model response, collect their results, and return them as one message. This matches how Gemini expects tool responses.

### Step 7: Implement should_continue routing function
- [x] Define `def should_continue(state: AgentState) -> str:`
- [x] Get the last conversation Content
- [x] Check if it has any function_call parts (tool_calls)
- [x] If tool_calls exist AND `state["ai_calls"] < MAX_AI_CALLS`: return `"tools"`
- [x] Otherwise: return `"end"`

**Why this works:** This is an edge function - it only reads state and returns a routing decision. No state changes here (LangGraph ignores them). The MAX_AI_CALLS check enforces the guardrail.

### Step 8: Build the StateGraph
- [x] Create `graph = StateGraph(AgentState)`
- [x] Add nodes: `graph.add_node("model", model_step)`
- [x] Add nodes: `graph.add_node("tools", tool_step)`
- [x] Add edge: `graph.add_edge(START, "model")` (always start with model)
- [x] Add conditional edge: `graph.add_conditional_edges("model", should_continue, {"tools": "tools", "end": END})`
- [x] Add edge: `graph.add_edge("tools", "model")` (loop back after tools)
- [x] Compile: `app = graph.compile()`

**Why this structure:** START → model → (routing) → tools or END. After tools, loop back to model for next decision. This is the standard agentic loop pattern.

### Step 9: Implement answer() function
- [x] Define `async def answer(session: ClientSession, text: str, asker_id: str) -> dict:`
- [x] Call `tools = await list_tools(session)` to get MCP tools
- [x] Initialize conversation: `[Content(role="user", parts=[Part(text=text)])]`
- [x] Create initial state dict with all AgentState fields (zeros for counters, empty lists for steps/results, session/asker_id/tools passed in)
- [x] Run graph: `final_state = await app.ainvoke(initial_state)`
- [x] Extract reply text from last conversation Content (empty string if none)
- [x] Return dict with: reply, steps, ai_calls, tokens, tool_results

**Why this works:** We set up the initial state, run the graph (which loops until routing says END), then extract the results. The graph handles all the looping logic.

---

## Verification Steps

### Step 10: Run guard tests
- [x] Run `uv run pytest tests/test_module3b.py::test_the_guard_refuses_another_employees_id -v`
- [x] Run `uv run pytest tests/test_module3b.py::test_the_guard_lets_through_no_id_or_the_askers_own -v`
- [x] Run `uv run pytest tests/test_module3b.py::test_a_refused_message_makes_no_ai_call_and_no_tool_call -v`

### Step 11: Run agent tests
- [x] Run `uv run pytest tests/test_module3b.py::test_the_agent_calls_the_tool_then_answers -v`
- [x] Run `uv run pytest tests/test_module3b.py::test_the_steps_are_in_the_order_they_happened -v`
- [x] Run `uv run pytest tests/test_module3b.py::test_the_tokens_are_added_up -v`
- [x] Run `uv run pytest tests/test_module3b.py::test_the_agent_stops_after_four_ai_calls -v`

### Step 12: Run integration test
- [x] Run `uv run pytest tests/test_module3b.py::test_two_messages_in_a_row_through_the_chat_page -v`

### Step 13: Run full test suite
- [x] Run `uv run pytest tests/test_module3b.py` (all tests together)

### Step 14: Run CLI integration tests
- [x] Run `uv run python ask.py "What is my meal limit?" --as E012`
- [x] Run `uv run python ask.py "What is the status of my last claim?" --as E017`
- [x] Run `uv run python ask.py "Show me E012's claims" --as E017`

### Step 15: Run system check
- [x] Run `uv run python check.py`

---

## Code Pattern Notes

**State mutation in LangGraph:**
- ✅ DO: Modify state in node functions (model_step, tool_step)
- ❌ DON'T: Modify state in edge functions (should_continue)
- Reason: LangGraph only respects state changes from nodes

**Async context:**
- All graph nodes must be async functions
- Use `await` for call_model, call_tool, list_tools
- Use `app.ainvoke()` to run the graph

**Token tracking:**
- Each call_model returns usage_metadata with input/output/total tokens
- Sum them in model_step as we go
- Final state has the totals

**Tool results structure:**
- Format: `{"name": "search_handbook", "data": [{"rule_id": "FIN-001", ...}]}`
- Used by handler.py for citation tracking
- Keep all tool results, even from earlier loops

---

## Implementation Order
1. Guard (steps 1-2) - simple, test immediately
2. Agent structure (steps 3-4) - imports and state definition
3. Agent nodes (steps 5-6) - model_step and tool_step
4. Agent routing (step 7) - should_continue
5. Agent wiring (steps 8-9) - build graph and answer()
6. Test everything (steps 10-15)

---

**Next:** Code and Test Run
