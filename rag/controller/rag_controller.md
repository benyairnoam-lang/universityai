# RAG Controller Design

The RAG controller is the central logic layer between lecturer agents and the vector store.

Responsibilities:

1. Validate `course_id` and input payload.
2. Resolve the target course collection.
3. Execute retrieval with configured parameters.
4. Return normalized chunks, source metadata, and no-context status when needed.
