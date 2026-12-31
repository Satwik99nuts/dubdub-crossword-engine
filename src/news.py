"""Read public Guardian section archives. Never import article text as code."""

import hashlib
import json
import re
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, date, datetime, timezone
from pathlib import Path
from urllib.parse import urljoin, urlsplit

import requests
from bs4 import BeautifulSoup

HOST = "https://www.theguardian.com/"
SECTIONS = {
    "sport": "sports",
    "football": "sports",
    "film": "entertainment",
    "music": "entertainment",
    "business": "current_affairs",
    "technology": "current_affairs",
    "politics": "current_affairs",
    "science": "other",
}
CACHE = Path("data/cache")
MANIFEST = Path("data/snapshots")


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf8"
    )


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def fetch(url):
    for attempt in range(2):
        try:
            response = requests.get(url, timeout=(5, 15), allow_redirects=False)
            if response.status_code == 200:
                return BeautifulSoup(
                    response.content, "html.parser", from_encoding="utf-8"
                )
            if response.status_code < 500:
                break
        except requests.RequestException:
            pass
        if not attempt:
            time.sleep(1)
    print("Unavailable", url)


def archive_path(day):
    d = date.fromisoformat(day)
    month = [
        "jan",
        "feb",
        "mar",
        "apr",
        "may",
        "jun",
        "jul",
        "aug",
        "sep",
        "oct",
        "nov",
        "dec",
    ][d.month - 1]
    return f"{d.year}/{month}/{d.day:02}"


def links(section, day):
    stamp = archive_path(day)
    prefix = f"{HOST}{section}/"
    page = fetch(f"{prefix}{stamp}/all")
    if not page:
        return []
    urls = {}
    for link in page.select("a[href]"):
        url = HOST.rstrip("/") + urlsplit(urljoin(HOST, link["href"])).path
        if re.fullmatch(re.escape(prefix) + rf"(?:article/)?{stamp}/[a-z0-9-]+", url):
            urls[url] = None
    return list(urls)[:4]


def extract(page, url, day):
    meta = page.select_one('meta[property="article:published_time"]')
    title = page.select_one("h1")
    canonical = page.select_one('link[rel="canonical"]')
    if not (meta and title and canonical and canonical.get("href") == url):
        return
    try:
        stamp = datetime.fromisoformat(meta["content"])
    except (KeyError, ValueError):
        return
    if not stamp.tzinfo or stamp.astimezone(UTC).date().isoformat() != day:
        return
    paragraphs = page.select(
        '#maincontent p, [data-gu-name="body"] p, [itemprop="articleBody"] p'
    )
    if not paragraphs:
        paragraphs = page.select("article p")
    body = "\n".join(
        dict.fromkeys(
            p.get_text().strip()
            for p in paragraphs
            if not p.find_parent(["aside", "footer", "figure", "form", "nav", "header"])
            and not p.find_parent(attrs={"data-component": "rich-link"})
        )
    )
    body = clean(body)
    if len(body) < 500:
        return
    return {
        "url": url,
        "id": digest(url)[:16],
        "title": title.get_text().strip(),
        "topic": SECTIONS[urlsplit(url).path.split("/")[1]],
        "published_date": day,
        "published_at": meta["content"],
        "body": body,
        "retrieved": datetime.now(UTC).isoformat(),
    }


def clean(body):
    return "\n".join(
        line
        for line in body.splitlines()
        if not line.startswith(
            (
                "This is the archive of The Observer",
                "Sign up to",
                "Privacy Notice:",
                "After newsletter promotion",
                "Explore more on these topics",
            )
        )
    )


def identity(article):
    return digest({k: v for k, v in article.items() if k != "retrieved"})


def snapshot(day):
    if date.fromisoformat(day) > datetime.now(UTC).date():
        raise ValueError("Future news unavailable: " + day)
    cache = CACHE / f"{day}.json"
    manifest = MANIFEST / f"{day}.json"
    expected = read(manifest) if manifest.exists() else None
    if cache.exists():
        if not expected:
            raise ValueError("Missing trusted snapshot manifest")
        articles = read(cache)
    else:
        with ThreadPoolExecutor(max_workers=4) as pool:
            groups = (
                pool.map(lambda section: links(section, day), SECTIONS)
                if not expected
                else [expected.keys()]
            )
            urls = list(dict.fromkeys(url for group in groups for url in group))
            if any(
                not re.fullmatch(r"https://www\.theguardian\.com/[a-z0-9/-]+", u)
                for u in urls
            ):
                raise ValueError("Unexpected publisher")

            def load(url):
                page = fetch(url)
                return extract(page, url, day) if page else None

            articles = list({a["title"]: a for a in pool.map(load, urls) if a}.values())
    actual = {a["url"]: identity(a) for a in articles}
    if expected and actual != expected:
        raise ValueError(
            f"{day}: missing or changed articles. Restore original private cache for exact replay."
        )
    if not set(SECTIONS.values()) - {"other"} <= {a["topic"] for a in articles}:
        raise ValueError(f"{day}: incomplete coverage ({len(articles)} articles)")
    if not expected:
        save(manifest, actual)
    if not cache.exists():
        save(cache, articles)
    return articles, digest(actual)
