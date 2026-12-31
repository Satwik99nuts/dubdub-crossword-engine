import json
import os
import subprocess
import sys
from datetime import UTC, datetime, timedelta, timezone
from pathlib import Path

from .candidates import candidates
from .crossword import build
from .feedback import metrics, observe, update
from .llm import PROMPT, LocalEditor, edit
from .news import digest, read, save, snapshot
from .scorer import LIMITS, play
from .validator import validate

LOG = Path("logs")
OUT = Path("outputs")
INITIAL = 3
CONFIG = {
    "seed": 42,
    "budget": 3500,
    "creator": "extractive-v2",
    "player": "local-context-v1",
    "model": os.getenv("CROSSWORD_MODEL", ""),
    "prompt": PROMPT,
}
IST = timezone(timedelta(hours=5, minutes=30))


def split():
    dates = read(Path("data/dates.json"))
    all_days = [day for group in dates.values() for day in group]
    if (
        len(set(all_days)) != len(all_days)
        or len(dates["training"]) != 5
        or len(dates["final"]) != 3
    ):
        raise ValueError("Overlapping or invalid date split")
    return dates


def evaluate(day, name, goal, articles, snapshot_id):
    pool = candidates(articles)
    grid, entries = build(pool, goal, CONFIG["seed"], CONFIG["budget"])
    sources = {a["url"]: a for a in articles}
    words = []
    for key, (item, direction, row, col) in entries.items():
        source = {
            field: sources[item.url][field]
            for field in ("title", "url", "published_date")
        }
        words.append(
            {
                "id": key,
                "direction": direction,
                "row": row,
                "col": col,
                "answer": item.answer,
                "clue": item.clue,
                "topic": item.topic,
                "source": source,
            }
        )
    if CONFIG["model"]:
        editor = LocalEditor(CONFIG["model"])
        for word in words:
            word["clue"] = edit(
                editor,
                word["source"]["title"],
                word["clue"],
                {w["answer"] for w in words},
            )
    puzzle = {
        "puzzle_id": name,
        "news_date": day,
        "grid": grid,
        "words": words,
        "plays": [play(words, articles, persona) for persona in LIMITS],
    }
    validate(puzzle, articles)
    features = {key: item.headline for key, (item, *_) in entries.items()}
    report = dict(
        puzzle_id=name,
        news_date=day,
        snapshot=snapshot_id,
        config=CONFIG,
        timestamp=datetime.now(UTC).isoformat(),
        pool=len(pool),
        before=goal,
        actual_headlines=sum(features.values()),
        **observe(puzzle, features),
    )
    return puzzle, report


def markdown(rows, baseline):
    lines = [
        "# Five days of play",
        "",
        "Scores follow sports, entertainment and current affairs order. A star means the player gave up.",
        "",
        "| Day | Frozen | Adaptive | Mean error | Headline goal | Actual | Update rationale |",
        "|---|---|---|---:|---|---:|---|",
    ]

    def scores(row):
        return " / ".join(
            str(s) + ("*" if g else "") for s, g in zip(row["scores"], row["gave_up"])
        )

    for r, b in zip(rows, baseline):
        lines.append(
            f"| {r['news_date']} | {scores(b)} | {scores(r)} | {r['error']:.2f} | {r['before']} → {r['after']} | {r['actual_headlines']} | {r['reason']} |"
        )
    for label, group in (("Frozen", baseline), ("Adaptive", rows)):
        m = metrics(group)
        lines.append(
            f"\n**{label}** averaged {m['average']:.2f} solves, {m['distance']:.2f} distance, {m['target_percent']:.1f}% in band and {m['gave_up']}/15 give-ups."
        )
    return "\n".join(lines) + "\n"


def train():
    dates = split()
    goal = INITIAL
    rows = []
    baseline = []
    for i, day in enumerate(dates["training"], 1):
        articles, identifier = snapshot(day)
        for mode, policy, group in (
            ("baseline", INITIAL, baseline),
            ("training", goal, rows),
        ):
            name = f"{mode}-{i}"
            puzzle, row = evaluate(day, name, policy, articles, identifier)
            save(OUT / mode / f"{name}.json", puzzle)
            row["round"] = i
            if mode == "training":
                goal, reason = update(goal, row["scores"])
                row.update(after=goal, reason=reason)
            group.append(row)
            print(name, day, row["scores"], row["actual_headlines"], "headlines")
    LOG.mkdir(exist_ok=True)
    for name, group in (("improvement", rows), ("baseline", baseline)):
        (LOG / f"{name}.jsonl").write_text(
            "".join(json.dumps(r) + "\n" for r in group), encoding="utf8"
        )
    (LOG / "improvement.md").write_text(markdown(rows, baseline), encoding="utf8")
    save(LOG / "frozen.json", {"goal": goal, "config": CONFIG, "split": digest(dates)})
    print(metrics(rows))


def final():
    dates = split()
    frozen = read(LOG / "frozen.json")
    if frozen["config"] != CONFIG or frozen["split"] != digest(dates):
        raise ValueError("Frozen config or split changed")
    pending = False
    for i, day in enumerate(dates["final"], 1):
        if day >= datetime.now(UTC).date().isoformat():
            print("Pending until next UTC day", day)
            pending = True
            continue
        name = f"final-{i}"
        path = OUT / "final" / f"{name}.json"
        puzzle, row = evaluate(day, name, frozen["goal"], *snapshot(day))
        if path.exists() and read(path) != puzzle:
            raise ValueError("Existing held-out result differs. Refusing to overwrite.")
        if not path.exists():
            save(path, puzzle)
            save(LOG / f"{name}.json", row)
        print(name, day, row["scores"], flush=True)
        subprocess.run([sys.executable, "check_puzzle.py", path], check=True)
    return int(pending)
