"""Domain tools for Computational Models course."""

from __future__ import annotations


def automata_table_builder(states: list[str], alphabet: list[str], transitions: dict) -> list[dict]:
    table = []
    for s in states:
        row = {"state": s}
        for a in alphabet:
            row[a] = transitions.get(s, {}).get(a, "-")
        table.append(row)
    return table


def nfa_to_dfa_helper(states: list[str], alphabet: list[str], transitions: dict, start_state: str) -> dict:
    start = frozenset([start_state])
    unprocessed = [start]
    seen = {start}
    dfa_transitions: dict[str, dict[str, str]] = {}

    while unprocessed:
        cur = unprocessed.pop(0)
        cur_name = "{" + ",".join(sorted(cur)) + "}"
        dfa_transitions[cur_name] = {}
        for sym in alphabet:
            nxt = set()
            for st in cur:
                targets = transitions.get(st, {}).get(sym, [])
                nxt.update(targets)
            nxt_fs = frozenset(nxt)
            nxt_name = "{" + ",".join(sorted(nxt_fs)) + "}" if nxt_fs else "{}"
            dfa_transitions[cur_name][sym] = nxt_name
            if nxt_fs and nxt_fs not in seen:
                seen.add(nxt_fs)
                unprocessed.append(nxt_fs)

    return {"start_state": "{" + start_state + "}", "transitions": dfa_transitions}


def regex_checker(pattern: str, samples: list[str]) -> dict:
    import re

    compiled = re.compile(pattern)
    out = []
    for s in samples:
        out.append({"sample": s, "matches": bool(compiled.fullmatch(s))})
    return {"pattern": pattern, "results": out}
