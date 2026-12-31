from types import MappingProxyType

from .player import Clue, guess

LIMITS = MappingProxyType(
    {"sports_fan": 3, "entertainment_fan": 4, "current_affairs_fan": 6}
)


def view(words, articles, persona):
    topic = persona.removesuffix("_fan")
    clues = tuple(
        Clue(w["id"], w["direction"], len(w["answer"]), w["clue"]) for w in words
    )
    documents = tuple(
        a["title"] + ("\n" + a["body"] if a["topic"] == topic else "") for a in articles
    )
    return clues, documents


def play(words, articles, persona, solver=guess):
    key = {w["id"]: w["answer"] for w in words}
    clues, documents = view(words, articles, persona)
    attempts = []
    streak = solved = 0
    for clue in clues:
        proposal = solver(clue, documents)
        attempts.append({"word": clue.id, "guess": proposal})
        if proposal == key[clue.id]:
            solved += 1
            streak = 0
        else:
            streak += 1
            if streak == LIMITS[persona]:
                break
    return {
        "persona": persona,
        "attempts": attempts,
        "gave_up": streak == LIMITS[persona],
        "words_solved": solved,
    }
