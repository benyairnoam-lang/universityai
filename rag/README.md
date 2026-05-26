# RAG Layer

This folder contains the shared RAG architecture and implementation for universityAI.

## Current Status

Phase 3 and Phase 4 are implemented:

1. PDF ingestion pipeline
2. Course-scoped retrieval pipeline

## Implemented Flow

1. `ingest_course_pdf(course_id, doc_type, file_path)`
2. Parse PDF pages
3. Chunk text (doc-type aware for `lecture` and `practice`)
4. Create short chunk summaries
5. Create local deterministic embeddings
6. Upsert to course collection in Chroma
7. Query through `ask_course_rag(course_id, question, top_k)`

## Course Isolation

Retrieval is scoped by `course_id` through per-course collections:

- `operating_systems`
- `computational_models`
- `advanced_programming`
- `regression`

## Config Files

- `rag/config/courses_map.yaml`
- `rag/config/rag_settings.yaml`

## Contracts

Tool contracts are under `rag/contracts`:

- `ingest_course_pdf`
- `ask_course_rag`
- `list_course_sources`
- `delete_course_source`
- `health_check_rag`

## Tests

Run all RAG tests:

```bash
python3 -m unittest discover -s rag/tests -p 'test_*.py'
```
