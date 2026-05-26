# Regression Tools Layer

This folder contains all regression tool implementations and their formal contracts.

## Files

- `regression_tools.py`: lightweight core tools.
- `lrep_stats_tools.py`: advanced statistics toolkit integrated into runtime.
- `contracts/`: JSON input/output contracts per runtime-active tool.
- `tools_registry.json`: machine-readable catalog (purpose + usage + schema links).
- `TOOLS_CATALOG.md`: human-readable catalog for lecturers and maintainers.

## Rule

When adding a new runtime tool, update all of the following in the same commit:

1. `rag/tools/openclaw_course_tools.py` routing.
2. `tools_registry.json` entry.
3. `contracts/<tool>.input.schema.json` and `contracts/<tool>.output.schema.json`.
4. `courses/regression/skills/regression_lecturer/SKILL.md` tool selection policy.
5. tests under `tests/`.
