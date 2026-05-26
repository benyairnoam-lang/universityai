from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import Any

from courses.computational_models.tools.auto_pipeline.material_analyzer import analyze_materials, to_dict
from courses.computational_models.tools.auto_pipeline.tool_spec_generator import generate_specs, to_dict as specs_to_dict
from tooling.tool_generator import generate_tool


def _run_generated_tests(project_root: Path) -> dict[str, Any]:
    cmd = [sys.executable, "-m", "unittest", "discover", "-s", str(project_root / "tests/generated"), "-p", "test_*.py"]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    return {
        "ok": proc.returncode == 0,
        "returncode": proc.returncode,
        "stdout": proc.stdout,
        "stderr": proc.stderr,
        "command": " ".join(cmd),
    }


def auto_generate_tools_from_docs(course_id: str, project_root: str | Path = "/Applications/noam/UniversityAI") -> dict[str, Any]:
    if course_id != "computational_models":
        raise ValueError("current orchestrator supports computational_models only")

    root = Path(project_root).resolve()
    docs_dir = root / "courses" / course_id / "docs"

    analysis = analyze_materials(docs_dir)
    analysis_dict = to_dict(analysis)
    specs = generate_specs(analysis_dict)

    generated = []
    for spec in specs:
        out = generate_tool(course_id=course_id, prompt=spec.prompt, project_root=root)
        generated.append(out)

    tests = _run_generated_tests(root)

    return {
        "course_id": course_id,
        "analysis": analysis_dict,
        "specs": specs_to_dict(specs),
        "generated_count": len(generated),
        "generated": generated,
        "tests": tests,
        "status": "ok" if tests["ok"] else "failed_tests",
    }


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: python3 -m courses.computational_models.tools.auto_pipeline.orchestrator <course_id>")
        return 2
    course_id = sys.argv[1]
    out = auto_generate_tools_from_docs(course_id)
    print(json.dumps(out, ensure_ascii=True, indent=2))
    return 0 if out["tests"]["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
