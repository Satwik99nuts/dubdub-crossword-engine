"""Offline checks using synthetic text and recorded training artifacts."""

import itertools
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import pytest
from bs4 import BeautifulSoup

from src import llm, news, pipeline
from src.candidates import candidates
from src.crossword import build, place
from src.feedback import observe, update
from src.scorer import LIMITS, play, view
from src.validator import scan, validate


@pytest.fixture
def scratch():
    with TemporaryDirectory(dir=".") as folder:
        yield Path(folder)


def reports(day):
    names = [
        "India",
        "Swift",
        "Steel",
        "Frank",
        "Rome",
        "Castle",
        "Delta",
        "Jordan",
        "Venus",
        "Jupiter",
        "London",
        "Madrid",
        "Berlin",
        "Sydney",
        "Tiger",
        "Piano",
        "River",
        "Stone",
        "Hall",
        "Rose",
        "Atlas",
        "Queen",
    ]
    return [
        {
            "title": f"Local contest welcomes {name} for the {i} event",
            "body": f"Special guest {names[2 * i + 1]} leads the team in event {i}. "
            * 3,
            "url": f"https://example.invalid/{i}",
            "published_date": day,
            "topic": ["sports", "entertainment", "current_affairs", "other"][i % 4],
        }
        for i, name in enumerate(names[::2])
    ]


def test_place():
    b = place({}, "CAT", 4, 3, 1)
    assert place(b, "HAT", 3, 4, 2)
    assert not place(b, "HOT", 3, 4, 2)
    assert not place(b, "CAT", 4, 3, 1)
    assert not place(b, "SUN", 4, 6, 1)
    assert not place(b, "CAR", 3, 3, 1)
    assert not place(b, "ART", 0, 0, 2)
    assert not place({}, "MAP", 8, 8, 1)
    assert not place({}, "MAP", -1, 3, 2)
    b = place(b, "HAT", 3, 4, 2)
    assert not place(b, "ACT", 3, 3, 2)


def test_numbering():
    grid = ["CAT######", "A########", "R########"] + ["#########"] * 6
    assert scan(grid) == {"1A": ("across", 1, 1, "CAT"), "1D": ("down", 1, 1, "CAR")}
    grid[-1] = "######DOG"
    with pytest.raises(ValueError, match="disconnected"):
        scan(grid)


@pytest.mark.parametrize("persona", LIMITS)
def test_views(persona):
    a = reports("2024-01-01")
    words = [
        {
            "id": "1A",
            "direction": "across",
            "clue": "____ lives here",
            "answer": "SECRET",
            "source": "private",
        }
    ]
    clues, docs = view(words, a, persona)
    assert set(vars(clues[0])) == {"id", "direction", "length", "text"}
    assert "SECRET" not in repr((clues, docs))
    for article, doc in zip(a, docs):
        assert doc == article["title"] + (
            "\n" + article["body"] if article["topic"] + "_fan" == persona else ""
        )
    with pytest.raises(TypeError):
        LIMITS[persona] = 12


@pytest.mark.parametrize("persona", LIMITS)
def test_stops_and_resets(persona):
    words = [
        {
            "id": str(i),
            "direction": "down",
            "clue": "____",
            "answer": "CAT",
            "topic": "other",
        }
        for i in range(8)
    ]
    limit = LIMITS[persona]
    misses = play(words, [], persona, lambda *_: "")
    assert misses["gave_up"] and len(misses["attempts"]) == limit
    assert misses["words_solved"] == 0
    sequence = iter(["BAD"] + ["CAT"] * (7 - limit) + [""] * limit)
    result = play(words, [], persona, lambda *_: next(sequence))
    assert (
        result["gave_up"]
        and result["words_solved"] == 7 - limit
        and len(result["attempts"]) == 8
    )
    assert play(words, [], persona, lambda *_: "CAT")["words_solved"] == 8
    assert play(words, [], persona, lambda *_: "") == misses
    report = observe(
        {"plays": [misses], "words": words}, {w["id"]: False for w in words}
    )
    assert not report["outcomes"]["7"]["results"]


@pytest.mark.parametrize(
    "scores,expected", [([2, 4, 4], 4), ([8, 7, 8], 2), ([5, 6, 5], 3), ([4, 7, 5], 3)]
)
def test_policy(scores, expected):
    assert update(3, scores)[0] == expected


def test_budget_and_policy_effect():
    pool = candidates(reports("2024-01-01"))
    with pytest.raises(ValueError):
        build([], 3)
    with pytest.raises(ValueError):
        build(pool, 3, budget=0)
    low = build(pool, 0)
    high = build(pool, 8)
    assert low != high
    assert low == build(pool, 0)


@pytest.mark.parametrize("field", ["source", "answer", "clue", "row", "score", "grid"])
def test_reject_corruption(field):
    d = "2024-01-01"
    articles = reports(d)
    p, _ = pipeline.evaluate(d, "test", 3, articles, "test")
    w = p["words"][0]
    if field == "source":
        w["source"]["published_date"] = "2024-01-02"
    elif field == "score":
        p["plays"][0]["words_solved"] = 9
    elif field == "grid":
        p["grid"][0] = "ABCDEFGHI"
    else:
        w[field] = {
            "answer": p["words"][1]["answer"],
            "row": 11,
            "clue": "unsupported ____",
        }[field]
    with pytest.raises(ValueError):
        validate(p, articles)


def test_five_rounds(scratch, monkeypatch):
    tmp_path = scratch
    dates = pipeline.split()
    visited = []

    def fixture(day):
        visited.append(day)
        return reports(day), "test"

    monkeypatch.setattr(pipeline, "snapshot", fixture)
    monkeypatch.setattr(pipeline, "OUT", tmp_path / "out")
    monkeypatch.setattr(pipeline, "LOG", tmp_path)
    pipeline.train()
    assert visited == dates["training"]
    rows = [
        json.loads(x) for x in (tmp_path / "improvement.jsonl").read_text().splitlines()
    ]
    assert len(rows) == 5
    assert all(a["after"] == b["before"] for a, b in itertools.pairwise(rows))
    assert news.read(tmp_path / "frozen.json")["goal"] == rows[-1]["after"]
    dates["final"][0] = visited[0]
    monkeypatch.setattr(pipeline, "read", lambda _: dates)
    with pytest.raises(ValueError):
        pipeline.split()


def test_news():
    url = "https://www.theguardian.com/sport/2024/jul/01/test"
    page = BeautifulSoup(
        f'<link rel="canonical" href="{url}"><meta property="article:published_time" content="2024-07-01T00:30:00+01:00"><h1>Test</h1><article><p>{"example " * 100}</p></article>',
        "html.parser",
    )
    assert news.extract(page, url, "2024-07-01") is None
    assert news.extract(page, url, "2024-06-30")
    page.meta.decompose()
    assert news.extract(page, url, "2024-06-30") is None
    with pytest.raises(ValueError):
        news.snapshot("2999-01-01")


def test_editor_errors(monkeypatch, scratch):
    tmp_path = scratch
    calls = []

    def fail(*args, **kwargs):
        calls.append(1)
        raise llm.requests.Timeout()

    monkeypatch.setattr(llm, "CACHE", tmp_path)
    monkeypatch.setattr(llm.requests, "post", fail)
    with pytest.raises(ValueError):
        llm.LocalEditor("test").select("Test", "____", ["Test"])
    assert len(calls) == 2


def test_official_compatibility():
    checker = pytest.importorskip("check_puzzle")
    paths = list(Path("outputs").glob("*/*.json"))
    assert len(paths) >= 10
    for path in paths:
        assert checker.check(news.read(path)) == []
