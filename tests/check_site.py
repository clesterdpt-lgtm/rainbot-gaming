#!/usr/bin/env python3
"""Sanity checks for the Rainbot studio site."""

from __future__ import annotations

import json
import pathlib
import re
import sys
from html.parser import HTMLParser
from urllib.parse import urlparse

ROOT = pathlib.Path(__file__).resolve().parents[1]

REQUIRED = [
    "index.html",
    "about.html",
    "press.html",
    "privacy.html",
    "404.html",
    "games/tardigrade-sim.html",
    "data/site.json",
    "assets/css/site.css",
    "assets/js/site.js",
    "assets/img/rainbot-social.png",
    "assets/img/rainbot/mascot.png",
    "assets/img/rainbot/mascot-hero.png",
    "assets/img/rainbot/pro-bot.png",
    "assets/img/tardigrade-sim/pond.webp",
    "assets/img/tardigrade-sim/stomach.webp",
    "assets/img/tardigrade-sim/heart.webp",
    "assets/img/tardigrade-sim/brain.webp",
    "assets/img/tardigrade-sim/lungs.webp",
    "assets/img/tardigrade-sim/tardigrade.png",
    "assets/img/tardigrade-sim/raccoon.png",
    "assets/img/tardigrade-sim/amoeba.png",
    "assets/img/tardigrade-sim/snail.png",
    "assets/img/tardigrade-sim/pepsin.png",
    "assets/img/tardigrade-sim/rotifer.png",
    "assets/img/tardigrade-sim/icon.svg",
    "CNAME",
    ".nojekyll",
    "sitemap.xml",
    "robots.txt",
    "site.webmanifest",
]

FORBIDDEN_PATHS = [
    "games.html",
    "after-dark.html",
    "agent-games.html",
    "community.html",
    "articles.html",
    "videos.html",
    "search.html",
    "legal/terms.html",
    "game-reference.md",
    "assets/img/rainbot-network-social-v1.png",
]

FORBIDDEN_SNIPPETS = [
    "Rainbot Network",
    "Free Browser Arcade",
    "After Dark",
    "agent games",
    "Rainbot Pro",
]


class LinkParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.links: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        mapping = dict(attrs)
        for key in ("href", "src"):
            value = mapping.get(key)
            if value:
                self.links.append(value)


def fail(message: str) -> None:
    print(f"ERROR: {message}", file=sys.stderr)


def local_path(url: str) -> pathlib.Path | None:
    if url.startswith(("mailto:", "http://", "https://", "data:", "#")):
        return None
    parsed = urlparse(url)
    path = parsed.path
    if not path or path == "/":
        return ROOT / "index.html"
    if path.endswith("/"):
        path = path + "index.html"
    return ROOT / path.lstrip("/")


def main() -> int:
    errors = 0

    for relative in REQUIRED:
        if not (ROOT / relative).exists():
            fail(f"Missing required file: {relative}")
            errors += 1

    for relative in FORBIDDEN_PATHS:
        if (ROOT / relative).exists():
            fail(f"Old arcade path is still present: {relative}")
            errors += 1

    leftover_games = [
        path.name
        for path in (ROOT / "games").glob("*")
        if path.name != "tardigrade-sim.html"
    ]
    if leftover_games:
        fail("Unexpected files remain in games/: " + ", ".join(sorted(leftover_games)))
        errors += 1

    cname = (ROOT / "CNAME").read_text(encoding="utf-8").strip()
    if cname != "rainbot.games":
        fail(f"CNAME must stay rainbot.games, found {cname!r}")
        errors += 1

    data = json.loads((ROOT / "data/site.json").read_text(encoding="utf-8"))
    games = data.get("games") or []
    if len(games) != 1 or games[0].get("id") != "tardigrade-sim-micro-mayhem":
        fail("site.json should feature only Tardigrade Sim: Micro Mayhem for now")
        errors += 1
    stores = games[0].get("stores") if games else None
    if stores:
        fail("Store links must stay empty until real store pages exist")
        errors += 1
    studio = data.get("studio") or {}
    if studio.get("contactEmail") != "hello@rainbot.games":
        fail("Reuse the published studio contact address hello@rainbot.games")
        errors += 1
    if studio.get("pressEmail") != "press@rainbot.games":
        fail("Reuse the published press contact address press@rainbot.games")
        errors += 1

    privacy = (ROOT / "privacy.html").read_text(encoding="utf-8")
    for needle in ("Epic Online Services", "device ID", "anonymously"):
        if needle not in privacy:
            fail(f"Privacy page must describe online play plainly; missing {needle!r}")
            errors += 1

    html_files = [
        ROOT / "index.html",
        ROOT / "about.html",
        ROOT / "press.html",
        ROOT / "privacy.html",
        ROOT / "404.html",
        ROOT / "games/tardigrade-sim.html",
        ROOT / "legal/privacy.html",
    ]
    for html_file in html_files:
        text = html_file.read_text(encoding="utf-8")
        for snippet in FORBIDDEN_SNIPPETS:
            if snippet.lower() in text.lower() and html_file.name != "404.html":
                fail(f"{html_file.relative_to(ROOT)} still mentions {snippet!r}")
                errors += 1
        parser = LinkParser()
        parser.feed(text)
        for link in parser.links:
            target = local_path(link)
            if target is None:
                continue
            if not target.exists():
                fail(f"Broken link in {html_file.relative_to(ROOT)}: {link}")
                errors += 1

    sitemap = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    for loc in re.findall(r"<loc>(.*?)</loc>", sitemap):
        path = urlparse(loc).path
        target = ROOT / ("index.html" if path in ("", "/") else path.lstrip("/"))
        if not target.exists():
            fail(f"Sitemap URL has no file: {loc}")
            errors += 1
        if any(old in loc for old in ("games.html", "after-dark", "community", "articles", "videos")):
            fail(f"Sitemap still lists an old arcade URL: {loc}")
            errors += 1

    if errors:
        print(f"{errors} site check(s) failed", file=sys.stderr)
        return 1
    print("Studio site checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
