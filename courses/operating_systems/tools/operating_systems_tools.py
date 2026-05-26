"""Domain tools for Operating Systems course."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Process:
    pid: str
    arrival: int
    burst: int


def scheduling_simulator(processes: list[dict], quantum: int) -> dict:
    if quantum <= 0:
        raise ValueError("quantum must be positive")
    queue = [Process(**p) for p in processes]
    queue.sort(key=lambda p: p.arrival)

    t = 0
    ready: list[Process] = []
    i = 0
    remaining = {p.pid: p.burst for p in queue}
    completion: dict[str, int] = {}
    timeline: list[dict] = []

    while len(completion) < len(queue):
        while i < len(queue) and queue[i].arrival <= t:
            ready.append(queue[i])
            i += 1

        if not ready:
            t = queue[i].arrival
            continue

        cur = ready.pop(0)
        run = min(quantum, remaining[cur.pid])
        start = t
        t += run
        remaining[cur.pid] -= run
        timeline.append({"pid": cur.pid, "start": start, "end": t})

        while i < len(queue) and queue[i].arrival <= t:
            ready.append(queue[i])
            i += 1

        if remaining[cur.pid] > 0:
            ready.append(cur)
        else:
            completion[cur.pid] = t

    stats = []
    for p in queue:
        tat = completion[p.pid] - p.arrival
        wait = tat - p.burst
        stats.append({"pid": p.pid, "waiting_time": wait, "turnaround_time": tat})

    avg_wait = sum(s["waiting_time"] for s in stats) / len(stats)
    return {"timeline": timeline, "stats": stats, "average_waiting_time": avg_wait}


def gantt_chart_builder(timeline: list[dict]) -> str:
    if not timeline:
        return ""
    parts = []
    for seg in timeline:
        parts.append(f"[{seg['start']}-{seg['end']}] {seg['pid']}")
    return " | ".join(parts)
