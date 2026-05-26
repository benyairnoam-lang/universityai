# Vector Store Design

Store model:

1. Shared Chroma deployment.
2. One collection per course.
3. Stable chunk IDs for idempotent re-ingestion.
4. Metadata-based filtering by course and document type.

Primary collections:

- `operating_systems`
- `computational_models`
- `advanced_programming`
- `regression`
