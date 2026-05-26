# RAG Service

`rag_service.py` is the shared runtime for ingestion and retrieval.

## Implemented Methods

- `ingest_course_pdf`
- `ask_course_rag`
- `list_course_sources`
- `delete_course_source`
- `health_check_rag`

## Notes

1. PDF parsing uses `pypdf`.
2. Storage uses local `chromadb.PersistentClient`.
3. Embeddings are deterministic local vectors for stable offline behavior.
4. `course_id` validation and workspace-bound file checks are enforced.

## Next Work

- Replace local deterministic embeddings with production embedding provider when approved.
- Add richer source grouping and ranking diagnostics.
