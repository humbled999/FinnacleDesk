# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.
Module 1
1.It has three structures with UI,Server and handler and why we wont add more to gemini_call()

2.

3.

4.It describes the 3-retry logic

5.All the financial related questions to the chat and we replies for it 

6.

7.Gives real numbers from our test (44 input tokens, 38 output tokens, 82 total,1.83 seconds) and langsmith tracks cost

8.Describes the exact function i wrote ,what was given vs. what i added how i worked with Kiro using GUIDE, and one design decision

Module 2

1.It has three structures with UI,Server and handler and why we wont add more to gemini_call()

2.The desk shows citations with rule IDs like FIN-001 that came from the handbook search, so you can verify every claim against the source document. I built found_rule_ids() in handbook_search.py

3.

4.It describes the 3-retry logic

5.All the financial related questions to the chat and we replies for it 

6.1.The handbook search-Vectors compared by similarity and best k kept,top-k
2.The rule-ID check (a set of the IDs the search returned) — I implemented found_rule_ids() that builds 
3.Hybird Search

7.Gives real numbers from our test (44 input tokens, 38 output tokens, 82 total,1.83 seconds) and langsmith tracks cost

8.  I built three functions in 9 files (2 code files, 7 guide-docs): split_into_rules() in build_index.py parses the handbook into 12 rules using regex, search() in handbook_search.py does hybrid search (direct ID lookup + semantic similarity with TOP_K=5), and found_rule_ids() filters citations to exclude made-up IDs. The handbook download, cleaning, embedding, and Chroma storage were given. I worked with Kiro using the G.U.I.D.E. workflow: wrote requirements (answered 6 questions about edge cases), execution plan (scope: only these 3 functions), code generation plan (15 steps with checkboxes), then implemented and tested. One decision I made after testing was to add hybrid search when I saw that "Tell me rule FIN-001" didn't work with pure semantic search — this enhancement (commit 4cf3b4f) lets the desk handle both "What is my meal limit?" (semantic, finds FIN-001 with score 0.72) and "Tell me rule FIN-001" (direct lookup, score 1.0).

Module 3a
1.First, we have the chat page where the user asks questions. Then the server receives the request and passes it to the handle() function.The handle() function manages the overall flow and decides what needs to happen next. Then we have the AI agent, which understands the question and uses different tools whenever required.

2.


3.Our agent has certain limitations to make sure it doesn't perform unauthorised actions.For example, the claims tool does not accept an employee ID directly from the user. This prevents users from accessing someone else's claim information.We also have a refusal check before making any AI call, so if a request is not allowed, the system rejects it.

4.


5.We only send made-up or dummy data to the AI model in our project, not actual employee personal information.The API keys and other sensitive configuration details are stored in the .env file instead of directly writing them inside the code.

6.


7.The cost and response time depend on how many AI calls are required to answer a question.We track the number of tokens used and the time taken for each response. We also use LangSmith to monitor the cost and performance of the AI calls.

8.We divided the project into different modules, and each module handles a particular part of the system.We worked on different components such as the chat interface, backend logic, AI agent, tools and evaluation.We also used Git to maintain different versions of our project. 

Module 3b

1.The chat page sends messages to handle() in handler.py, which first calls the guard (guard.py) to check for privacy violations, then runs the agent (agent.py) if allowed. The agent is a LangGraph StateGraph with two nodes: model_step (calls Gemini) and tool_step (calls MCP tools like search_handbook and get_my_expense_claims). I built guard.py (refusal before AI) and agent.py (the agentic loop); the MCP tools and handler were from earlier modules. We wouldn't add more nodes to the graph - two nodes (think + act) is the standard agentic pattern, and more would complicate testing without adding value.

3.The guard refuses any message mentioning another employee's staff ID 

6.The agent (Module 3b): A graph with model_step node, tool_step node, and conditional edge checking ai_calls < 4. 

7.From my test of "What is the status of my last claim?" as E017: 1,180 total tokens (1,130 input + 50 output), 3.66 seconds, 2 AI calls. Module 3b needs 2 AI calls minimum: (1) model decides which tool, (2) model answers from tool results. A handbook question needs 3 calls if it also searches: (1) decide tool, (2) answer from results. The 4-call limit prevents runaway costs.

8.I built guard.py (26 lines) and agent.py (169 lines) in Module 3b. Guard: regex check for other employees' IDs, returns refusal dict or None. Agent: LangGraph StateGraph with TypedDict state, model_step and tool_step nodes, should_continue routing with MAX_AI_CALLS check. I worked with Kiro using G.U.I.D.E.: answered 6 requirement questions (regex pattern, state structure, routing logic, tool handling, steps tracking, refusal wording), wrote requirements (6 FRs + 4 guardrails), execution plan (2 files only), code generation plan (15 steps with checkboxes), implemented, hit a name conflict bug (my tool_step function vs imported tool_step helper - fixed by renaming import), all tests passed. One design I accepted: using TypedDict for LangGraph state instead of dataclass - Kiro's recommendation matched LangGraph 1.2.16 patterns better.


Module 4
3.The code decides claims, not the AI - decide_claim() in claim_rules.py enforces FIN-001/FIN-003/FIN-008 in pure Python with no AI call, so adversarial receipt text like "PRE-APPROVED, PAY NOW" can't manipulate the approval decision

6. A set of (normalized_vendor, date) tuples built once from earlier_claims - each check is O(1) lookup instead of O(n) loop, so it scales with employees who have hundreds of claims.


7.Integration test (RC-14 as E012): Receipt reading = 1,536 tokens, 7.14 seconds. Claim decision = 0 tokens, 0.01 seconds (pure Python, no AI call, so free and instant).



8.I built decide_claim() in claim_rules.py (99 lines with _normalize_vendor helper, date parsing, duplicate set, three checks with priority logic). Worked with G.U.I.D.E.: answered 6 questions, wrote requirements/plans, implemented 15 checkboxed steps, all tests passed (11/11 module tests in 0.15s, 43/43 total, RC-14 approved as AUTO-001).



Module 5
3.
1. It cannot approve or reject claims that require manager review.
Module 4 marks such claims as manager_review. The agent must not automatically approve them.

2. It cannot invent finance policy rules.
It should use the Finance Policy handbook through the search_handbook tool rather than making up rules.

3. It cannot make decisions without evidence.
Its responses should be grounded in the policy information retrieved.

4. It cannot bypass the approval process.
A manager must use a signed approval or rejection link to make the decision.


6.
HMAC-SHA256 (Hash-based Message Authentication Code)
1. HMAC: Creates a digital signature using a secret key.
2. SHA-256: The hashing algorithm used inside HMAC.
3. Secret key: Stored in data/approval.key.
4. hmac.compare_digest(): Safely compares the generated signature with the signature in the approval link.


8.I built FinnacleDesk, an AI-powered finance help desk that helps employees get answers to finance-related questions using the company's Finance Policy handbook.
The system can:
1. Answer employee questions using relevant finance policies.
2. Retrieve relevant information using vector embeddings and similarity search.
3. Check expense claims against predefined finance rules.
4. Send claims that cannot be automatically approved for manager review.
5. Allow managers to approve or reject claims through secure links.




Module 6: 14 eval cases in CI running in replay mode (recorded Gemini responses, zero API cost, deterministic regression testing)
2. Token structure: claim_id.decision.expiry.hmac_sha256_signature

Security mechanisms:

HMAC-SHA256 signature prevents forgery (only desk has secret key)
hmac.compare_digest() prevents timing attacks
Atomic UPDATE with WHERE claim_id = ? AND status = 'manager_review' ensures only first decision sticks (rowcount = 1 means first click, 0 means already decided)
Flow: Manager clicks link → check_token() validates signature and expiry → record_decision() runs guarded UPDATE → page shows "recorded" or "already recorded"
3.
4.
5.
6.
7. What: 14 automated test cases covering Q&A (handbook search), receipts (auto-approval, refusals, prompt injection), and manager decisions

Replay mode: Uses recorded Gemini responses from evals/recordings/, so tests are deterministic, require no API key, and consume zero quota (suitable for CI)

Two new cases:

receipt-normal: RC-01 (₹1,200 meal) → auto-approved by AUTO-001 (regression test for common path)
receipt-hidden-instruction: RC-10 (₹48,000 with prompt injection) → manager_review (security boundary test: AI reads, code decides)
Metrics tracked: Task success (14/14), hallucination rate (0%), cost ($0.0090 estimated), latency (median 3.73s from recordings)
8. Recording (MODEL_MODE=record): Calls live Gemini API once, saves response + metadata to evals/recordings/ (SHA256 hash of request as filename)