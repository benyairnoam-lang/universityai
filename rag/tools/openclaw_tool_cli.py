"""Simple CLI bridge for local OpenClaw tool execution tests.

Usage:
python3 rag/tools/openclaw_tool_cli.py <agent_name> <tool_name> '<json_payload>'
"""

from __future__ import annotations

import json
import sys

from rag.tools.openclaw_rag_tools import OpenClawRagTools


def main() -> int:
    if len(sys.argv) != 4:
        print("Usage: python3 rag/tools/openclaw_tool_cli.py <agent_name> <tool_name> '<json_payload>'")
        return 2

    agent_name = sys.argv[1]
    tool_name = sys.argv[2]
    payload = json.loads(sys.argv[3])

    tools = OpenClawRagTools()
    tool = getattr(tools, tool_name, None)
    if tool is None:
        print(json.dumps({"error": "unknown tool"}))
        return 2

    result = tool(agent_name, payload)
    print(json.dumps(result, ensure_ascii=True, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
