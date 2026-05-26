# OpenClaw Runtime Integration Notes

Use `OpenClawCourseTools` as the integration facade for lecturer agents.

## RAG Methods

- `ingest_course_pdf`
- `ask_course_rag`
- `list_course_sources`
- `delete_course_source`
- `health_check_rag`

## Domain Method

- `run_domain_tool(agent_name, tool_name, payload)`

## Architecture

- Domain tools live inside each course workspace under `courses/<course>/tools/`.
- `rag/tools/openclaw_course_tools.py` only orchestrates and enforces access rules.

Runtime guard rules:

1. Agent can only use its own `course_id` in RAG requests.
2. Agent can only call domain tools assigned to its own course.
