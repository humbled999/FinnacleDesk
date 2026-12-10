# G.U.I.D.E. state — Module 2 (RAG over the handbook)

- **Current stage:** Complete
- **Stages done:** Start, Requirements, Execution plan, Code generation plan, Code and test run, Finish
- **Next stage:** (Module 2 complete; next module starts at Start)

## Summary

Implemented RAG pipeline with three functions:
- `split_into_rules()` in `build_index.py` — parses handbook into 12 rules using RULE_ID_PATTERN
- `search()` in `handbook_search.py` — hybrid search: direct ID lookup for explicitly mentioned rules + semantic similarity for the rest (score = 1 - cosine_distance, clamped to [0,1])
- `found_rule_ids()` in `handbook_search.py` — filters citations to only rules the search found, excluding made-up IDs like FIN-099

All tests pass:
- Unit tests: 6 passed, 1 skipped
- Build index: 12 rules indexed
- Live search (semantic): "What is my meal limit?" cites FIN-001 (score 0.72)
- Live search (explicit IDs): "Tell me rule FIN-001 and FIN-003" cites both (score 1.0 each)
- Live search (fake rule): "What does rule FIN-099 say?" shows no citation
- System check: 8/8 PASS

## Commits

1. **2c5077d** - "Module 2: answers from the handbook" (initial RAG implementation)
2. **4cf3b4f** - "Add hybrid search: combine direct ID lookup with semantic search" (enhancement to handle explicit rule ID requests)
