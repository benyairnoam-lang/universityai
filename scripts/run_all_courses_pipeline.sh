#!/usr/bin/env bash
set -euo pipefail

ROOT="/Applications/noam/UniversityAI"
cd "$ROOT"

python3 - <<'PY'
from pathlib import Path
import json, subprocess

ROOT = Path('/Applications/noam/UniversityAI')
COURSES = {
    'operating_systems': 'operating-systems-lecturer',
    'computational_models': 'computational-models-lecturer',
    'advanced_programming': 'advanced-programming-lecturer',
    'regression': 'regression-lecturer',
}


def infer_doc_type(name: str) -> str:
    n = name.lower()
    return 'practice' if any(x in n for x in ['practice', 'exercise', 'sheet', 'תרגול']) else 'lecture'


def run(cmd: list[str]) -> int:
    print('\n$ ' + ' '.join(cmd))
    proc = subprocess.run(cmd)
    return proc.returncode

print('=== STEP 1: INGEST ALL PDFs INTO RAG ===')
for course_id, agent in COURSES.items():
    docs = ROOT / 'courses' / course_id / 'docs'
    pdfs = sorted(docs.glob('*.pdf'))
    if not pdfs:
        print(f'-- {course_id}: no PDFs found in {docs}')
        continue
    for pdf in pdfs:
        payload = json.dumps({'doc_type': infer_doc_type(pdf.name), 'file_path': str(pdf)})
        print(f'-- ingest {course_id}: {pdf.name}')
        run(['python3', '-m', 'rag.tools.openclaw_tool_cli', agent, 'ingest_course_pdf', payload])

print('\n=== STEP 2: AUTO-GENERATE TOOLS PER COURSE ===')
orchestrators = [
    ('courses.operating_systems.tools.auto_pipeline.orchestrator', 'operating_systems'),
    ('courses.computational_models.tools.auto_pipeline.orchestrator', 'computational_models'),
    ('courses.advanced_programming.tools.auto_pipeline.orchestrator', 'advanced_programming'),
    ('courses.regression.tools.auto_pipeline.orchestrator', 'regression'),
]
for mod, course_id in orchestrators:
    print(f'-- generate tools for {course_id}')
    run(['python3', '-m', mod, course_id])

print('\n=== STEP 3: QUICK SOURCE COUNTS ===')
for _, agent in COURSES.items():
    run(['python3', '-m', 'rag.tools.openclaw_tool_cli', agent, 'list_course_sources', '{}'])

print('\nDONE: full pipeline completed.')
PY
