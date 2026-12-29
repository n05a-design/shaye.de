"""Loopback study boundaries, shared media consistency, draft rendering without writes."""
from hashlib import sha256
from pathlib import Path
import json
from urllib.parse import urlsplit, urljoin, unquote
from urllib.request import Request, urlopen
from urllib.error import HTTPError

from bs4 import BeautifulSoup
from build import compose
from capture import cases, sites
from check import require


def read(port, path, status=200, **options):
    try:
        response=urlopen(Request(f"http://127.0.0.1:{port}"+path, **options),timeout=10)
    except HTTPError as err:
        response=err
    with response:
        require(response.status==status,port,path,response.status)
        if port in sites.values():
            require('noindex' in response.headers['X-Robots-Tag'],path)
        return response.read()


def state():
    data=json.loads(read(4336,"/data",headers={"X-Studio-Read":"1"}))
    return data["revision"],data["draft"],data["history"],data["readonly"]


def verify_targets(pages):
    for path, doc in pages.items():
        for link in doc.select("a[href]"):
            dest = urlsplit(urljoin("http://local" + path, link["href"]))
            if dest.hostname != "local" or not dest.fragment:
                continue
            require(dest.path in pages and
                    pages[dest.path].find(id=unquote(dest.fragment)) is not None,
                    "missing target", path, link["href"])


def check():
    before=state()
    for port in sites.values():
        pages = {}
        edges=0
        assets=set()
        for path in cases[:-1]:
            body=read(port,path)
            doc=BeautifulSoup(body,"html.parser")
            pages[path] = doc
            require(doc.select_one('meta[name=robots][content="noindex,nofollow"]'),port,path)
            for tag in doc.select("a[href],img[src],video[src],source[src],script[src],link[rel=stylesheet]"):
                ref=tag.get("src") or tag.get("href")
                if not ref.startswith("/"):
                    continue
                target=urlsplit(ref).path
                if target in cases:
                    edges+=1
                else:
                    assets.add(target)
            for image in doc.select("img[srcset]"):
                assets.update(part.strip().split()[0] for part in image["srcset"].split(","))
        verify_targets(pages)
        assets.update("/"+p.as_posix().removeprefix("dist/") for p in Path("dist/media").glob("*.woff2"))
        for ref in sorted(assets):
            require(ref.startswith(("/media/","/_astro/")),port,ref)
            data=Path("dist"+ref).read_bytes()
            require(sha256(data).digest()==sha256(read(port,ref)).digest(),port,ref)
            if ref.endswith(".webm"):
                require(read(port,ref,206,headers={"Range":"bytes=0-31"})==data[:32],ref)
        for private in ["/.local/catalog.json","/.git/config","/studio/","/variants/","/content/publication.json"]:
            read(port,private,404)
        read(port,"/",405,method="POST")
        print(port,len(cases)-1,edges,"internal links",len(assets),"byte matches",flush=True)
    for path in cases[:-1]:
        draft=read(4337,path)
        for variant in "DE":
            page=BeautifulSoup(draft,"html.parser")
            compose(page,variant)
            require(page.html["data-study"]==variant and page.main and page.h1,path)
    require(before==state(),"Studio changed")
    print("Draft",len(before[2]),"generations, readonly",before[3],"unchanged",2*(len(cases)-1),"compositions")


if __name__=="__main__":
    check()
