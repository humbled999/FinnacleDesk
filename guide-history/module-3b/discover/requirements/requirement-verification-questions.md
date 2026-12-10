# Module 3b - Requirement Verification Questions

## Question 1: Staff ID pattern matching
When checking for staff IDs in the guard, should we match only the exact pattern `E` followed by 3 digits (like E012, e012), or should we also catch variations like E12, E0012, or partial matches?

**Options:**
- **A. Match only E followed by exactly 3 digits (E012, e012) - case insensitive** ✓ Recommended
- B. Also match E followed by 2-4 digits (E12, E012, E0012)
- C. Match any E followed by digits
- D. Other (please describe)

**Reasoning:** The employees.csv shows all IDs follow the E### pattern. Matching exactly this prevents false positives (like "E1 form" or "E50000 budget"). Case-insensitive catches both E012 and e012 as the tests require.

[Answer]:Take both E and e sometimes a file might only accept lower-case characters

---

## Question 2: LangGraph state structure
What should the agent's state TypedDict contain? The agent needs to track conversation, steps, tokens, and loop control.

**Options:**
- A. Minimal: conversation (list[Content]), ai_calls (int)
- **B. Complete: conversation, steps, ai_calls, input_tokens, output_tokens, total_tokens, tool_results** ✓ Recommended
- C. Add reply as separate state field
- D. Other (please describe)

**Reasoning:** Option B matches what `answer()` must return according to agent.py docstring. The reply can be extracted from the final conversation content rather than duplicating it in state. This keeps state aligned with the function's contract.

[Answer]:Conversation,Steps,Ai_calls,input tokens and output tokens as per given docs 

---

## Question 3: Routing edge logic
After the model step, when should the agent route to the tool step versus ending?

**Options:**
- **A. Go to tools if: (1) model asked for tools AND (2) ai_calls < MAX_AI_CALLS. Otherwise END.** ✓ Recommended
- B. Go to tools only if model asked for tools (ignore MAX_AI_CALLS limit)
- C. Go to tools if ai_calls < MAX_AI_CALLS, regardless of whether model asked
- D. Other (please describe)

**Reasoning:** Option A enforces the 4-call limit as a guardrail (can't loop forever) while respecting the model's decision. The test expects the agent to stop at 4 calls even if the fake model keeps requesting tools.

[Answer]:Option A enforces the 4-call limit as a safety guardrail, preventing infinite loops while still respecting the model's choices. The test verifies that the agent stops after 4 calls, regardless of whether the fake model continues to request tools.

---

## Question 4: Tool step behavior
When the model requests multiple tools in one response, should the tool step call them sequentially or handle one at a time?

**Options:**
- **A. Call all requested tools in the same step, collect all results, return one tool_reply message** ✓ Recommended
- B. Call only the first tool, ignore the rest
- C. Call tools one per loop iteration (requires routing back for each)
- D. Other (please describe)

**Reasoning:** Option A matches how `tool_reply()` is designed - it takes a list of (call, result) tuples. Gemini can request multiple tools; we should execute them all before giving results back. This is standard agentic behavior.

[Answer]:Call multiple tools as calling one tool at a time would caues performance loss.

---

## Question 5: Steps order and tracking
The steps list must show "what happened in order" - each AI call and each tool call. When do we append to it?

**Options:**
- **A. Append ai_step() immediately after each call_model(). Append tool_step() immediately after each call_tool().** ✓ Recommended
- B. Collect all steps at the end by reconstructing from conversation
- C. Append steps only in the final node before returning
- D. Other (please describe)

**Reasoning:** Option A ensures chronological order naturally. The test `test_the_steps_are_in_the_order_they_happened` expects `["ai", "tool", "ai"]` for a one-tool-call scenario, which requires appending as events happen.

[Answer]:Append ai_step() immediately after each call_model(). Append tool_step() immediately after each call_tool().

---

## Question 6: Guard refusal message format
What title and reason should the guard return when refusing a message that names another employee's ID?

**Options:**
- A. Title: "Access denied", Reason: "You can only view your own expense claims."
- **B. Title: "Cannot show other employees' data", Reason: "For privacy, you can only see your own expense claims."** ✓ Recommended
- C. Title: "Invalid request", Reason: "Staff ID {other_id} belongs to another employee."
- D. Other (please describe)

**Reasoning:** Option B is clear, privacy-focused, and doesn't repeat the other employee's ID in the response (which could itself be a privacy concern). It explains what the user CAN do, not just what they can't.

[Answer]:
Option B as its also giving a reason why you cant access it and also in a proper readable format 

---

## Assumptions

1. **MCP session lifecycle**: The session is passed into `answer()` and is already initialized. We use it only for listing tools and calling them via the given helpers.

2. **Conversation initialization**: We start the conversation with `[types.Content(role="user", parts=[types.Part(text=text)])]` as shown in agent.py docstring.

3. **LangGraph version**: Using langgraph 1.2.16 as pinned in pyproject.toml. The API for StateGraph, START, END nodes is stable in this version.

4. **Error handling**: Tool errors (like missing CSV) are caught by call_tool() and returned as Exception objects, which tool_step() formats into error steps. We don't need additional try/catch in the agent.

5. **No conversation memory**: This module doesn't implement multi-turn memory. Each call to answer() is independent, as confirmed by the task description.

6. **Guard runs before agent**: handler.py already calls guard.refusal_for() first, so if the guard refuses, the agent never runs. We don't need to duplicate the check in the agent.
