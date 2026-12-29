"""Reproduce the two narrow gaps in the supplied R02 synthetic graph. No real release.
Usage: python -B 04_repro_release_graph.py /path/to/extracted/Fixture
Requires BeautifulSoup, uses the actual exported graph function.
"""
from pathlib import Path
import sys,tempfile,json
fixture=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(fixture/'scripts'))
from synthetic10 import graph,ORIGIN
with tempfile.TemporaryDirectory() as t:
    p=Path(t); site=p/'dist';site.mkdir()
    (p/'chunks.json').write_text(json.dumps([{'fileName':'app.js','imports':[],'dynamicImports':[],'referencedFiles':[]}]))
    (site/'app.js').write_text('');(site/'robots.txt').write_text('Disallow: /');(site/'sitemap.xml').write_text('<loc>'+ORIGIN+'/</loc>')
    html=f'<html data-design="E"><head><title>Test</title><link rel="canonical" href="{ORIGIN}/"><meta property="og:url" content="{ORIGIN}/"><style class="composition">body{{}}</style></head><body><button id="menu">Index</button><main><h1>Test</h1>{{extra}}</main><a class="signoff" href="/">OK</a></body></html>'
    cases=[('control','<a href="#main">OK</a><p id="main">OK</p>',True),('missing local fragment','<a href="#nonexistent">Broken</a>',True),('duplicate ID','<p id="x">1</p><p id="x">2</p>',True),('missing explicit route fragment','<a href="/#missing">Broken</a>',False)]
    for name,extra,expected_old in cases:
        (site/'index.html').write_text(html.replace('{extra}',extra))
        try: graph(site,{'/'});accepted=True
        except ValueError: accepted=False
        print(name, 'ACCEPTED' if accepted else 'REJECTED')
        if accepted!=expected_old: raise SystemExit('Behavior changed: '+name)
print('R02 reproduction confirmed; the two acceptance gaps are not desirable behavior.')
