from pathlib import Path
p=Path('variants/build.py')
s=p.read_text().replace('''    page.body["data-page"] = "error"
    page.main.clear()''','''    page.body["data-page"] = "error"
    if page.html.get("data-scope") == "private-static":
        for tag in page.select('link[rel=canonical],meta[property="og:url"]'):
            tag.decompose()
    page.main.clear()''')
s=s.replace('''    comparison.append(element(doc, "h2", "", "Überschriften und Bildbühnen"))''','''    comparison.append(element(doc, "h2", "", "Entscheidungen für SHAYE"))
    comparison.append(element(doc, "p", "", "Vorläufiger Stand · Die Auswahl bleibt offen."))
    index = BeautifulSoup((out / "E/type/index.html").read_bytes(), "html.parser")
    link = index.select_one('#primary a[href="/type/"]')
    comparison.append(element(doc, "h3", "", "Index"))
    comparison.append(element(doc, "p", "", "Aktuell kurz · Alternative mit vollständigem Namen"))
    names = element(doc, "div", "owner-names")
    for title in (link.text, link["aria-label"]):
        sample = deepcopy(link)
        sample.string = title
        sample.attrs.pop("aria-current", None)
        names.append(sample)
    comparison.append(names)
    comparison.append(element(doc, "h3", "", "Satz und Header"))
    comparison.append(element(doc, "p", "", "Aktuell gemischter Satz · Versalien für kurze Titel zur Wahl."))
    comparison.append(element(doc, "p", "", "Fotografie mit Textauftakt · Architektur mit Bildbühne. Die Schrift trägt den Foundry-Einstieg."))''')
s=s.replace('''    doc.main.append(comparison)
    path.write_text(str(doc))''','''    comparison.append(element(doc, "h3", "", "Startseite"))
    comparison.append(element(doc, "p", "", "Aktuelle Reihenfolge · Motive und Auswahl zur Bestätigung"))
    home = BeautifulSoup((out / "E/index.html").read_bytes(), "html.parser")
    slides = element(doc, "div", "owner-slides")
    for slide in home.select(".hero .slide"):
        link = deepcopy(slide.a)
        image = deepcopy(slide.img)
        image.attrs.update(loading="lazy", sizes="(max-width: 720px) 100vw, 40vw")
        image.attrs.pop("fetchpriority", None)
        link.insert(0, image)
        slides.append(link)
    comparison.append(slides)
    comparison.append(element(doc, "h3", "", "Profil"))
    comparison.append(element(doc, "p", "", "Aktuell voller Ausschnitt · Größere Vorlage desselben Motivs optional."))
    profile = BeautifulSoup((out / "E/about/index.html").read_bytes(), "html.parser")
    comparison.append(deepcopy(profile.select_one(".profile-intro figure")))
    doc.main.append(comparison)
    path.write_text(str(doc))''')
p.write_text(s)
p=Path('variants/E.css')
s=p.read_text()+'''
/* Private decision page. Reuse the index type and the original slide crops. */
.owner-comparison .owner-names,.owner-comparison .owner-slides {display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,19rem),1fr));gap:var(--gap)}
.owner-comparison .owner-names a {font-family:var(--rift);font-size:clamp(1.6rem,3.35vw,5rem);font-variation-settings:"wght" 500,"wdth" 20;letter-spacing:var(--tracking-ui);line-height:1.05}
.owner-comparison .owner-slides img {display:block;width:100%;aspect-ratio:2;object-fit:cover}
.owner-comparison>figure img {display:block;width:100%;height:auto;max-width:800px;object-fit:contain}
@media(min-resolution:2dppx){.owner-comparison>figure img {max-width:400px}}
'''
p.write_text(s)
p=Path('scripts/synthetic10.py')
s=p.read_text().replace('''        need(soup.title and soup.title.get_text(strip=True) and soup.select_one('link[rel=canonical]')["href"]==origin+("/" if route == "/404.html" else route)
             and soup.select_one('meta[property="og:url"]')["content"]==origin+("/" if route == "/404.html" else route), "metadata "+route)''','''        need(soup.title and soup.title.get_text(strip=True), "title "+route)
        if route == "/404.html":
            need(not soup.select('link[rel=canonical],meta[property="og:url"]'), "error metadata")
        else:
            need(soup.select_one('link[rel=canonical]')["href"]==origin+route
                 and soup.select_one('meta[property="og:url"]')["content"]==origin+route, "metadata "+route)''')
s=s.replace('''        targets=set()
        for tag in soup.find_all(True):''','''        targets=set()
        for tag in soup.find_all(True):''')
s=s.replace('''                    if not part or part.startswith(("data:","#","mailto:")): continue
                    url=part.strip().split()[0]''','''                    if not part or part.startswith("#"): continue
                    if part.startswith("mailto:") and tag.name=="a" and attr=="href":continue
                    if part=="data:," and tag.name=="link" and tag.get("rel")==["icon"]:continue
                    url=part.strip().split()[0]''')
s=s.replace('''                    if url.startswith("https://github.com/n05a-design/glide-to-do") and tag.name=="a":continue''','''                    if not private_static and url.startswith("https://github.com/n05a-design/glide-to-do") and tag.name=="a":continue''')
s=s.replace('''    need(not any(part in {"lab", "system", "variants", "studio", "audit", "review"}''','''    need(not any(part in {"lab", "system", "variants", "studio", "audit", "review", ".local", ".git",
                         "listing-desk", "job-profil", "musik-scanner", "node_modules"}''')
p.write_text(s)
p=Path('scripts/private_static.py')
s=p.read_text().replace('''    need(all(policy[k] == [] for k in ("approvedRoutes", "approvedAssets", "approvedFiles")),''','''    need(set(policy) == {"version", "approvedRoutes", "approvedAssets", "approvedFiles"} and
         all(policy[k] == [] for k in ("approvedRoutes", "approvedAssets", "approvedFiles")),''')
s=s.replace('''    need(all(name.endswith(".html") or name in {"sitemap.xml", "robots.txt"} or
             name in selected or (name.startswith("_astro/") and name.endswith((".css", ".js")))
             for name in outputs), "unexpected output")''','''    referenced = {url[1:] for targets in result["edges"].values() for url in targets}
    need(all(name.endswith(".html") or name in {"sitemap.xml", "robots.txt"} or
             name in selected or (name in referenced and name.startswith("_astro/") and
                                  name.endswith((".css", ".js"))) for name in outputs), "unexpected output")''')
p.write_text(s)
p=Path('scripts/snapshot.mjs')
s=p.read_text().replace('''if(privateStatic && (paths.some(path=>/^\\/(?:lab|system|studio|variants)\\//.test(path)) ||
  data.routes.filter(r=>!["lab","system"].includes(r.slug.split("/")[0])).length!==paths.length))
  throw Error("Incomplete private portfolio");''','''if(privateStatic){
  const portfolio=data.routes.filter(r=>!["lab","system"].includes(r.slug.split("/")[0]));
  if(portfolio.length!==paths.length || portfolio.some(r=>!paths.includes(link(r.slug))))
    throw Error("Incomplete private portfolio");
}''')
p.write_text(s)
p=Path('.gitignore')
s=p.read_text().replace('/node_modules\n','')+'''
# Private evidence, exports and recovery material
/exports/
/backups/
/screens/
/review/
/audit/
/register/
/private/
/media/
/public/media/
*.bundle
*.zip
*.tar
*.tar.gz
*.7z
*.log
*.pem
*.key
*.p12
*.pfx
*.woff2
*.woff
*.ttf
*.otf
*.glyphs
*.webm
*.webp
*.sqlite*
*.sql
*.dump
credentials.json
secrets.json
auth.json
owner-declaration.json
*security-report*
*gitleaks-report*
'''
p.write_text(s)
