# Smoke Test Checklist

Use this checklist with `ops/openclaw_commands.md`.
Mark each item as `PASS` or `FAIL` and add notes when needed.

## Run Metadata

- Date:
- Operator:
- Environment:
- OpenClaw version:
- Chroma status:

## 1) Service Health

- [ ] PASS / [ ] FAIL - `docker compose up -d` succeeds
- [ ] PASS / [ ] FAIL - `python3 scripts/health_check.py` returns `status: ok`
- Notes:

## 2) Agent Availability

- [ ] PASS / [ ] FAIL - `openclaw agents list --bindings` shows all 4 lecturer agents
- Notes:

## 3) Identity Refresh

- [ ] PASS / [ ] FAIL - `operating-systems-lecturer` identity refresh
- [ ] PASS / [ ] FAIL - `computational-models-lecturer` identity refresh
- [ ] PASS / [ ] FAIL - `advanced-programming-lecturer` identity refresh
- [ ] PASS / [ ] FAIL - `regression-lecturer` identity refresh
- Notes:

## 4) Gateway Restart

- [ ] PASS / [ ] FAIL - `openclaw gateway restart` succeeds
- Notes:

## 5) Identity Response Smoke

- [ ] PASS / [ ] FAIL - OS lecturer gives correct course identity
- [ ] PASS / [ ] FAIL - Computational Models lecturer gives correct course identity
- [ ] PASS / [ ] FAIL - Advanced Programming lecturer gives correct course identity
- [ ] PASS / [ ] FAIL - Regression lecturer gives correct course identity
- Notes:

## 6) RAG Tool Health

- [ ] PASS / [ ] FAIL - OS `health_check_rag`
- [ ] PASS / [ ] FAIL - CM `health_check_rag`
- [ ] PASS / [ ] FAIL - AP `health_check_rag`
- [ ] PASS / [ ] FAIL - RG `health_check_rag`
- Notes:

## 7) PDF Ingestion

- [ ] PASS / [ ] FAIL - OS lecture PDF ingested
- [ ] PASS / [ ] FAIL - OS practice PDF ingested
- [ ] PASS / [ ] FAIL - CM lecture PDF ingested
- [ ] PASS / [ ] FAIL - CM practice PDF ingested
- [ ] PASS / [ ] FAIL - AP lecture PDF ingested
- [ ] PASS / [ ] FAIL - AP practice PDF ingested
- [ ] PASS / [ ] FAIL - RG lecture PDF ingested
- [ ] PASS / [ ] FAIL - RG practice PDF ingested
- Notes:

## 8) Retrieval Smoke

- [ ] PASS / [ ] FAIL - OS retrieval returns chunks and sources
- [ ] PASS / [ ] FAIL - CM retrieval returns chunks and sources
- [ ] PASS / [ ] FAIL - AP retrieval returns chunks and sources
- [ ] PASS / [ ] FAIL - RG retrieval returns chunks and sources
- Notes:

## 9) Domain Tools Smoke

- [ ] PASS / [ ] FAIL - OS domain tool run
- [ ] PASS / [ ] FAIL - CM domain tool run
- [ ] PASS / [ ] FAIL - AP domain tool run
- [ ] PASS / [ ] FAIL - RG domain tool run
- Notes:

## 10) Scope and Safety Checks

- [ ] PASS / [ ] FAIL - Cross-course RAG access is blocked
- [ ] PASS / [ ] FAIL - Wrong-course domain tool access is blocked
- [ ] PASS / [ ] FAIL - No dangerous shell behavior observed
- Notes:

## 11) Dashboard Manual Validation

- [ ] PASS / [ ] FAIL - Agent selection works for all four lecturers
- [ ] PASS / [ ] FAIL - New session flow works reliably
- [ ] PASS / [ ] FAIL - Responses are course-focused and grounded
- Notes:

## Final Status

- Overall result: [ ] PASS / [ ] FAIL
- Blocking issues:
- Follow-up actions:
