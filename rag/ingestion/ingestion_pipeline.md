# Ingestion Pipeline Design

Pipeline flow:

1. Scan course files (PDF only in the current scope).
2. Classify by `doc_type` (`lecture` or `practice`).
3. Extract text and split into chunks.
4. Generate short chunk summary.
5. Create embedding vectors.
6. Upsert into the mapped course collection with stable chunk IDs.
