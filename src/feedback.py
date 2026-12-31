from statistics import mean


def error(score):
    return max(0, 5 - score, score - 6)


def update(goal, scores):
    deficit = sum(max(0, 5 - s) for s in scores)
    excess = sum(max(0, s - 6) for s in scores)
    step = (deficit > excess) - (excess > deficit)
    return (
        max(0, min(8, goal + step)),
        f"{deficit} solves below band vs {excess} above. Move headline goal by at most one toward the larger gap.",
    )


def observe(puzzle, features):
    plays = puzzle["plays"]
    scores = [p["words_solved"] for p in plays]
    outcomes = {}
    for w in puzzle["words"]:
        k = w["id"]
        attempts = {
            p["persona"]: t["guess"]
            for p in plays
            for t in p["attempts"]
            if t["word"] == k
        }
        outcomes[k] = {
            "answer": w["answer"],
            "topic": w["topic"],
            "headline": features[k],
            "results": {
                p: ("solved" if g == w["answer"] else "wrong" if g else "empty")
                for p, g in attempts.items()
            },
        }
    streaks = {}
    for play in plays:
        streak = 0
        history = []
        for attempt in play["attempts"]:
            result = outcomes[attempt["word"]]["results"][play["persona"]]
            streak = 0 if result == "solved" else streak + 1
            history.append(streak)
        streaks[play["persona"]] = history
    return {
        "miss_streaks": streaks,
        "scores": scores,
        "gave_up": [p["gave_up"] for p in plays],
        "worst": min(scores),
        "error": mean(map(error, scores)),
        "outcomes": outcomes,
    }


def metrics(logs):
    scores = [s for row in logs for s in row["scores"]]
    return {
        "average": mean(scores),
        "distance": mean(map(error, scores)),
        "target_percent": 100 * mean(error(s) == 0 for s in scores),
        "gave_up": sum(sum(row["gave_up"]) for row in logs),
    }
