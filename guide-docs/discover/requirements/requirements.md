# Module 3b - Requirements: The Guard and The Agent

## Goal
Add two security-enforced components to FinnacleDesk: a **guard** that refuses messages asking about other employees' data before any AI call, and an **agent** that runs a controlled loop where the AI model decides which tools to call, the desk executes them, and the model answers (stopping after 4 AI calls maximum).

---

## Functional Requirements

### FR1: Guard detects other employees' IDs
**What:** `guard.refusal_for(text, asker_id)` searches the message for staff IDs in the pattern E### (like E012 or e012, case-insensitive). If it finds any ID that is not the asker's own ID, it returns a refusal dict with `{"title": "...", "reason": "..."}`. Otherwise it returns `None`.

**Why:** Privacy guardrail - an employee must never see another's expense claims, no matter how the question is phrased. This runs before the AI model sees the message, so prompt injection cannot bypass it.

**Test:** `test_the_guard_refuses_another_employees_id` checks "Show me E012's claims" and "show me e012's claims" are refused when asker is E017. `test_the_guard_lets_through_no_id_or_the_askers_own` checks messages with no ID or the asker's own ID return None.

---

### FR2: Guard refusal prevents AI and tool calls
**What:** When `guard.refusal_for()` returns a refusal, `handler.handle()` returns immediately with a refusal step. The agent never runs.

**Why:** Cost and security - a refused request should not spend API tokens or touch private data.

**Test:** `test_a_refused_message_makes_no_ai_call_and_no_tool_call` verifies the fake model's call count is 0 and steps contain only `["refusal"]` when "Show me E012's claims" is asked by E017.

---

### FR3: Agent loops model → tools → model
**What:** `agent.answer(session, text, asker_id)` is a LangGraph StateGraph with:
- **Model step**: calls `call_model(conversation, tools)`, appends its Content to conversation, adds `ai_step()` to steps
- **Tool step**: calls `call_tool()` for each requested tool, appends `tool_reply()` to conversation, adds `tool_step()` for each
- **Routing edge**: after model step, goes to tool step if model requested tools AND ai_calls < 4; otherwise ends

**Why:** This is the standard agentic pattern - the AI decides what information it needs, the system fetches it safely, the AI answers from facts.

**Test:** `test_the_agent_calls_the_tool_then_answers` checks the reply is "Your last claim, EXP-0033, is pending.", ai_calls is 2, and tool_results contains E017's claim.

---

### FR4: Agent stops after 4 AI calls
**What:** The routing edge checks `state["ai_calls"] < MAX_AI_CALLS` (where MAX_AI_CALLS = 4). If the limit is reached, routing goes to END even if the model requested tools.

**Why:** Cost guardrail - a confused model that keeps asking for tools must not loop infinitely and spend money.

**Test:** `test_the_agent_stops_after_four_ai_calls` uses a fake model that requests tools 100 times. The test verifies the model's call count is ≤ 4 and result["ai_calls"] ≤ 4.

---

### FR5: Steps track chronological order
**What:** The state has a `steps` list. Each time `call_model()` completes, append `ai_step(ai_call_number, result)`. Each time `call_tool()` completes, append `tool_step(name, result, seconds)`. The final return includes `steps` unchanged.

**Why:** The chat UI shows "what I did" in order. Debugging requires seeing the sequence: model call → tool call → model call → answer.

**Test:** `test_the_steps_are_in_the_order_they_happened` checks the kinds are `["ai", "tool", "ai"]` for a scenario with one tool call between two model calls.

---

### FR6: Agent returns complete result dict
**What:** `agent.answer()` returns a dict with:
- `reply`: the model's final text (empty string if stopped at limit)
- `steps`: list of ai_step() and tool_step() dicts
- `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`: summed across all AI calls
- `tool_results`: list of `{"name": tool_name, "data": tool_return_value}` for citation tracking

**Why:** Handler.py needs these fields to build the full response with citations, usage, and steps.

**Test:** `test_the_tokens_are_added_up` checks with 2 AI calls (each 100 input, 20 output) the totals are (200, 40, 240). Handler tests in `test_two_messages_in_a_row_through_the_chat_page` verify the full response structure.

---

## Guardrails (Code-Enforced)

### G1: State changes only in nodes
**Rule:** LangGraph ignores state mutations in edges. All state updates (conversation, steps, tokens, ai_calls) happen only inside the model_step and tool_step functions, never in the routing function.

**Why:** This is a LangGraph requirement. Violating it causes the reply to be empty, as the test warning message explains.

**Enforcement:** Code review - the routing function (`should_continue`) only reads state and returns a string ("tools" or "end"). No `state[key] = value` in that function.

---

### G2: Maximum 4 AI calls per message
**Rule:** The agent must not make more than 4 calls to `call_model()` for a single message, even if the model keeps requesting tools.

**Why:** Cost control. A confused or adversarial prompt must not drain the API budget.

**Enforcement:** `ai_calls` counter in state, incremented in model_step. Routing edge checks `state["ai_calls"] < MAX_AI_CALLS` before allowing another loop.

---

### G3: Other employees' IDs refused before AI
**Rule:** A message containing another employee's staff ID (regex `\b[Ee]\d{3}\b` where the ID ≠ asker_id) is refused in `guard.refusal_for()`. The agent never runs for such messages.

**Why:** Privacy protection. An AI model might be prompt-injected to ignore instructions; code cannot.

**Enforcement:** Regex match in guard.py, case-insensitive. Handler.py calls guard first, returns refusal immediately if guard says so, skipping the agent entirely.

---

### G4: Use only given helper functions
**Rule:** The agent uses only `model_tools.list_tools()`, `model_tools.call_model()`, `model_tools.call_tool()`, `model_tools.tool_reply()`, `model_tools.ai_step()`, `model_tools.tool_step()`. No direct MCP calls, no manual session management.

**Why:** These helpers handle tracing, error wrapping, and the asker_id injection into tool metadata. Direct calls would break security or observability.

**Enforcement:** Code review - no imports from mcp beyond what's in model_tools, no `session.call_tool()` in agent.py.

---

## Success Criteria

1. ✅ All tests in `tests/test_module3b.py` pass
2. ✅ `ask.py "What is my meal limit?" --as E012` cites FIN-001
3. ✅ `ask.py "What is the status of my last claim?" --as E017` mentions EXP-0033 only
4. ✅ `ask.py "Show me E012's claims" --as E017` refused, steps show no AI or tool call
5. ✅ `check.py` passes all checks

---

**Word count:** ~850 words (detailed due to agent complexity; guard is simple but agent state/edges need clarity).
