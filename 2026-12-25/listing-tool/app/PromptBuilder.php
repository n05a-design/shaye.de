<?php
declare(strict_types=1);

if (!defined('LD2_APP')) {
    http_response_code(403);
    exit('Forbidden');
}

/**
 * Authoritative server-side photo manifest, ChatGPT prompt builder, and HTML dossier generator.
 * Slugification rules are kept 100% identical to JS prompt-engine.js (no locale-dependent iconv).
 */
final class PromptBuilder
{
    private const OUTPUT_LABELS = [
        'title' => 'eBay-Titel (max. 80 Zeichen, Cassini-SEO)',
        'description' => 'Verkaufsbeschreibung (knackig & strukturiert)',
        'bullets' => 'Highlights & Lieferumfang als Stichpunkte',
        'specifics' => 'Vorschläge für eBay-Artikelmerkmale',
        'kleinanzeigen' => 'Alternative Kurzfassung für Kleinanzeigen',
        'questions' => 'Offene Rückfragen bei wesentlichen Unklarheiten'
    ];

    private const SHIPPING_LABELS = [
        'dhl_paeckchen_s' => 'DHL Päckchen S (bis 2 kg, unversichert)',
        'dhl_paeckchen_m' => 'DHL Päckchen M (bis 2 kg, unversichert)',
        'dhl_paket_2kg' => 'DHL Paket 2 kg (versichert + Sendungsverfolgung)',
        'dhl_paket_5kg' => 'DHL Paket 5 kg (versichert + Sendungsverfolgung)',
        'dhl_paket_10kg' => 'DHL Paket 10 kg (versichert + Sendungsverfolgung)',
        'hermes_s' => 'Hermes S-Paket (versichert, längste + kürzeste ≤ 50 cm)',
        'hermes_m' => 'Hermes M-Paket (versichert, längste + kürzeste ≤ 80 cm)',
        'grossbrief' => 'Deutsche Post Großbrief / Maxibrief',
        'warensendung' => 'Deutsche Post Warensendung',
        'nur_abholung' => 'Nur Abholung vor Ort',
        'individuell' => 'Individuell / siehe Hinweise'
    ];

    private const CATEGORY_LABELS = [
        'allgemein' => ['label' => 'Allgemein / Sonstiges', 'extras' => []],
        'elektronik' => ['label' => 'Elektronik & Technik', 'extras' => [
            'batteryHealth' => 'Akku-Zustand / Laufzeit',
            'factoryReset' => 'Werkseinstellungen / Account-Abmeldung',
            'connectors' => 'Anschlüsse / Softwarestand'
        ]],
        'kleidung' => ['label' => 'Kleidung, Schuhe & Accessoires', 'extras' => [
            'size' => 'Größe / Passform',
            'material' => 'Material / Pflegehinweis',
            'measurements' => 'Exakte Maße (cm)'
        ]],
        'moebel' => ['label' => 'Möbel & Wohnen', 'extras' => [
            'dimensions' => 'Maße (B × H × T in cm)',
            'material' => 'Material / Oberfläche',
            'disassemblable' => 'Zerlegbarkeit / Transport',
            'pickupFloor' => 'Abholhinweis (Etage / Aufzug)'
        ]],
        'sammler' => ['label' => 'Sammlerstücke, Spiele & Sets', 'extras' => [
            'edition' => 'Auflage / Baujahr / Serie',
            'completeness' => 'Vollständigkeit geprüft',
            'packagingCondition' => 'Zustand von Karton / Siegel'
        ]],
        'werkzeug' => ['label' => 'Werkzeug & Heimwerken', 'extras' => [
            'powerSupply' => 'Antrieb / Spannung / Leistung',
            'batterySystem' => 'Akku-System / Kompatibilität',
            'accessoriesIncluded' => 'Koffer / Aufsätze / Blätter'
        ]],
        'medien' => ['label' => 'Bücher, Platten, Games & Medien', 'extras' => [
            'isbn' => 'ISBN / Katalognummer / System',
            'language' => 'Sprache / Ausgabe / USK',
            'mediaCondition' => 'Seiten / Disc / Cover-Zustand'
        ]]
    ];

    private const TRANSLIT_MAP = [
        'ä' => 'ae', 'Ä' => 'ae',
        'ö' => 'oe', 'Ö' => 'oe',
        'ü' => 'ue', 'Ü' => 'ue',
        'ß' => 'ss', 'ẞ' => 'ss',
        'á' => 'a', 'à' => 'a', 'â' => 'a', 'ã' => 'a', 'å' => 'a',
        'Á' => 'a', 'À' => 'a', 'Â' => 'a', 'Ã' => 'a', 'Å' => 'a',
        'é' => 'e', 'è' => 'e', 'ê' => 'e', 'ë' => 'e',
        'É' => 'e', 'È' => 'e', 'Ê' => 'e', 'Ë' => 'e',
        'í' => 'i', 'ì' => 'i', 'î' => 'i', 'ï' => 'i',
        'Í' => 'i', 'Ì' => 'i', 'Î' => 'i', 'Ï' => 'i',
        'ó' => 'o', 'ò' => 'o', 'ô' => 'o', 'õ' => 'o', 'ø' => 'o',
        'Ó' => 'o', 'Ò' => 'o', 'Ô' => 'o', 'Õ' => 'o', 'Ø' => 'o',
        'ú' => 'u', 'ù' => 'u', 'û' => 'u',
        'Ú' => 'u', 'Ù' => 'u', 'Û' => 'u',
        'ñ' => 'n', 'Ñ' => 'n', 'ç' => 'c', 'Ç' => 'c'
    ];

    public static function slugSegment(string $raw, string $fallback = 'foto', int $maxLen = 40): string
    {
        $noExt = preg_replace('/\.[^.]*$/', '', trim($raw)) ?? '';
        $mapped = strtr($noExt, self::TRANSLIT_MAP);
        $lower = strtolower($mapped);
        $ascii = preg_replace('/[^a-z0-9-]+/', '-', $lower) ?? '';
        $collapsed = preg_replace('/-+/', '-', $ascii) ?? '';
        $trimmed = trim($collapsed, '-');
        if ($maxLen > 0 && strlen($trimmed) > $maxLen) {
            $trimmed = rtrim(substr($trimmed, 0, $maxLen), '-');
        }
        return $trimmed !== '' ? $trimmed : $fallback;
    }

    /**
     * Produces the authoritative, collision-free ordered photo manifest.
     * Each entry contains index, mediaId, filename, origName, tag, note, isCover.
     */
    public static function buildPhotoManifest(array $photos, array $mediaIndex = []): array
    {
        $manifest = [];
        $usedNames = [];
        foreach (array_values($photos) as $idx => $p) {
            if (!is_array($p)) {
                continue;
            }
            $mid = (string)($p['mediaId'] ?? '');
            $origName = (string)($p['name'] ?? ($mediaIndex[$mid]['origName'] ?? 'foto.jpg'));
            $ext = strtolower((string)($mediaIndex[$mid]['ext'] ?? ''));
            if (!in_array($ext, ['jpg', 'png', 'webp', 'gif'], true)) {
                $ext = 'jpg';
            }
            $slug = self::slugSegment($origName, 'foto', 40);
            $prefix = sprintf('foto-%02d-%s', $idx + 1, $slug);
            $filename = $prefix . '.' . $ext;
            $n = 2;
            while (isset($usedNames[$filename])) {
                $filename = $prefix . '-' . $n . '.' . $ext;
                $n++;
            }
            $usedNames[$filename] = true;

            $manifest[] = [
                'index' => $idx,
                'mediaId' => $mid,
                'filename' => $filename,
                'origName' => $origName,
                'tag' => (string)($p['tag'] ?? 'Sonstiges'),
                'note' => (string)($p['note'] ?? ''),
                'isCover' => !empty($p['isCover'])
            ];
        }
        return $manifest;
    }

    private static function cleanVal(mixed $v): string
    {
        $s = trim((string)($v ?? ''));
        return $s === 'Nicht angegeben' ? '' : $s;
    }

    public static function buildChatGptPrompt(array $article, array $sellerProfile = [], ?array $manifest = null): string
    {
        $f = is_array($article['fields'] ?? null) ? $article['fields'] : [];
        $catId = (string)($article['categoryGroup'] ?? 'allgemein');
        $catMeta = self::CATEGORY_LABELS[$catId] ?? self::CATEGORY_LABELS['allgemein'];
        $photos = is_array($article['photos'] ?? null) ? $article['photos'] : [];
        $photoManifest = $manifest ?? self::buildPhotoManifest($photos);

        $lines = [
            'AUFTRAG: Erstelle ein verkaufsstarkes, ehrliches eBay.de-Angebot auf Deutsch für meinen konkreten Artikel.',
            'Nutze meine Angaben, die separat angehängten eigenen Produktfotos und den Referenzlink (wenn abrufbar).',
            '',
            'VERBINDLICHE REGELN',
            '- Meine Angaben und Fotos betreffen exakt mein Exemplar; das Referenzangebot dient nur zur sachlichen Produktidentifikation. Übernimm weder fremden Zustand, Zubehör, Preis noch fremde Texte ungeprüft.',
            '- Trenne allgemeine Herstellerdaten vom konkreten Zustand meines Artikels. Keine erfundenen Daten, keine unbestätigten Funktionsversprechen, keine reißerischen Superlative.',
            '- Vorhandene Mängel fair und klar benennen; aus Fotos keine Funktion oder Echtheit ableiten. Leere Felder bedeuten „unbekannt“, nicht automatisch „nein“.',
            '- Keine personenbezogenen Daten, keine Adressen und keine ablesbaren Seriennummern aus Fotos übernehmen.',
            '- Titel-Regel (Cassini-SEO): maximal 80 Zeichen inkl. Leerzeichen, wichtigste Suchbegriffe nach links (Marke + Modell + Produktart + Merkmale + Farbe/Größe), keine Füllwörter (TOP, WOW, !!!).',
            '- HTML-/Text-Regel: Keine externen Links, keine E-Mail-Adressen, keine Telefonnummern, keine aktiven Inhalte.',
            '- Eigene Notizen haben bei Widersprüchen Vorrang, sofern sie sachlich korrekt sind.',
            ''
        ];

        $appendGroup = static function (string $heading, array $entries) use (&$lines): void {
            $clean = array_values(array_filter($entries, static fn (array $e): bool => $e[1] !== ''));
            if (count($clean) === 0) {
                return;
            }
            $lines[] = $heading;
            foreach ($clean as [$label, $val]) {
                $lines[] = "{$label}: {$val}";
            }
            $lines[] = '';
        };

        $appendGroup('PRODUKT & REFERENZ', [
            ['Artikelbezeichnung / Modell', self::cleanVal($f['title'] ?? '')],
            ['Produktgruppe', $catMeta['label']],
            ['eBay-Referenzlink', self::cleanVal($f['url'] ?? '')],
            ['Produktdaten aus Referenzangebot', self::cleanVal($f['referenceNotes'] ?? '')],
            ['Marke / Hersteller', self::cleanVal($f['brand'] ?? '')],
            ['Kategorie', self::cleanVal($f['category'] ?? '')],
            ['Modellnummer / Variante', self::cleanVal($f['variant'] ?? '')],
            ['EAN / MPN / ISBN', self::cleanVal($f['identifier'] ?? '')]
        ]);

        $catExtras = [];
        $cf = (array)($article['categoryFields'] ?? []);
        foreach ($catMeta['extras'] as $k => $lbl) {
            $catExtras[] = [$lbl, self::cleanVal($cf[$k] ?? '')];
        }

        $appendGroup('ZUSTAND & FUNKTION', array_merge([
            ['Allgemeiner Zustand', self::cleanVal($f['condition'] ?? '')],
            ['Funktionsstatus', self::cleanVal($f['functionality'] ?? '')],
            ['Gebrauchsspuren / optischer Zustand', self::cleanVal($f['wear'] ?? '')],
            ['Mängel / fehlende Teile', self::cleanVal($f['defects'] ?? '')],
            ['Alter / Nutzung / Vorgeschichte', self::cleanVal($f['history'] ?? '')]
        ], $catExtras));

        $specParts = [];
        foreach (($article['specifics'] ?? []) as $sp) {
            if (is_array($sp) && !empty($sp['key']) && !empty($sp['value'])) {
                $specParts[] = "{$sp['key']}: {$sp['value']}";
            }
        }

        $appendGroup('DETAILS & LIEFERUMFANG', [
            ['Besonderheiten / Verkaufsargumente', self::cleanVal($f['features'] ?? '')],
            ['Maße / Material / technische Daten', self::cleanVal($f['specs'] ?? '')],
            ['Erfasste Artikelmerkmale', implode(' | ', $specParts)],
            ['Im Lieferumfang enthalten', self::cleanVal($f['included'] ?? '')],
            ['Ausdrücklich nicht enthalten', self::cleanVal($f['excluded'] ?? '')],
            ['Verpackung / Nachweise (für Text)', self::cleanVal($f['documents'] ?? '')]
        ]);

        $shipPreset = self::SHIPPING_LABELS[(string)($f['shippingPreset'] ?? '')] ?? '';
        $appendGroup('VERKAUF & ABWICKLUNG', [
            ['Verkaufsart', self::cleanVal($f['saleType'] ?? '')],
            ['Haushalt / Kontext', self::cleanVal($sellerProfile['householdNote'] ?? '')],
            ['Übergabe', self::cleanVal($f['shipping'] ?? '')],
            ['Versandart', $shipPreset],
            ['Versandkosten-Angabe', self::cleanVal($f['shippingCost'] ?? '')],
            ['Preisidee (nur Kontext, nicht in Beschreibung drucken)', self::cleanVal($f['price'] ?? '')],
            ['Abholort / Region', self::cleanVal($f['location'] ?? '')],
            ['Abwicklung / Versandhinweise', self::cleanVal($f['saleNotes'] ?? '')],
            ['Rechtlicher Hinweis (nur falls gewünscht)', !empty($f['includeLegalDisclaimer']) ? self::cleanVal($sellerProfile['legalDisclaimerText'] ?? '') : '']
        ]);

        if (self::cleanVal($f['saleType'] ?? '') === 'Gewerblicher Verkauf') {
            $appendGroup('GPSR / PRODUKTSICHERHEIT (GEWERBLICH)', [
                ['Herstellerangaben', self::cleanVal($sellerProfile['gpsrManufacturer'] ?? '')],
                ['EU-Verantwortliche Person', self::cleanVal($sellerProfile['gpsrEuResponsible'] ?? '')],
                ['Warn-/Sicherheitshinweise', self::cleanVal(($f['gpsrNotes'] ?? '') ?: ($sellerProfile['gpsrSafetyNote'] ?? ''))]
            ]);
        }

        $appendGroup('TEXT-BRIEFING', [
            ['Schreibstil', self::cleanVal($f['tone'] ?? '')],
            ['Textlänge', self::cleanVal($f['length'] ?? '')],
            ['Eigene Notizen / Prioritäten', self::cleanVal($f['notes'] ?? '')],
            ['Nicht erwähnen / vermeiden', self::cleanVal($f['avoid'] ?? '')]
        ]);

        $lines[] = 'EIGENE PRODUKTFOTOS (Hinweis: Private Kaufbelege sind nicht beigefügt)';
        if (count($photoManifest) > 0) {
            foreach ($photoManifest as $pm) {
                $parts = [$pm['filename']];
                if ($pm['isCover']) {
                    $parts[] = '(Titelbild)';
                }
                if ($pm['tag'] !== '') {
                    $parts[] = "[{$pm['tag']}]";
                }
                if (trim($pm['note']) !== '') {
                    $parts[] = '— ' . trim($pm['note']);
                }
                $lines[] = ($pm['index'] + 1) . '. ' . implode(' ', $parts);
            }
        } else {
            $lines[] = 'Keine Fotos im Briefing hinterlegt.';
        }
        $lines[] = '';

        $requested = is_array($article['outputs'] ?? null) && count($article['outputs']) > 0
            ? $article['outputs']
            : ['title', 'description'];

        $lines[] = 'GEWÜNSCHTE AUSGABE & FORMAT (bitte exakt mit diesen Trennmarken antworten)';
        foreach (self::OUTPUT_LABELS as $k => $lbl) {
            if (in_array($k, $requested, true)) {
                $lines[] = "- {$lbl}";
            }
        }
        $lines[] = '';
        $lines[] = 'Nutze für deine Antwort exakt diese Abschnitts-Überschriften (nicht benötigte Abschnitte einfach weglassen):';
        $sectionHeaders = [
            'title' => '=== EBAY-TITEL ===',
            'description' => '=== VERKAUFSBESCHREIBUNG ===',
            'bullets' => '=== HIGHLIGHTS ===',
            'specifics' => '=== ARTIKELMERKMALE ===',
            'kleinanzeigen' => '=== KLEINANZEIGEN ===',
            'questions' => '=== RÜCKFRAGEN ==='
        ];
        foreach ($sectionHeaders as $k => $hdr) {
            if (in_array($k, $requested, true)) {
                $lines[] = $hdr;
            }
        }

        return implode("\n", $lines);
    }

    /**
     * Generates HTML dossier.
     * - When $embeddedDataUrls === null (inside ZIP archives): uses clean relative file paths matching the manifest.
     * - When $embeddedDataUrls !== null (standalone HTML export): embeds verified base64 data URLs.
     */
    public static function buildDossierHtml(array $article, array $sellerProfile, array $manifest, ?array $embeddedDataUrls = null): string
    {
        $f = is_array($article['fields'] ?? null) ? $article['fields'] : [];
        $title = self::cleanVal($f['title'] ?? '') ?: 'Unbenannter Artikel';
        $rawUrl = self::cleanVal($f['url'] ?? '');
        $refUrl = '';
        if ($rawUrl !== '' && preg_match('/^https?:\/\//i', $rawUrl) && filter_var($rawUrl, FILTER_VALIDATE_URL)) {
            $refUrl = $rawUrl;
        }
        $prompt = self::buildChatGptPrompt($article, $sellerProfile, $manifest);

        $photoBlocks = [];
        foreach ($manifest as $pm) {
            $src = $embeddedDataUrls !== null
                ? (string)($embeddedDataUrls[$pm['index']] ?? '')
                : $pm['filename'];
            $imgTag = $src !== ''
                ? '<img src="' . ld2_esc($src) . '" alt="' . ld2_esc($pm['note'] !== '' ? $pm['note'] : $pm['origName']) . '">'
                : '<div class="missing">Bild nicht eingebettet</div>';
            $cap = ld2_esc($pm['filename'])
                . ($pm['tag'] !== '' ? ' · ' . ld2_esc($pm['tag']) : '')
                . ($pm['note'] !== '' ? ' · ' . ld2_esc($pm['note']) : '');
            $photoBlocks[] = "<figure>{$imgTag}<figcaption>{$cap}</figcaption></figure>";
        }
        $photosHtml = count($photoBlocks) > 0 ? implode('', $photoBlocks) : '<p>Keine Fotos hinterlegt.</p>';
        $dateDe = date('d.m.Y');

        return "<!doctype html>\n<html lang=\"de\">\n<head>\n<meta charset=\"utf-8\">\n<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">\n"
            . '<title>' . ld2_esc($title) . " – Artikel-Dossier</title>\n<style>\n"
            . "body{font:15px/1.55 system-ui,-apple-system,sans-serif;max-width:960px;margin:28px auto;padding:0 18px;color:#161e2b}\n"
            . "h1{font-size:28px;line-height:1.18;margin:6px 0 10px}\nsmall,figcaption{color:#5b6677}\na{color:#2152cc}\n"
            . "pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#f4f5f7;padding:16px;border-radius:8px;font:13px/1.5 ui-monospace,Consolas,monospace}\n"
            . ".grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:14px}\nfigure{margin:0;break-inside:avoid}\n"
            . "img{width:100%;max-height:300px;object-fit:contain;background:#f4f5f7;border-radius:6px}\nfigcaption{font-size:12px;margin-top:4px;overflow-wrap:anywhere}\n"
            . "@media print{body{margin:0;padding:0}pre{background:none;padding:0}.grid{grid-template-columns:repeat(2,1fr)}}\n"
            . "</style>\n</head>\n<body>\n"
            . "<small>LISTING DESK V2 · ARTIKEL-DOSSIER · {$dateDe}</small>\n"
            . '<h1>' . ld2_esc($title) . "</h1>\n"
            . ($refUrl !== '' ? '<p>Referenz: <a href="' . ld2_esc($refUrl) . '" rel="noopener noreferrer">' . ld2_esc($refUrl) . "</a></p>\n" : '')
            . '<section><h2>ChatGPT-Briefing</h2><pre>' . ld2_esc($prompt) . "</pre></section>\n"
            . '<section><h2>Eigene Produktfotos (' . count($manifest) . ')</h2><div class="grid">' . $photosHtml . "</div></section>\n"
            . "<small>Hinweis: Private Kaufbelege und interne Verkaufs-/Trackingdaten sind nicht Teil dieses Dossiers.</small>\n"
            . "</body>\n</html>";
    }
}
