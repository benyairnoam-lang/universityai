from __future__ import annotations

import json
from pathlib import Path

from courses.computational_models.tools.auto_pipeline.material_analyzer import analyze_materials, to_dict
from courses.computational_models.tools.auto_pipeline.tool_spec_generator import generate_specs
from tooling.tool_generator import generate_tool


def run(project_root: str | Path = "/Applications/noam/UniversityAI") -> dict:
    root = Path(project_root)
    docs_dir = root / "courses/computational_models/docs"

    analysis = analyze_materials(docs_dir)
    specs = generate_specs(to_dict(analysis))

    generated = []
    for spec in specs:
        out = generate_tool(
            course_id="computational_models",
            prompt=spec.prompt,
            project_root=root,
        )
        generated.append(out)

    return {
        "analysis": to_dict(analysis),
        "spec_count": len(specs),
        "generated": generated,
    }


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=True, indent=2))
