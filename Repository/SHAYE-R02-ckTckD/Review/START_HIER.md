# SHAYE · R02

ABNAHME.md und OWNER_DESIGN_AUDIT_STATUS.csv enthalten Ergebnis und Einzelprüfung. Vergleich.html öffnet die lokalen Bildpaare. Stand.json bindet den Patch und die Generation. SHA256SUMS.txt prüft die Paketdateien. QA enthält Protokolle, Messungen und die ergänzenden Testskripte. Private Prüfungen setzen den lokalen Foundation-Checkout und die E-Vorschau voraus. Für diese Prüfungen die Skripte aus QA verwenden und R sowie SHAYE_STUDIES auf den jeweiligen lokalen Prüf- und Generationenordner setzen.

## Synthetische Reproduktion

In einer frischen Kopie von Fixture mit Node 26, Python und Playwright arbeiten. Die fünf Mediendateien wurden für den Test synthetisch erzeugt. Die Testfreigaben gelten nur für diese Daten.

    npm ci --no-audit --no-fund
    python -m pip install -r requirements.txt
    python -m playwright install chromium firefox webkit
    mkdir .local
    python -B variants/test_owner.py
    python -B tests/owner_distribution.py
    python -B grants.py
    python -B scripts/synthetic10.py
    python -B tests/receipt10.py ../QA/Beleg
    python -B tests/synthetic10.py

Die Abhängigkeiten wurden bei der Paketprüfung aus der vorhandenen lokalen Installation genutzt. Für den Bildvergleich R auf einen neuen leeren Ordner setzen und python -B release_views.py einmal ausführen. Die Fixture ist ausschließlich eine Testumgebung. Private Originale und produktive Schriftdateien sind ausgeschlossen. Die Bildpaare zeigen die reale Vorschau. Die lokalen Zusatzprüfungen sind als Nachweise beigefügt und benötigen bei einer Wiederholung den privaten Projektbestand. Der Transporttest ist ein Auszug. Die vollständige reproduzierbare Fixture liegt in Fixture/.
