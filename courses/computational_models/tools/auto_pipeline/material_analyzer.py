from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from pypdf import PdfReader

TOPIC_KEYWORDS = {
    "dfa": ["dfa", "deterministic finite automaton"],
    "nfa": ["nfa", "nondeterministic"],
    "regex": ["regex", "regular expression"],
    "regular_languages": ["regular language"],
    "pumping_lemma": ["pumping lemma"],
    "cfg": ["cfg", "context free grammar", "grammar"],
    "pda": ["pda", "pushdown automaton"],
    "turing": ["turing"],
    "decidability": ["decidable", "undecidable", "decidability"],
    "reduction": ["reduction", "reduce"],
}

EXERCISE_PATTERNS = {
    "convert_nfa_to_dfa": ["convert nfa to dfa", "subset construction"],
    "build_transition_table": ["transition table"],
    "prove_non_regular": ["prove", "not regular", "pumping lemma"],
    "cfg_derivation": ["derive", "derivation", "parse tree"],
}


@dataclass
class MaterialAnalysis:
    files_scanned: int
    pages_scanned: int
    topics: dict[str, int]
    exercise_patterns: dict[str, int]


def _extract_text(pdf_path: Path) -> list[str]:
    pages: list[str] = []
    reader = PdfReader(str(pdf_path))
    for page in reader.pages:
        pages.append((page.extract_text() or "").lower())
    return pages


def analyze_materials(docs_dir: str | Path) -> MaterialAnalysis:
    docs = Path(docs_dir)
    topics = {k: 0 for k in TOPIC_KEYWORDS}
    patterns = {k: 0 for k in EXERCISE_PATTERNS}
    files = 0
    pages = 0

    for pdf in sorted(docs.glob("*.pdf")):
        files += 1
        page_texts = _extract_text(pdf)
        pages += len(page_texts)
        for txt in page_texts:
            for topic, kws in TOPIC_KEYWORDS.items():
                if any(kw in txt for kw in kws):
                    topics[topic] += 1
            for pat, kws in EXERCISE_PATTERNS.items():
                if all(any(k in txt for k in kws_part.split("|")) for kws_part in ["|".join(kws)]):
                    # fallback style; keep simple count by presence of any keyword
                    if any(k in txt for k in kws):
                        patterns[pat] += 1

    return MaterialAnalysis(
        files_scanned=files,
        pages_scanned=pages,
        topics=topics,
        exercise_patterns=patterns,
    )


def to_dict(analysis: MaterialAnalysis) -> dict[str, Any]:
    return {
        "files_scanned": analysis.files_scanned,
        "pages_scanned": analysis.pages_scanned,
        "topics": analysis.topics,
        "exercise_patterns": analysis.exercise_patterns,
    }
