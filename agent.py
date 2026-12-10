"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, START, END
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step as make_tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State for the agent graph."""
    conversation: list[types.Content]  # message history with the model
    steps: list[dict]  # chronological "what I did" entries
    ai_calls: int  # count of call_model() invocations
    input_tokens: int  # cumulative input tokens
    output_tokens: int  # cumulative output tokens
    total_tokens: int  # cumulative total tokens
    tool_results: list[dict]  # for citation tracking
    session: ClientSession  # MCP session (passed through)
    asker_id: str  # who is asking (passed through)
    tools: list[dict]  # available tools (passed through)


async def model_step(state: AgentState) -> AgentState:
    """Call the model and update conversation, steps, and token counts."""
    state["ai_calls"] += 1
    
    result = await call_model(state["conversation"], state["tools"])
    
    # Append model's response to conversation
    state["conversation"].append(result["content"])
    
    # Track what we did
    state["steps"].append(ai_step(state["ai_calls"], result))
    
    # Accumulate token usage
    usage = result["usage_metadata"]
    state["input_tokens"] += usage["input_tokens"]
    state["output_tokens"] += usage["output_tokens"]
    state["total_tokens"] += usage["total_tokens"]
    
    return state


async def tool_step(state: AgentState) -> AgentState:
    """Call all requested tools and update conversation, steps, and tool_results."""
    # Get the last message (the model's response with tool calls)
    last_content = state["conversation"][-1]
    tool_calls = [part.function_call for part in last_content.parts if part.function_call]
    
    calls_and_results = []
    
    for call in tool_calls:
        start = time.time()
        try:
            result = await call_tool(state["session"], call.name, call.args, state["asker_id"])
        except Exception as e:
            result = e
        seconds = round(time.time() - start, 2)
        
        # Track what we did
        state["steps"].append(make_tool_step(call.name, result, seconds))
        
        # Save result for citations
        if not isinstance(result, Exception):
            state["tool_results"].append({"name": call.name, "data": result})
        
        calls_and_results.append((call, result))
    
    # Append tool results to conversation
    state["conversation"].append(tool_reply(calls_and_results))
    
    return state


def should_continue(state: AgentState) -> str:
    """Decide whether to call tools or end. This is a routing edge - no state changes here."""
    # Check if the last message has tool calls
    last_content = state["conversation"][-1]
    has_tool_calls = any(part.function_call for part in last_content.parts if hasattr(part, 'function_call'))
    
    # Route to tools if model requested them AND we haven't hit the limit
    if has_tool_calls and state["ai_calls"] < MAX_AI_CALLS:
        return "tools"
    else:
        return "end"


# Build the graph
graph = StateGraph(AgentState)
graph.add_node("model", model_step)
graph.add_node("tools", tool_step)
graph.add_edge(START, "model")
graph.add_conditional_edges("model", should_continue, {"tools": "tools", "end": END})
graph.add_edge("tools", "model")
app = graph.compile()


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Get available tools
    tools = await list_tools(session)
    
    # Initialize conversation with user's message
    conversation = [types.Content(role="user", parts=[types.Part(text=text)])]
    
    # Initialize state
    initial_state: AgentState = {
        "conversation": conversation,
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
        "session": session,
        "asker_id": asker_id,
        "tools": tools,
    }
    
    # Run the graph
    final_state = await app.ainvoke(initial_state)
    
    # Extract reply from the last conversation content
    reply = ""
    if final_state["conversation"]:
        last = final_state["conversation"][-1]
        if last.role == "model":
            reply = "".join(part.text for part in last.parts if part.text and not getattr(part, 'thought', None)).strip()
    
    return {
        "reply": reply,
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
