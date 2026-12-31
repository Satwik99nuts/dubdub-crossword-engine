"""Zero-based internal coordinates. Each occupied cell stores (letter, axis mask)."""

import re
from random import Random

from .candidates import Candidate

AXES = {1: (0, 1), 2: (1, 0)}


def place(board, answer, r, c, axis):
    dr, dc = AXES[axis]
    n = len(answer)
    if (r - dr, c - dc) in board or (r + dr * n, c + dc * n) in board:
        return
    result = board.copy()
    crosses = 0
    for i, ch in enumerate(answer):
        y, x = r + i * dr, c + i * dc
        if not (0 <= y < 9 and 0 <= x < 9):
            return
        if (y, x) in board:
            letter, used = board[y, x]
            if letter != ch or axis & used:
                return
            crosses += 1
        else:
            if (y + dc, x + dr) in board or (y - dc, x - dr) in board:
                return
            used = 0
        result[y, x] = (ch, used | axis)
    if not board or crosses:
        return result


def options(board, answer):
    if not board:
        for row in (4, 2, 6, 0):
            yield row, (9 - len(answer)) // 2, 1
        return
    seen = set()
    for (y, x), (ch, used) in board.items():
        if used == 3:
            continue
        axis = 3 - used
        dr, dc = AXES[axis]
        for i, letter in enumerate(answer):
            key = y - i * dr, x - i * dc, axis
            if letter == ch and key not in seen:
                seen.add(key)
                yield key


def build(
    pool: list[Candidate], headline_goal: int, seed: int = 42, budget: int = 3500
):
    rng = Random(seed)
    pool = list(pool)
    rng.shuffle(pool)
    pool.sort(key=lambda w: w.quality, reverse=True)
    if len({w.url for w in pool}) < 8:
        raise ValueError("Need at least eight distinct usable articles")
    best = None
    solutions = 0

    def search(board, chosen, headlines):
        nonlocal budget, best, solutions
        budget -= 1
        topics = [w.topic for w, *_ in chosen]
        if len(chosen) == 8:
            solutions += 1
            ys, xs = zip(*board)
            area = (max(ys) - min(ys) + 1) * (max(xs) - min(xs) + 1)
            score = (
                -abs(headlines - headline_goal),
                len(set(topics)),
                sum(mask == 3 for _, mask in board.values()),
                sum(w.quality for w, *_ in chosen),
                -area,
            )
            if best is None or score > best[0]:
                best = score, board, chosen
            return
        urls = {w.url for w, *_ in chosen}
        want_headline = headlines < round(headline_goal * (len(chosen) + 1) / 8)
        ranked = sorted(
            pool, key=lambda w: (w.headline != want_headline, topics.count(w.topic))
        )
        for w in ranked:
            if w.url in urls or any(
                re.search(rf"\b{w.answer}\b", other.clue, re.IGNORECASE)
                or re.search(rf"\b{other.answer}\b", w.clue, re.IGNORECASE)
                for other, *_ in chosen
            ):
                continue
            for r, c, axis in options(board, w.answer):
                if budget <= 0 or solutions >= 24:
                    return
                updated = place(board, w.answer, r, c, axis)
                if updated:
                    search(updated, chosen + [(w, r, c, axis)], headlines + w.headline)

    search({}, [], 0)
    if not best:
        raise ValueError("No connected solution within node budget")
    _, board, chosen = best
    grid = ["".join(board.get((r, c), ("#",))[0] for c in range(9)) for r in range(9)]
    starts = sorted({(r, c) for _, r, c, _ in chosen})
    entries = {}
    for w, r, c, axis in sorted(chosen, key=lambda e: e[1:]):
        direction = "across" if axis == 1 else "down"
        key = str(starts.index((r, c)) + 1) + direction[0].upper()
        entries[key] = (w, direction, r + 1, c + 1)
    return grid, entries
