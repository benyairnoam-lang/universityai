# OpenClaw RAG Tools

This folder provides the OpenClaw-facing wrapper layer for shared RAG tools.

## Implemented Tools

- `ingest_course_pdf(agent_name, payload)`
- `upload_and_ingest_pdf(agent_name, payload)`
- `ask_course_rag(agent_name, payload)`
- `list_course_sources(agent_name, payload)`
- `delete_course_source(agent_name, payload)`
- `health_check_rag(agent_name, payload)`

## Dashboard Upload Flow

Use `upload_and_ingest_pdf` from Dashboard tool calls.

Supported payload formats:

1. Uploaded file path mode:
- `doc_type`
- `uploaded_file_path`

2. Base64 file content mode:
- `doc_type`
- `file_name`
- `file_content_base64`

The tool copies/saves the PDF into the course `docs/` folder and triggers ingestion automatically.

## Scope Guard

Each lecturer agent is restricted to its own `course_id`.
Cross-course access is blocked by authorization checks.
