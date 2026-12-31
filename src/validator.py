"""Independent maximal-run scanner, flood fill, evidence check and play replay."""

import re
from datetime import date

from .scorer import LIMITS


def require(condition, message):
    if not condition:
        raise ValueError(message)


def scan(grid):
    require(
        len(grid) == 9 and all(re.fullmatch("[A-Z#]{9}", row) for row in grid),
        "grid bounds",
    )
    runs = []
    for direction, rows in [("across", grid), ("down", map("".join, zip(*grid)))]:
        for i, row in enumerate(rows, 1):
            for m in re.finditer("[A-Z]{2,}", row):
                pos = (i, m.start() + 1)
                runs.append(
                    (pos if direction == "across" else pos[::-1], direction, m.group())
                )
    starts = sorted({pos for pos, _, _ in runs})
    cells = {
        (i, j) for i, row in enumerate(grid) for j, ch in enumerate(row) if ch != "#"
    }
    todo = list(cells)[:1]
    while todo:
        r, c = todo.pop()
        if (r, c) in cells:
            cells.remove((r, c))
            todo.extend([(r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)])
    require(not cells, "disconnected")
    return {
        str(starts.index(pos) + 1) + d[0].upper(): (d, *pos, word)
        for pos, d, word in sorted(runs)
    }


def validate(puzzle, articles):
    day = puzzle["news_date"]
    date.fromisoformat(day)
    words = puzzle["words"]
    runs = scan(puzzle["grid"])
    require(
        len(words) == len(runs) == len({w["answer"] for w in words}) == 8,
        "eight unique runs",
    )
    require([w["id"] for w in words] == list(runs), "numbering")
    sources = {a["url"]: a for a in articles}
    for w in words:
        answer = w["answer"]
        require(
            runs[w["id"]] == (w["direction"], w["row"], w["col"], answer)
            and len(answer) >= 3,
            "placement",
        )
        source = w["source"]
        a = sources.get(source["url"])
        require(
            a
            and source["published_date"] == a["published_date"] == day
            and source["title"] == a["title"]
            and w["topic"] == a["topic"],
            "source mismatch",
        )
        clue = w["clue"]
        require(
            answer not in re.sub("[^A-Z]", "", clue.upper())
            and clue.count("____") == 1,
            "leakage",
        )
        tags = re.match(r"^\[([A-Za-z /]+)\] ", clue)
        if tags:
            require(
                all(t in a["title"] for t in tags[1].split(" / ")), "unsupported anchor"
            )
            clue = clue[tags.end() :]
        evidence = clue.replace("____", answer).casefold()
        require(
            any(evidence in text.casefold() for text in (a["title"], a["body"])),
            "unsupported clue",
        )
    plays = puzzle["plays"]
    require([p["persona"] for p in plays] == list(LIMITS), "personas")
    for p in plays:
        limit = LIMITS[p["persona"]]
        solved = misses = 0
        attempts = p["attempts"]
        require(len(attempts) <= 8, "extra guesses")
        for w, t in zip(words, attempts):
            require(misses < limit and t["word"] == w["id"], "invalid attempt")
            if t["guess"] == w["answer"]:
                solved += 1
                misses = 0
            else:
                misses += 1
        require(
            (misses == limit or len(attempts) == 8)
            and p["gave_up"] is (misses == limit)
            and p["words_solved"] == solved,
            "score mismatch",
        )
