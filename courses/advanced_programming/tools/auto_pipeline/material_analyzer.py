from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from pypdf import PdfReader

TOPIC_KEYWORDS = {
    "java": ["java", "jvm"],
    "oop": ["object-oriented", "class", "inheritance", "polymorphism"],
    "solid": ["solid", "single responsibility", "dependency inversion"],
    "collections": ["collection", "list", "map", "set"],
    "generics": ["generic", "typeparam", "template"],
    "exceptions": ["exception", "try", "catch"],
    "threads": ["thread", "concurrency", "synchronized"],
    "testing": ["unit test", "junit", "assert"],
    "patterns": ["design pattern", "factory", "observer", "strategy"],
}

EXERCISE_PATTERNS = {
    "debugging": ["bug", "debug", "fix"],
    "code_reading": ["explain code", "trace", "flow"],
    "testing_task": ["unit test", "test case"],
    "refactor": ["refactor", "clean code"],
}


@dataclass
class MaterialAnalysis:
    files_scanned: int
    pages_scanned: int
    topics: dict[str, int]
    exercise_patterns: dict[str, int]


def _extract_text(pdf_path: Path) -> list[str]:
    reader = PdfReader(str(pdf_path))
    return [(p.extract_text() or "").lower() for p in reader.pages]


def analyze_materials(docs_dir: str | Path) -> MaterialAnalysis:
    docs = Path(docs_dir)
    topics = {k: 0 for k in TOPIC_KEYWORDS}
    patterns = {k: 0 for k in EXERCISE_PATTERNS}
    files = 0
    pages = 0

    for pdf in sorted(docs.glob("*.pdf")):
        files += 1
        texts = _extract_text(pdf)
        pages += len(texts)
        for txt in texts:
            for topic, kws in TOPIC_KEYWORDS.items():
                if any(kw in txt for kw in kws):
                    topics[topic] += 1
            for pat, kws in EXERCISE_PATTERNS.items():
                if any(kw in txt for kw in kws):
                    patterns[pat] += 1

    return MaterialAnalysis(files, pages, topics, patterns)


def to_dict(analysis: MaterialAnalysis) -> dict[str, Any]:
    return {
        "files_scanned": analysis.files_scanned,
        "pages_scanned": analysis.pages_scanned,
        "topics": analysis.topics,
        "exercise_patterns": analysis.exercise_patterns,
    }
