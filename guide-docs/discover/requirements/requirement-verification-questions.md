# Requirement verification questions — Module 2

These questions clarify how the RAG system splits rules, searches them, and filters citations. Each has options A–D and a last "Other"; mark your choice on the `[Answer]:` line.

---

## Question 1: What should `split_into_rules()` do if the handbook has content before the first rule heading?

**Options:**
- A. Include it as a "preamble" rule with a special ID like "INTRO-000"
- B. Skip it — only text under a rule heading becomes a passage
- C. Attach it to the first rule as extra context
- D. Raise an error — the handbook format is invalid

**Recommended:** B — only text under a rule heading becomes a passage. The handbook has a title and version note at the top, but those aren't part of any rule and shouldn't be searched or cited.

**Why:** The locked test expects exactly 12 rules (one per heading), and the RULE_ID_PATTERN only matches headings like `### **FIN-001 Meals**`. Preamble text doesn't have a rule ID, so it's not a searchable passage.

[Answer]: "B-only text under a rule heading becomes a passage. The handbook has a title and version note at the top, but those aren't part of any rule and shouldn't be searched or cited."

---

## Question 2: How should `split_into_rules()` handle the rule's text boundaries?

**Options:**
- A. Take all text from the heading until the next heading (or end of file), including blank lines
- B. Take all text until the next heading, then trim leading and trailing whitespace
- C. Take only the first paragraph after the heading (stop at the first blank line)
- D. Take everything after the heading, including other headings at the same level

**Recommended:** B — take all text from after the heading until the next heading (or end of file), then trim spaces. Each rule may have multiple paragraphs, lists, or sections, and the locked test checks that FIN-001's text includes "2,500" (the Grade 3 limit), which is in a nested list.

**Why:** The locked test says "A rule's text should hold its own paragraph, with the limits" and "A rule's text must stop at the next rule's heading." This means: include everything up to the next `###` heading, but don't swallow the next rule.

[Answer]: B "The locked test says "A rule's text should hold its own paragraph, with the limits"

---

## Question 3: What should `search()` return if the index is empty or the question embedding fails?

**Options:**
- A. Return an empty list `[]`
- B. Raise an exception so the handler can show an error
- C. Return a list with a placeholder message like "Index unavailable"
- D. Fall back to keyword search instead of vector search

**Recommended:** B — raise an exception. The handler already has a try/except around `search_handbook()` that continues without handbook context if the search fails. If the index is missing, `open_collection()` raises `FileNotFoundError` with a helpful message, and if embedding fails, Gemini's client raises an exception.

**Why:** The given `open_collection()` already raises `FileNotFoundError` if the index is missing, so `search()` doesn't need to handle that case. Returning an empty list would hide the problem; raising an exception lets the handler log it and decide what to do.

[Answer]: "B The given `open_collection()` already raises `FileNotFoundError` if the index is missing, so `search()` doesn't need to handle that case."

---

## Question 4: How should `search()` handle Chroma's distance scores to ensure they're always 0 to 1?

**Options:**
- A. Trust that cosine distance is always 0 to 2, so `score = 1 - distance` gives -1 to 1, then clamp negatives to 0
- B. Use `max(0, min(1, 1 - distance))` to clamp the result between 0 and 1
- C. Treat any distance above 2 as an error and raise an exception
- D. Assume Chroma always returns 0 to 1 for cosine distance (no transformation needed)

**Recommended:** B — clamp to [0, 1] with `max(0, min(1, 1 - distance))`. Cosine distance should be 0 to 2 for normalized vectors, but numerical precision or special cases could give slightly different values. Clamping ensures the score is always in the expected range without breaking on edge cases.

**Why:** The rule says "The score is 1 minus the cosine distance that Chroma returns, kept between 0 and 1." The locked test checks `0.0 <= s <= 1.0` for all scores. Clamping is defensive and matches the requirement.

[Answer]: "B 
 The rule says "The score is 1 minus the cosine distance that Chroma returns, kept between 0 and 1.""

---

## Question 5: What order should `found_rule_ids()` return the rule IDs in?

**Options:**
- A. The order the reply first mentions them (e.g., if reply says "FIN-003 and FIN-001", return ["FIN-003", "FIN-001"])
- B. The order they appear in the passages (sorted by search score, best first)
- C. Alphabetical order (FIN-001, FIN-003, FIN-007, ...)
- D. The order they appear in the handbook (by rule number)

**Recommended:** A — the order the reply first mentions them. The function's docstring says "in the order the reply first names them", and the handler builds citations from this list, so the UI should show sources in the order the AI referenced them, not in some arbitrary sorted order.

**Why:** When reading an answer, it's natural to see sources in the order they were cited. If the reply says "Per FIN-003, you have 30 days. See also FIN-001 for limits," the citations should show FIN-003 first, then FIN-001.

[Answer]: "A When reading an answer, it's natural to see sources in the order they were cited."

---

## Question 6: Should `found_rule_ids()` include duplicate IDs if the reply mentions the same rule multiple times?

**Options:**
- A. Yes — if the reply says "FIN-001" three times, return ["FIN-001", "FIN-001", "FIN-001"]
- B. No — return each ID at most once, in the order it was first mentioned
- C. No — return each ID once, in the order of the last mention
- D. Yes, but only if the mentions are far apart in the reply

**Recommended:** B — return each ID at most once, in the order it was first mentioned. The locked test expects `["FIN-001"]` when the reply says "Per FIN-099 and FIN-001, meals are covered (FIN-001)." The list is used to build citations, and showing the same citation twice would confuse the user.

**Why:** Citations are meant to be unique sources. The order represents the narrative flow of the answer, but repeating a citation doesn't add information.

[Answer]: "B Citations are meant to be unique sources. The order represents the narrative flow of the answer, but repeating a citation doesn't add information.
"

---

## Assumptions I'm making

1. **The handbook format is consistent:** Every rule starts with `### **RULE-ID Title**` (like `### **FIN-001 Meals**`), and there are no nested or malformed headings. The saved handbook in `handbook/finance-policy.md` is the authoritative example.

2. **Chroma's cosine distance is 0 to 2:** For normalized vectors (which Gemini's embeddings should be), cosine distance is `1 - cosine_similarity`, giving a range of 0 (identical) to 2 (opposite directions). The score transformation `1 - distance` gives 1 (identical) to -1 (opposite), so clamping to [0, 1] is needed.

3. **The RULE_ID_PATTERN matches all valid rule IDs:** The regex `r'\b[A-Z]+-\d{3}\b'` (word boundary, capital letters, hyphen, 3 digits, word boundary) matches FIN-001, AUTO-001, HR-017, etc. Any ID in the handbook or in Gemini's reply will match this pattern.

4. **`found_rule_ids()` doesn't need to validate rule ID format:** If the reply says "FIN-001", we trust the regex to extract it. We don't need to check if the ID makes sense (e.g., FIN-999 vs. FIN-001), only whether the search actually found it.

5. **The passages list from `search()` has rule_id as a dict key:** Each passage dict returned by `search()` includes `passage["rule_id"]`, which `found_rule_ids()` uses to check if an ID was found. This is the structure the handler expects and the locked tests verify.

6. **Chroma's query() returns results in best-first order:** When we call `collection.query(query_embeddings=[...], n_results=TOP_K)`, Chroma returns the TOP_K closest results sorted by distance (smallest first). We don't need to re-sort them.

