# G.U.I.D.E. state — Module 2 (RAG over the handbook)

- **Current stage:** Finish (Deploy) — key check, then commit
- **Stages done:** Start, Requirements, Execution plan, Code generation plan, Code and test run
- **Next stage:** (Module 2 complete; next module starts at Start)

## Summary

Implemented RAG pipeline with three functions:
- `split_into_rules()` in `build_index.py` — parses handbook into 12 rules using RULE_ID_PATTERN
- `search()` in `handbook_search.py` — finds TOP_K closest passages by semantic similarity (score = 1 - cosine_distance, clamped to [0,1])
- `found_rule_ids()` in `handbook_search.py` — filters citations to only rules the search found, excluding made-up IDs like FIN-099

All tests pass:
- Unit tests: 6 passed, 1 skipped
- Build index: 12 rules indexed
- Live search (real rule): FIN-001 cited correctly
- Live search (fake rule): FIN-099 NOT cited
- System check: 8/8 PASS
