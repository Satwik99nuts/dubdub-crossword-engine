"""A fixed lexical solver. The only inputs are public clues and allowed text."""

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class Clue:
    id: str
    direction: str
    length: int
    text: str


def tokens(text):
    return re.findall("[A-Z0-9]+", text.upper())


def guess(clue: Clue, documents: tuple[str, ...]) -> str:
    """Score candidate tokens by nearby context, with strongest weight next to the gap."""
    left, _, right = clue.text.partition("____")
    before, after = tokens(left)[-5:], tokens(right)[:5]
    context = set(before + after)
    best, answer = 0, ""
    for document in documents:
        words = tokens(document)
        for i, word in enumerate(words):
            if len(word) != clue.length or not word.isalpha() or word in context:
                continue
            prior = words[max(0, i - 5) : i]
            following = words[i + 1 : i + 6]
            overlap = len(context.intersection(prior + following))
            if overlap < 2:
                continue
            proximity = sum(
                5 - j
                for side, seen in ((before[::-1], prior[::-1]), (after, following))
                for j, (a, b) in enumerate(zip(side, seen))
                if a == b
            )
            if overlap + proximity > best:
                best, answer = overlap + proximity, word
    return answer
