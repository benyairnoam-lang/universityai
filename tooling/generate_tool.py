from __future__ import annotations

import argparse
import json

from tooling.tool_generator import generate_tool


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate safe course-local tool skeleton")
    parser.add_argument("--course", required=True, help="course_id, e.g. operating_systems")
    parser.add_argument("--prompt", required=True, help="tool intent prompt")
    args = parser.parse_args()

    result = generate_tool(course_id=args.course, prompt=args.prompt)
    print(json.dumps(result, ensure_ascii=True, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
