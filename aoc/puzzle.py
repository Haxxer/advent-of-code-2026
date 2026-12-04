"""Convert an adventofcode.com day page to Markdown."""

from __future__ import annotations

from html.parser import HTMLParser
from urllib.parse import urljoin

BASE_URL = "https://adventofcode.com/"
PART_TWO = "--- Part Two ---"


def puzzle_complete(markdown: str) -> bool:
    return PART_TWO in markdown


class _PuzzleParser(HTMLParser):
    """Collects the text of every <article class="day-desc"> on the page."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.articles: list[str] = []
        self._out: list[str] = []
        self._article_depth = 0
        self._in_pre = False
        self._code: list[str] | None = None
        self._code_has_em = False
        self._links: list[str] = []

    def _write(self, text: str) -> None:
        (self._code if self._code is not None else self._out).append(text)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "article" and "day-desc" in (attrs.get("class") or ""):
            self._article_depth = 1
            self._out = []
            return
        if not self._article_depth:
            return
        if tag == "article":
            self._article_depth += 1
        elif tag == "h2":
            self._write("## ")
        elif tag == "pre":
            self._in_pre = True
            self._write("```\n")
        elif tag == "code" and not self._in_pre:
            self._code = []
            self._code_has_em = False
        elif tag == "em" and not self._in_pre:
            if self._code is not None:
                self._code_has_em = True
            else:
                self._write("*")
        elif tag == "li":
            self._write("- ")
        elif tag == "a":
            self._links.append(urljoin(BASE_URL, attrs.get("href") or ""))
            self._write("[")

    def handle_endtag(self, tag):
        if not self._article_depth:
            return
        if tag == "article":
            self._article_depth -= 1
            if not self._article_depth:
                self.articles.append("".join(self._out).strip())
        elif tag in ("h2", "p"):
            self._write("\n\n")
        elif tag == "pre":
            self._in_pre = False
            if not "".join(self._out).endswith("\n"):
                self._write("\n")
            self._write("```\n\n")
        elif tag == "code" and not self._in_pre and self._code is not None:
            text, self._code = "".join(self._code), None
            marker = "**" if self._code_has_em else ""
            self._write(f"{marker}`{text}`{marker}")
        elif tag == "em" and not self._in_pre and self._code is None:
            self._write("*")
        elif tag == "li":
            self._write("\n")
        elif tag == "ul":
            self._write("\n")
        elif tag == "a" and self._links:
            self._write(f"]({self._links.pop()})")

    def handle_data(self, data):
        if not self._article_depth:
            return
        if not self._in_pre and "\n" in data and not data.strip():
            # Source formatting between tags: keep at most a word gap.
            written = "".join(self._out)
            if written and not written.endswith("\n"):
                self._write(" ")
            return
        self._write(data)


def puzzle_to_markdown(html: str) -> str:
    parser = _PuzzleParser()
    parser.feed(html)
    parser.close()
    if not parser.articles:
        return ""
    return "\n\n".join(parser.articles) + "\n"
