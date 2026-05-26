"""Domain tools for Advanced Programming course."""

from __future__ import annotations

import re


def code_explainer(code: str) -> dict:
    classes = re.findall(r"\bclass\s+([A-Za-z_][A-Za-z0-9_]*)", code)
    methods = re.findall(r"(?:public|private|protected)?\s*(?:static\s+)?[A-Za-z_][A-Za-z0-9_<>\[\]]*\s+([A-Za-z_][A-Za-z0-9_]*)\s*\(", code)
    flow = "Constructors and methods execute according to call order in the code paths."
    bugs = []
    if "==" in code and "String" in code:
        bugs.append("Potential String comparison with == instead of equals")
    if "catch (Exception" in code:
        bugs.append("Generic exception catch may hide specific failures")
    return {
        "classes": sorted(set(classes)),
        "methods": sorted(set(methods)),
        "flow_summary": flow,
        "common_bugs": bugs,
    }


def code_checker(code: str) -> dict:
    issues = []
    if "System.out.println" in code:
        issues.append("Consider using logger instead of System.out.println")
    if "public static void main" not in code and "class" in code:
        issues.append("No entry point found (this may be fine for library code)")
    return {"issue_count": len(issues), "issues": issues}


def unit_test_helper(expected: str, actual: str) -> dict:
    passed = expected == actual
    return {
        "passed": passed,
        "expected": expected,
        "actual": actual,
        "hint": "Compare whitespace, casing, and side effects if test failed." if not passed else "Test output matches.",
    }
