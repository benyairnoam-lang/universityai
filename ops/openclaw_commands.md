# OpenClaw Run Commands

This runbook provides a step-by-step command sequence for binding and smoke-testing all four lecturer agents.

## 1) Verify Services

```bash
cd ~/universityAI
docker compose up -d
python3 scripts/health_check.py
```

## 2) List Agents

```bash
openclaw agents list --bindings
```

## 3) Refresh Course Identities

```bash
cd ~/universityAI/courses/operating_systems
openclaw agents set-identity --agent operating-systems-lecturer --from-identity

cd ~/universityAI/courses/computational_models
openclaw agents set-identity --agent computational-models-lecturer --from-identity

cd ~/universityAI/courses/advanced_programming
openclaw agents set-identity --agent advanced-programming-lecturer --from-identity

cd ~/universityAI/courses/regression
openclaw agents set-identity --agent regression-lecturer --from-identity
```

## 4) Restart OpenClaw Gateway

```bash
openclaw gateway restart
```

## 5) Identity Smoke Tests

```bash
openclaw agent --agent operating-systems-lecturer --session-id os-id-1 -m "Hello, who are you and which course do you teach?"
openclaw agent --agent computational-models-lecturer --session-id cm-id-1 -m "Hello, who are you and which course do you teach?"
openclaw agent --agent advanced-programming-lecturer --session-id ap-id-1 -m "Hello, who are you and which course do you teach?"
openclaw agent --agent regression-lecturer --session-id rg-id-1 -m "Hello, who are you and which course do you teach?"
```

## 6) RAG Tool Health Smoke

```bash
cd ~/universityAI
python3 rag/tools/openclaw_tool_cli.py operating-systems-lecturer health_check_rag '{}'
python3 rag/tools/openclaw_tool_cli.py computational-models-lecturer health_check_rag '{}'
python3 rag/tools/openclaw_tool_cli.py advanced-programming-lecturer health_check_rag '{}'
python3 rag/tools/openclaw_tool_cli.py regression-lecturer health_check_rag '{}'
```

## 7) Dashboard Upload + Ingest (recommended)

In Dashboard tool call, use `upload_and_ingest_pdf` with one of the payload forms:

1. Uploaded file path mode:
```json
{"doc_type":"lecture","uploaded_file_path":"/absolute/path/to/file.pdf"}
```

2. Base64 mode:
```json
{"doc_type":"practice","file_name":"sheet1.pdf","file_content_base64":"<base64>"}
```

The tool saves the PDF into the right course `docs/` folder and ingests automatically.

## 8) Retrieval Smoke Tests

```bash
cd ~/universityAI
python3 rag/tools/openclaw_tool_cli.py operating-systems-lecturer ask_course_rag '{"question":"Explain round robin quantum in simple steps","top_k":5}'
python3 rag/tools/openclaw_tool_cli.py computational-models-lecturer ask_course_rag '{"question":"Build DFA transition logic step by step","top_k":5}'
python3 rag/tools/openclaw_tool_cli.py advanced-programming-lecturer ask_course_rag '{"question":"Explain SOLID in Java with a simple example","top_k":5}'
python3 rag/tools/openclaw_tool_cli.py regression-lecturer ask_course_rag '{"question":"How do we interpret R squared and p-value?","top_k":5}'
```

## 9) Domain Tool Smoke Tests

```bash
cd ~/universityAI
python3 - <<'PY'
from rag.tools.openclaw_course_tools import OpenClawCourseTools

t = OpenClawCourseTools()
print(t.run_domain_tool("operating-systems-lecturer", "scheduling_simulator", {"processes":[{"pid":"P1","arrival":0,"burst":5},{"pid":"P2","arrival":1,"burst":3}],"quantum":2}))
print(t.run_domain_tool("computational-models-lecturer", "automata_table_builder", {"states":["q0","q1"],"alphabet":["0","1"],"transitions":{"q0":{"0":"q1"},"q1":{"1":"q0"}}}))
print(t.run_domain_tool("advanced-programming-lecturer", "code_explainer", {"code":"public class A { public static void main(String[] args) {} }"}))
print(t.run_domain_tool("regression-lecturer", "regression_calculator", {"x":[1,2,3],"y":[2,4,6]}))
PY
```

## 10) Dashboard Manual Validation

```bash
openclaw dashboard
```
