"""Static local-reference and CSS url() checker for private builds (D23, D24).

Checks HTML URL attributes (href, src, poster, object[data], srcset), cross-page and
same-page fragment IDs (including named anchors), external URI schemes, and CSS url(...)
references inside stylesheets and inline <style> blocks.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit

from bs4 import BeautifulSoup

CSS_URL_RE = re.compile(r"url\(\s*(['\"]?)([^'\")]+)\1\s*\)", re.IGNORECASE)
ALLOWED_EXTERNAL_SCHEMES = {"https", "mailto"}


def _check_local_target(
    root: Path,
    pages: dict[Path, BeautifulSoup],
    base_scheme: str,
    base_netloc: str,
    route: str,
    attr: str,
    ref: str,
    errors: list[tuple[str, ...]],
) -> None:
    stripped = ref.strip()
    if not stripped or stripped == "#":
        return
    try:
        u = urlsplit(urljoin(f"{base_scheme}://{base_netloc}{route}", stripped))
        if u.scheme and (u.scheme, u.netloc) != (base_scheme, base_netloc):
            if u.scheme not in ALLOWED_EXTERNAL_SCHEMES:
                raise ValueError(f"disallowed scheme: {u.scheme}")
            return
        rel = unquote(u.path).lstrip("/")
        candidate = (root / rel).resolve()
        if not candidate.is_relative_to(root):
            raise ValueError("outside build")
        if candidate.is_dir():
            candidate = (candidate / "index.html").resolve()
        if not candidate.is_relative_to(root):
            raise ValueError("outside build")
        if not candidate.is_file():
            raise ValueError("missing file")
        if u.fragment and candidate.suffix.lower() == ".html":
            target = pages.get(candidate)
            ident = unquote(u.fragment)
            if target is None or (
                not target.find(id=ident) and not target.find("a", attrs={"name": ident})
            ):
                raise ValueError("missing fragment")
    except (ValueError, OSError) as exc:
        errors.append((route, attr, stripped.split("?")[0], str(exc)))


def verify_local_refs(root: str | Path, origin: str = "https://shaye.de") -> list[tuple[str, ...]]:
    root_path = Path(root).resolve()
    base = urlsplit(origin)
    pages: dict[Path, BeautifulSoup] = {}
    for p in root_path.rglob("*.html"):
        if p.is_file():
            pages[p.resolve()] = BeautifulSoup(p.read_text(encoding="utf-8"), "html.parser")

    errors: list[tuple[str, ...]] = []
    for file, soup in pages.items():
        route = "/" + file.relative_to(root_path).as_posix().removesuffix("index.html")
        for tag in soup.find_all(True):
            refs: list[tuple[str, str]] = [
                (attr, tag[attr])
                for attr in ("href", "src", "poster", "data")
                if tag.has_attr(attr) and (attr != "data" or tag.name == "object")
            ]
            if tag.has_attr("srcset"):
                value = str(tag["srcset"])
                if "data:" in value.lower():
                    errors.append((route, "srcset", "data URL requires dedicated parser"))
                else:
                    for item in value.split(","):
                        token = item.strip().split()
                        if token:
                            refs.append(("srcset", token[0]))
            for attr, ref in refs:
                if not isinstance(ref, str):
                    continue
                if (
                    tag.name == "link"
                    and attr == "href"
                    and "icon" in (tag.get("rel") or [])
                    and ref.strip() == "data:,"
                ):
                    continue
                _check_local_target(
                    root_path, pages, base.scheme, base.netloc, route, attr, ref, errors
                )
    return errors


def verify_css_urls(root: str | Path, origin: str = "https://shaye.de") -> list[tuple[str, ...]]:
    root_path = Path(root).resolve()
    base = urlsplit(origin)
    pages: dict[Path, BeautifulSoup] = {}
    errors: list[tuple[str, ...]] = []

    def check_css_text(source_label: str, route_for_resolve: str, css_text: str) -> None:
        for match in CSS_URL_RE.finditer(css_text):
            raw = match.group(2).strip()
            if not raw or raw.startswith("data:") or raw.startswith("#"):
                continue
            _check_local_target(
                root_path, pages, base.scheme, base.netloc, route_for_resolve, "css-url", raw, errors
            )

    for css_file in sorted(root_path.rglob("*.css")):
        if css_file.is_file():
            rel_route = "/" + css_file.relative_to(root_path).as_posix()
            check_css_text(rel_route, rel_route, css_file.read_text(encoding="utf-8"))

    for html_file in sorted(root_path.rglob("*.html")):
        if html_file.is_file():
            soup = BeautifulSoup(html_file.read_text(encoding="utf-8"), "html.parser")
            route = "/" + html_file.relative_to(root_path).as_posix().removesuffix("index.html")
            for style_tag in soup.find_all("style"):
                if style_tag.string:
                    check_css_text(route, route, style_tag.string)
            for styled in soup.find_all(style=True):
                check_css_text(route, route, str(styled["style"]))

    return errors


if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "dist"
    findings = verify_local_refs(target) + verify_css_urls(target)
    print(json.dumps(findings, ensure_ascii=False, indent=2))
    sys.exit(1 if findings else 0)
