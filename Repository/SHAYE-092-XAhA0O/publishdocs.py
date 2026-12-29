from pathlib import Path
import os,json
w=Path(os.environ['R'])
for src,dest in [('guide.md','SHAYE_BEDIENUNG_UND_WARTUNG.md'),('deployment.md','DEPLOYMENT.md'),('arch.md','docs/RELEASE-0.9.2.md')]:
 Path(dest).write_bytes((w/src).read_bytes())
texts={
 'PROJECT_STATE.md':('SHAYE 0.9.2 · Real Static Distribution · HOLD','**V0.9.2 · 29.12.2026.** Aktive Foundation auf development. Die 44 Portfoliorouten werden als private E-Website mit eigenen HTML-Dokumenten ausgeliefert. Die Veröffentlichung bleibt gesperrt. [Architektur und Vertrag](docs/RELEASE-0.9.2.md) · [Bedienung](SHAYE_BEDIENUNG_UND_WARTUNG.md) · [Hosting](DEPLOYMENT.md)'),
 'ARCHITECTURE.md':('Architektur und Pflege (SHAYE 0.9.2)','**V0.9.2.** Der [aktive Vertrag](docs/RELEASE-0.9.2.md) beschreibt die private E-Projektion, die isolierte Testausgabe und die gesperrte Produktion. Die bisherigen Versionen folgen als Verlauf.'),
 'ROADMAP.md':(None,'**V0.9.2.** Die private statische E-Ausgabe steht für die Sichtung bereit. Der nächste Schritt ist die persönliche Entscheidung unter /system/#vergleich. Rechte, Host, reale Geräte und Produktionsauftrag bleiben getrennte Freigabepunkte. Der [Vertrag](docs/RELEASE-0.9.2.md) führt die technische Umsetzung.'),
 'CHANGELOG.md':(None,'''## 0.9.2 · Real Static Distribution · 29.12.2026

- Privaten E-Export mit isolierter Projektion, doppeltem Build und Manifest ergänzen.
- 44 Portfoliorouten und eine Fehlerseite als statische HTML-Dokumente erzeugen.
- Alle fünf persönlichen Entscheidungen auf der privaten Systemseite zusammenführen.
- Foundry-Titel auf unterstützte Schriftachsen begrenzen.
- Testvertrag, Bedienung und Hostinggrenzen aktualisieren. Produktion HOLD.'''),
 'docs/ENTSCHEIDUNGEN.md':(None,'''## V0.9.2 · Persönliche Sichtung

Der private Bereich /system/#vergleich bündelt Index, Header, Schreibweise, Startseitenmotive und Profil. N05A, gemischter Satz, die seitentypbezogenen Header, die vier Motive und der volle Profilausschnitt bleiben vorläufig. Rechte und Produktion bleiben getrennt. Die Eigentümererklärung O06 gilt weiterhin im beschriebenen Rahmen.'''),
 'docs/GIT-STRATEGIE.md':(None,'''**V0.9.2.** Die dauerhafte lokale Foundation liegt auf dem Mac unter /Users/shaye/Developer/shaye-foundation. Die bestehende Entwicklung wurde über ein verifiziertes lokales Bundle per Fast-forward fortgesetzt. Der öffentliche historische Baum bleibt getrennt. [Gerätewechsel und private Übergabe](RELEASE-0.9.2.md).'''),
 'docs/DOKUMENTENPFLEGE.md':(None,'**V0.9.2.** Den aktuellen Releasevertrag führt [RELEASE-0.9.2](RELEASE-0.9.2.md). Die [Anleitung](../SHAYE_BEDIENUNG_UND_WARTUNG.md) beschreibt den Betrieb. Die [Hostinggrenzen](../DEPLOYMENT.md) führen spätere Übertragung und Rücknahme.'),
 'README.md':(None,'**V0.9.2 · E · HOLD.** Aktueller Einstieg über [Bedienung und Wartung](SHAYE_BEDIENUNG_UND_WARTUNG.md), [Releasevertrag](docs/RELEASE-0.9.2.md) und [Hosting](DEPLOYMENT.md). npm run release -- --private-static erzeugt die private statische Website. Der normale Release-Aufruf sperrt.')}
for name,(title,body) in texts.items():
 path=Path(name)
 top,rest=path.read_text().split('\n\n',1)
 if title:top='# '+title
 if name=='README.md':rest=rest.replace('# SHAYE 0.9.1 · Technical Finalization · HOLD','# SHAYE 0.9.2 · Real Static Distribution · HOLD')
 path.write_text(top+'\n\n'+body+'\n\n'+rest)
p=Path('docs/CREATIVE_DIRECTION.md')
s=p.read_text().replace('ODA R03 · 29.12.2026','V0.9.2 · 29.12.2026').replace('Version 0.9.1','Version 0.9.2')
s=s.replace('## Offene Entscheidungen','''## Foundry-Titel

Die Überschrift übernimmt die vorhandenen Achsen des primären Schnitts. Rift nutzt Gewicht 650 und Breite 50. Ulmer Fraktur begrenzt das Gewicht auf 100 und hat keine Breitenachse. Opaque und Frontend nutzen die statischen Schnitte ohne Achsenvorgaben. Die Schrifttester behalten ihre eigenen Regler.

## Offene Entscheidungen''')
s=s.replace('Unter /system/#vergleich zeigen', 'Unter /system/#vergleich stehen Kurz- und Langform des Index, die aktuelle Motivfolge und der volle Profilausschnitt. Dort zeigen')
p.write_text(s)
