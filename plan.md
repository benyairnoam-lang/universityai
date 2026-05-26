# Project Plan Contract - universityAI

This file is the project execution contract. We will plan and implement the project according to this document.

## Scope and Principles

1. OpenClaw is the runtime and management layer for the full system.
2. The project remains local-first.
3. Work only inside the `~/universityAI` project workspace.
4. No automatic router in the current milestone.
5. No external channels or web search in the current milestone.
6. No dangerous shell behavior for lecturer agents.
7. All Markdown documentation in this repository must remain English-only.

## System Goal

Build a private multi-agent university study platform where each course has a dedicated lecturer agent with:

- clear identity
- course-specific behavior
- isolated workspace
- course notes and documents
- later: scoped RAG retrieval and course tools

## Agent Set

1. `operating-systems-lecturer`
2. `computational-models-lecturer`
3. `advanced-programming-lecturer`
4. `regression-lecturer`

## Architecture Direction

1. One shared RAG service.
2. Separate course collections:
   - `operating_systems`
   - `computational_models`
   - `advanced_programming`
   - `regression`
3. Common retrieval interface:
   - `ask_course_rag(course_id, question, top_k)`
4. Common ingestion interface:
   - `ingest_course_pdf(course_id, doc_type, file_path)`

## Document Types for RAG

We use two document types per course:

1. `lecture`
2. `practice`

Upload and ingestion must keep `doc_type` in metadata.

## Chunk Record Standard

Each stored chunk should include:

- `course_id`
- `doc_type`
- `source_file`
- `page_number`
- `chunk_id` (stable)
- `chunk_text`
- `chunk_summary`
- `embedding`
- `ingested_at`

## Delivery Phases

### Phase 1 - Workspace and Identity Baseline

- Ensure all course workspaces and core files exist.
- Ensure each lecturer identity is explicit and course-specific.
- Ensure skills are present and scoped.

### Phase 2 - RAG Config and Infrastructure

- Keep shared RAG skeleton structure.
- Run shared Chroma through Docker.
- Maintain course mapping and RAG settings files.

### Phase 3 - PDF Ingestion Pipeline

- Parse PDF files.
- Apply document-type-aware chunking.
- Generate short chunk summaries.
- Create embeddings and upsert by stable IDs.

### Phase 4 - Retrieval Layer

- Implement course-scoped retrieval only.
- Return chunks with clear source metadata.
- Return explicit no-context result when needed.

### Phase 5 - OpenClaw Tool Integration

- Expose RAG tools safely for lecturer agents.
- Connect each lecturer to retrieval flow.

### Phase 6 - Course-Specific Solving Tools

- Add domain tools per course after RAG is stable.

### Phase 7 - Quality, Testing, and Hardening

- Add unit, integration, and end-to-end tests.
- Add operational checks and runbooks.

## Testing Policy

Each phase must include:

1. Unit tests for core logic.
2. Integration tests for component wiring.
3. End-to-end smoke tests with realistic prompts.
4. Documentation updates in repository Markdown files.

## Change Control

1. Any major architecture change must be recorded in this file.
2. New phases must be appended, not implied.
3. Work should follow this plan unless explicitly revised.
