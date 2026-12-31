"""Extract named terms and build evidence-preserving missing-word clues."""

import re
from dataclasses import dataclass

STOP = set(
    """the and that for this are they when could their have from was how why what would should will who its which first last over new out into after before more than says has had with but his her him she you not now one two three four five six seven eight nine all about just get said where there only like some other while may june july monday tuesday wednesday thursday friday saturday sunday guardian observer read review watch live also once can here most these those still even next back did since after another day time week year years best second against been down under any our off way too being make made takes take set big end top win wins beat loss home yet must help want need does ahead comes during much very between both such many every great good never well more again each then there despite through really got world cup final look long say see play games game fans news right left call find give hit high low face open start old man men women puts puts near keep gets going makes own people british continues""".upper().split()
)


@dataclass(frozen=True)
class Candidate:
    answer: str
    topic: str
    url: str
    headline: bool
    evidence: str
    clue: str
    quality: int


def mask(sentence, answer):
    clue = re.sub(rf"\b{answer}\b", "____", sentence, flags=re.I)
    if clue.count("____") == 1 and answer not in re.sub("[^A-Z]", "", clue.upper()):
        return clue


def candidates(articles):
    best = {}
    for a in articles:
        title = a["title"]
        body = a["body"]
        sentences = re.split(r"(?<=[.!?])\s+|\n", body)[:16]
        for index, line in enumerate([title] + sentences):
            if (
                not 28 <= len(line) <= (150 if not index else 125)
                or len(line.split()) < 5
            ):
                continue
            for match in re.finditer(r"(?<![\w-])[A-Za-z]{3,9}(?![\w-])", line):
                token = match.group()
                answer = token.upper()
                if answer in STOP or token.endswith("'s"):
                    continue
                named = token[0].isupper() and (match.start() > 0 or token.isupper())
                mentions = len(re.findall(rf"\b{token}\b", body, re.I))
                if not named and (index or mentions < 2):
                    continue
                if index and (mentions < 2 or re.search(rf"\b{token}\b", title, re.I)):
                    continue
                clue = mask(line, answer)
                if not clue:
                    continue
                quality = 3 * int(named) + min(mentions, 5) + int(4 <= len(token) <= 7)
                item = Candidate(
                    answer, a["topic"], a["url"], not index, line, clue, quality
                )
                if answer not in best or (item.headline, quality) > (
                    best[answer].headline,
                    best[answer].quality,
                ):
                    best[answer] = item
    return list(best.values())
