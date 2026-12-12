"""Check the announcement fragments, and copy them to the site to publish.

The fragments are inserted as HTML in every page of the documentation of the
DataLab Platform projects: only short fragments made of text, simple inline
markup and absolute HTTPS links are accepted.

Usage: ``python check_fragments.py [--output DIRECTORY]``
"""

from __future__ import annotations

import argparse
import sys
from html.parser import HTMLParser
from pathlib import Path

LANGUAGES = ("en", "fr")
ALLOWED_TAGS = {"a", "b", "strong", "i", "em", "code", "span"}
VOID_TAGS = {"br"}
MAX_LENGTH = 400


class FragmentChecker(HTMLParser):
    """Collect the errors of an announcement fragment"""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.errors: list[str] = []
        self.open_tags: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        """Check an opening tag and its attributes"""
        if tag not in ALLOWED_TAGS | VOID_TAGS:
            self.errors.append(f"<{tag}> is not allowed")
        for name, value in attrs:
            if tag == "a" and name == "href":
                if not (value or "").startswith("https://"):
                    self.errors.append(
                        f"link {value!r} is not an absolute https:// URL"
                    )
            else:
                self.errors.append(f"attribute {name!r} of <{tag}> is not allowed")
        if tag == "a" and "href" not in dict(attrs):
            self.errors.append("<a> has no href attribute")
        if tag not in VOID_TAGS:
            self.open_tags.append(tag)

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        """Check a self-closing tag (e.g. ``<br/>``)"""
        if tag not in VOID_TAGS:
            self.errors.append(f"<{tag}/> is not allowed")
        elif attrs:
            self.errors.append(f"<{tag}> takes no attribute")

    def handle_endtag(self, tag: str) -> None:
        """Check that a closing tag closes the last opened tag"""
        if self.open_tags and self.open_tags[-1] == tag:
            self.open_tags.pop()
        else:
            self.errors.append(f"</{tag}> does not close the last opened tag")

    def handle_comment(self, data: str) -> None:
        """Refuse comments, which are not shown"""
        self.errors.append("comments are not allowed")

    def handle_decl(self, decl: str) -> None:
        """Refuse declarations: a fragment is not a page"""
        self.errors.append(f"<!{decl}> is not allowed")

    def unknown_decl(self, data: str) -> None:
        """Refuse CDATA sections and other markup declarations"""
        self.errors.append(f"<![{data}> is not allowed")

    def handle_pi(self, data: str) -> None:
        """Refuse processing instructions"""
        self.errors.append(f"<?{data}> is not allowed")

    def close(self) -> None:
        """Report the tags left open"""
        super().close()
        for tag in self.open_tags:
            self.errors.append(f"<{tag}> is not closed")


def check_fragments(directory: Path) -> tuple[dict[str, str], list[str]]:
    """Return the fragments found in a directory and their errors"""
    fragments: dict[str, str] = {}
    errors: list[str] = []
    for language in LANGUAGES:
        path = directory / f"{language}.html"
        try:
            text = path.read_text(encoding="utf-8").strip()
        except FileNotFoundError:
            errors.append(f"{path.name}: missing file")
            continue
        except UnicodeDecodeError:
            errors.append(f"{path.name}: not UTF-8 text")
            continue
        fragments[language] = text
        if len(text) > MAX_LENGTH:
            errors.append(f"{path.name}: {len(text)} characters (at most {MAX_LENGTH})")
        checker = FragmentChecker()
        checker.feed(text)
        checker.close()
        errors.extend(f"{path.name}: {error}" for error in checker.errors)
    if (
        len(fragments) == len(LANGUAGES)
        and len({bool(t) for t in fragments.values()}) > 1
    ):
        errors.append(
            "en.html and fr.html must be both empty (no banner) or both filled"
        )
    return fragments, errors


def main() -> int:
    """Check the fragments, then write them to the output directory if requested"""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--output", type=Path, help="directory of the site to publish")
    args = parser.parse_args()
    fragments, errors = check_fragments(Path(__file__).parent)
    for error in errors:
        print(f"ERROR: {error}", file=sys.stderr)
    if errors:
        return 1
    for language, text in fragments.items():
        state = f"{len(text)} characters" if text else "empty (no banner)"
        print(f"{language}.html: {state}")
        if args.output is not None:
            args.output.mkdir(parents=True, exist_ok=True)
            (args.output / f"{language}.html").write_text(text + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
