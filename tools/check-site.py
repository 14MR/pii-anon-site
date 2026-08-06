#!/usr/bin/env python3
"""Pre-deploy checks for the RedactOffline site.

The site is hand-written static HTML with no build step, so nothing else stops a
placeholder, a dead link, or a drifted nav block from reaching production. This
runs in CI before the Pages artifact is uploaded and exits non-zero on anything
it finds.

Usage: python3 tools/check-site.py [site-root]
Requires python3 only — no third-party packages.
"""
from __future__ import annotations

import json
import pathlib
import re
import sys
from html.parser import HTMLParser
from urllib.parse import urlparse

ROOT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
CANONICAL_HOST = "redactoffline.app"

# Text that must never reach a reader. The build fails rather than shipping it.
PLACEHOLDER_PATTERNS = [
    (re.compile(r"\bTODO\b"), "TODO"),
    (re.compile(r"\bFIXME\b"), "FIXME"),
    (re.compile(r"\bLorem ipsum\b", re.I), "Lorem ipsum"),
    (re.compile(r"#app-store-link\b"), "#app-store-link placeholder href"),
    (re.compile(r"\bXXX+\b"), "XXX"),
]

problems: list[str] = []


def fail(page: pathlib.Path, message: str) -> None:
    problems.append(f"{page.relative_to(ROOT)}: {message}")


class PageParser(HTMLParser):
    """Collects the bits of structure the checks below care about."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.h1_count = 0
        self.title = None
        self.description = None
        self.canonical = None
        self.links: list[str] = []          # hrefs that should resolve to a file
        self.external_assets: list[str] = []
        self.images_without_alt: list[str] = []
        self.in_title = False
        self._title_parts: list[str] = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "h1":
            self.h1_count += 1
        elif tag == "title":
            self.in_title = True
        elif tag == "meta":
            if a.get("name") == "description":
                self.description = a.get("content")
        elif tag == "link":
            rel = (a.get("rel") or "").lower()
            href = a.get("href", "")
            if "canonical" in rel:
                self.canonical = href
            if href.startswith(("http://", "https://", "//")):
                if urlparse(href).hostname not in (CANONICAL_HOST, None):
                    self.external_assets.append(href)
            elif href:
                self.links.append(href)
        elif tag == "script":
            src = a.get("src")
            if src:
                self.external_assets.append(src)
        elif tag == "a":
            href = a.get("href")
            if href:
                self.links.append(href)
        elif tag == "img":
            if not (a.get("alt") or "").strip():
                self.images_without_alt.append(a.get("src", "(no src)"))
            src = a.get("src")
            if src:
                self.links.append(src)

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False
            self.title = "".join(self._title_parts).strip()

    def handle_data(self, data):
        if self.in_title:
            self._title_parts.append(data)


def resolve(page: pathlib.Path, href: str) -> pathlib.Path | None:
    """Map an internal href to the file that has to exist, or None if not ours."""
    if href.startswith(("mailto:", "tel:", "data:", "#", "javascript:")):
        return None
    parsed = urlparse(href)
    if parsed.scheme or parsed.netloc:
        return None
    path = parsed.path
    if not path:
        return None
    target = (ROOT / path.lstrip("/")) if path.startswith("/") else (page.parent / path)
    if path.endswith("/") or target.is_dir():
        target = target / "index.html"
    return target


def block(html: str, pattern: str) -> str | None:
    m = re.search(pattern, html, re.S)
    return m.group(0) if m else None


def main() -> int:
    pages = sorted(p for p in ROOT.rglob("*.html") if ".git" not in p.parts)
    if not pages:
        print("no HTML found — wrong root?")
        return 1

    headers: dict[str, list[pathlib.Path]] = {}
    footers: dict[str, list[pathlib.Path]] = {}
    linked_to: set[pathlib.Path] = set()

    for page in pages:
        html = page.read_text(encoding="utf-8")
        parser = PageParser()
        parser.feed(html)

        for pattern, label in PLACEHOLDER_PATTERNS:
            if pattern.search(html):
                fail(page, f"placeholder text in output: {label}")

        is_stub = 'http-equiv="refresh"' in html
        noindex = 'name="robots" content="noindex"' in html

        if not parser.title:
            fail(page, "no <title>")
        if not parser.description and not noindex:
            fail(page, "no meta description")
        if not parser.canonical and not noindex:
            fail(page, "no canonical URL")
        if parser.h1_count != 1:
            fail(page, f"expected exactly one <h1>, found {parser.h1_count}")
        for src in parser.images_without_alt:
            fail(page, f"image with no alt text: {src}")
        for asset in parser.external_assets:
            fail(page, f"third-party asset request: {asset}")

        for href in parser.links:
            target = resolve(page, href)
            if target is None:
                continue
            if not target.exists():
                fail(page, f"broken link: {href}")
            else:
                linked_to.add(target.resolve())

        for tag, store in (("header", headers), ("footer", footers)):
            found = block(html, rf'<{tag} class="site">.*?</{tag}>')
            if found is None:
                if not (is_stub or noindex):
                    fail(page, f"no site {tag}")
                continue
            # aria-current legitimately differs per page.
            normalised = re.sub(r'\s*aria-current="page"', "", found)
            store.setdefault(normalised, []).append(page)

        for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', html, re.S):
            try:
                json.loads(m.group(1))
            except json.JSONDecodeError as e:
                fail(page, f"malformed JSON-LD: {e}")

    for label, store in (("header", headers), ("footer", footers)):
        if len(store) > 1:
            variants = sorted(
                (sorted(str(p.relative_to(ROOT)) for p in v) for v in store.values()),
                key=len,
                reverse=True,
            )
            problems.append(
                f"{label} block has drifted into {len(store)} variants across pages; "
                f"smaller groups: {variants[1:]}"
            )

    # Every page should be reachable from somewhere. An unlinked page is either
    # an orphan or a leftover.
    home = (ROOT / "index.html").resolve()
    for page in pages:
        if page.resolve() == home:
            continue
        if 'name="robots" content="noindex"' in page.read_text(encoding="utf-8"):
            continue
        if page.resolve() not in linked_to:
            fail(page, "orphan: no other page links to it")

    sitemap = ROOT / "sitemap.xml"
    if sitemap.exists():
        urls = re.findall(r"<loc>(.*?)</loc>", sitemap.read_text(encoding="utf-8"))
        listed = set()
        for url in urls:
            path = urlparse(url).path
            target = ROOT / path.lstrip("/")
            if path.endswith("/") or target.is_dir():
                target = target / "index.html"
            if not target.exists():
                problems.append(f"sitemap.xml: lists a URL with no page: {url}")
            listed.add(target.resolve())
        for page in pages:
            html = page.read_text(encoding="utf-8")
            if 'name="robots" content="noindex"' in html or 'http-equiv="refresh"' in html:
                continue
            if page.resolve() not in listed:
                fail(page, "not listed in sitemap.xml")

    if problems:
        print(f"check-site: {len(problems)} problem(s)\n")
        for p in problems:
            print("  ✗", p)
        return 1

    print(f"check-site: {len(pages)} pages, all clean")
    return 0


if __name__ == "__main__":
    sys.exit(main())
