from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from pypdf import PdfReader

TOPIC_KEYWORDS = {
    "processes": ["process", "processes"],
    "threads": ["thread", "threads"],
    "scheduling": ["scheduling", "scheduler", "round robin", "quantum"],
    "deadlocks": ["deadlock", "deadlocks"],
    "synchronization": ["mutex", "semaphore", "synchronization", "critical section"],
    "memory": ["memory", "paging", "segmentation", "virtual memory"],
    "file_systems": ["file system", "inode", "directory"],
}

EXERCISE_PATTERNS = {
    "round_robin": ["round robin", "quantum"],
    "scheduling_metrics": ["waiting time", "turnaround"],
    "deadlock_detection": ["deadlock", "resource allocation"],
    "sync_problem": ["semaphore", "mutex", "critical section"],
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
