# universityAI

universityAI is a local OpenClaw-based multi-agent study platform for university courses.
Each course has a dedicated lecturer agent, isolated workspace, course files, and course-specific behavior.

## Lecturer Agents

1. `operating-systems-lecturer` (Operating Systems)
2. `computational-models-lecturer` (Computational Models)
3. `advanced-programming-lecturer` (Advanced Programming)
4. `regression-lecturer` (Regression)

## Current Milestone

- OpenClaw workspaces for all four course lecturers
- Per-course identity and behavior files
- Per-course lecturer skill files
- Shared study rules and answer style guidance
- RAG architecture skeleton files only

This milestone does not include:

- Production RAG implementation
- Automatic router agent
- External channels or web search
- Dangerous shell behavior

## Planned Next Milestones

1. RAG ingestion pipeline for PDF course files
2. Shared Chroma service with one collection per course
3. Retrieval tool integration for each lecturer
4. Course-specific solving tools
5. Optional router agent in a later milestone
