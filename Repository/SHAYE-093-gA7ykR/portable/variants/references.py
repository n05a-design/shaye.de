"""Validate the final HTML documents, shared by private studies and static exports."""
from urllib.parse import unquote, urljoin, urlsplit


def verify_targets(pages, origin="http://local"):
    ids = {}
    for path, doc in pages.items():
        values = [tag["id"] for tag in doc.select("[id]")]
        ids[path] = set(values)
        if len(values) != len(ids[path]):
            raise ValueError(f"duplicate ID in {path}")
    for path, doc in pages.items():
        for link in doc.select("a[href]"):
            href = link["href"]
            dest = urlsplit(urljoin(origin + path, href))
            if not dest.fragment or f"{dest.scheme}://{dest.netloc}" != origin:
                continue
            fragment = unquote(dest.fragment, errors="strict")
            if fragment not in ids.get(dest.path, set()):
                raise ValueError(f"missing target {path} -> {href}")
