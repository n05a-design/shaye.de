<?php
declare(strict_types=1);

if (!defined('LD2_APP')) {
    http_response_code(403);
    exit('Forbidden');
}

final class Schema
{
    public const STATUSES = ['entwurf', 'bereit_ki', 'text_fertig', 'eingestellt', 'verkauft', 'versendet', 'storniert', 'archiviert'];
    public const SALE_OUTCOMES = ['normal', 'cancelled', 'partial_refund'];
    public const CATEGORY_GROUPS = ['allgemein', 'elektronik', 'kleidung', 'moebel', 'sammler', 'werkzeug', 'medien'];
    public const OUTPUT_KEYS = ['title', 'description', 'bullets', 'specifics', 'kleinanzeigen', 'questions'];
    public const MAX_PHOTOS_PER_ARTICLE = 40;
    public const MAX_RECEIPTS_PER_ARTICLE = 20;
    public const MAX_SPECIFICS_PER_ARTICLE = 60;
    public const MAX_TEXT_LENGTH = 60000;

    public const DEFAULT_LEGAL_TEXT = 'Privatverkauf aus privatem Haushalt: Der Verkauf erfolgt unter Ausschluss jeglicher Sachmängelhaftung. Die Haftung auf Schadenersatz wegen Verletzungen von Gesundheit, Körper oder Leben und grob fahrlässiger und/oder vorsätzlicher Verletzungen meiner Pflichten als Verkäufer bleibt davon unberührt. Keine Rücknahme oder Garantie.';

    private static function assertStringWithin(mixed $val, string $label, int $maxLen = self::MAX_TEXT_LENGTH): string
    {
        if ($val === null) {
            return '';
        }
        if (!is_scalar($val)) {
            throw new InvalidArgumentException("Ungültiger Textwert für {$label}.");
        }
        $s = (string)$val;
        if (mb_strlen($s, 'UTF-8') > $maxLen) {
            throw new InvalidArgumentException("{$label} überschreitet das zulässige Zeichenlimit ({$maxLen}).");
        }
        return $s;
    }

    public static function defaultSellerProfile(): array
    {
        return [
            'sellerType' => 'Privatverkauf',
            'location' => '',
            'householdNote' => 'Nichtraucherhaushalt, keine Haustiere',
            'defaultShippingPreset' => 'dhl_paket_2kg',
            'defaultShippingNotes' => 'Sorgfältig verpackt, Versand mit Sendungsverfolgung',
            'defaultTone' => 'Knackig, sachlich und ansprechend',
            'defaultLength' => 'Kompakt (ca. 60–120 Wörter)',
            'defaultOutputs' => ['title', 'description', 'bullets', 'specifics', 'questions'],
            'includeLegalDisclaimer' => false,
            'legalDisclaimerText' => self::DEFAULT_LEGAL_TEXT,
            'gpsrManufacturer' => '',
            'gpsrEuResponsible' => '',
            'gpsrSafetyNote' => ''
        ];
    }

    public static function defaultTemplates(): array
    {
        return [
            [
                'id' => 'tpl_elektronik',
                'name' => 'Elektronik & Technik',
                'description' => 'Mit Funktionsprüfung, Akku-/Reset-Hinweis und Seriennummernschutz.',
                'categoryGroup' => 'elektronik',
                'fields' => [
                    'category' => 'Elektronik',
                    'condition' => 'Gebraucht',
                    'functionality' => 'Voll funktionsfähig (getestet)',
                    'excluded' => 'Abgebildete Dekoration und nicht genannte Kabel',
                    'avoid' => 'Keine Seriennummern aus Fotos abschreiben, keine übertriebenen Superlative'
                ],
                'categoryFields' => [
                    'factoryReset' => 'Auf Werkseinstellungen zurückgesetzt / abgemeldet',
                    'batteryHealth' => '',
                    'connectors' => ''
                ]
            ],
            [
                'id' => 'tpl_kleidung',
                'name' => 'Kleidung & Schuhe',
                'description' => 'Pre-Loved-Zustandsstufen, Maße, Material und Pflegehinweis.',
                'categoryGroup' => 'kleidung',
                'fields' => [
                    'category' => 'Kleidung & Accessoires',
                    'condition' => 'Gebraucht: Hervorragend',
                    'functionality' => 'Nicht relevant',
                    'excluded' => 'Kleiderbügel / Dekoration'
                ],
                'categoryFields' => [
                    'size' => '',
                    'material' => '',
                    'measurements' => ''
                ]
            ],
            [
                'id' => 'tpl_moebel',
                'name' => 'Möbel & Wohnen (Abholung)',
                'description' => 'Maße, Zerlegbarkeit, Etage/Tragehilfe und Abholhinweise.',
                'categoryGroup' => 'moebel',
                'fields' => [
                    'category' => 'Möbel & Wohnen',
                    'condition' => 'Gebraucht',
                    'functionality' => 'Voll funktionsfähig (getestet)',
                    'shipping' => 'Abholung',
                    'shippingPreset' => 'nur_abholung'
                ],
                'categoryFields' => [
                    'dimensions' => '',
                    'material' => '',
                    'disassemblable' => 'Teilweise zerlegbar',
                    'pickupFloor' => ''
                ]
            ],
            [
                'id' => 'tpl_sammler',
                'name' => 'Sammlerstück & Set',
                'description' => 'Auflage, Vollständigkeit, OVP-Zustand und Sammlerdetails.',
                'categoryGroup' => 'sammler',
                'fields' => [
                    'category' => 'Sammeln & Seltenes',
                    'condition' => 'Gebraucht',
                    'functionality' => 'Nicht relevant',
                    'documents' => 'Originalverpackung vorhanden'
                ],
                'categoryFields' => [
                    'edition' => '',
                    'completeness' => 'Vollständig geprüft',
                    'packagingCondition' => ''
                ]
            ],
            [
                'id' => 'tpl_werkzeug',
                'name' => 'Werkzeug & Heimwerken',
                'description' => 'Leistung, Spannung/Akku-System, Koffer und Verschleißteile.',
                'categoryGroup' => 'werkzeug',
                'fields' => [
                    'category' => 'Heimwerker / Werkzeug',
                    'condition' => 'Gebraucht',
                    'functionality' => 'Voll funktionsfähig (getestet)'
                ],
                'categoryFields' => [
                    'powerSupply' => '',
                    'batterySystem' => '',
                    'accessoriesIncluded' => ''
                ]
            ]
        ];
    }

    public static function defaultArticleFields(array $profile = []): array
    {
        return [
            'title' => '',
            'url' => '',
            'referenceNotes' => '',
            'brand' => '',
            'category' => '',
            'variant' => '',
            'identifier' => '',
            'condition' => 'Nicht angegeben',
            'functionality' => 'Nicht angegeben',
            'wear' => '',
            'defects' => '',
            'history' => '',
            'features' => '',
            'specs' => '',
            'included' => '',
            'excluded' => '',
            'documents' => '',
            'saleType' => (string)($profile['sellerType'] ?? 'Privatverkauf'),
            'shipping' => 'Versand oder Abholung',
            'shippingPreset' => (string)($profile['defaultShippingPreset'] ?? 'dhl_paket_2kg'),
            'shippingCost' => '',
            'price' => '',
            'location' => (string)($profile['location'] ?? ''),
            'saleNotes' => (string)($profile['defaultShippingNotes'] ?? ''),
            'tone' => (string)($profile['defaultTone'] ?? 'Knackig, sachlich und ansprechend'),
            'length' => (string)($profile['defaultLength'] ?? 'Kompakt (ca. 60–120 Wörter)'),
            'notes' => '',
            'avoid' => '',
            'gpsrNotes' => '',
            'includeLegalDisclaimer' => !empty($profile['includeLegalDisclaimer'])
        ];
    }

    public static function createInitialState(): array
    {
        return [
            'schemaVersion' => LD2_SCHEMA_VERSION,
            'sellerProfile' => self::defaultSellerProfile(),
            'templates' => self::defaultTemplates(),
            'articles' => [],
            'settings' => [
                'theme' => 'system',
                'editorMode' => 'full',
                'defaultView' => 'dashboard',
                'lastArticleId' => ''
            ],
            'history' => []
        ];
    }

    public static function normalizeArticle(array $raw, array $profile = []): array
    {
        $now = gmdate('c');
        $id = Security::sanitizeId((string)($raw['id'] ?? '')) ?? ('art_' . bin2hex(random_bytes(6)));
        $status = in_array((string)($raw['status'] ?? ''), self::STATUSES, true) ? (string)$raw['status'] : 'entwurf';
        $catGroup = in_array((string)($raw['categoryGroup'] ?? ''), self::CATEGORY_GROUPS, true) ? (string)$raw['categoryGroup'] : 'allgemein';

        $defaults = self::defaultArticleFields($profile);
        $rawFields = is_array($raw['fields'] ?? null) ? $raw['fields'] : [];
        $fields = [];
        foreach ($defaults as $k => $defVal) {
            if (is_bool($defVal)) {
                $fields[$k] = array_key_exists($k, $rawFields) ? (bool)$rawFields[$k] : $defVal;
            } else {
                $val = $rawFields[$k] ?? $defVal;
                $fields[$k] = self::assertStringWithin($val, "Feld {$k}", 20000);
            }
        }

        $catFields = [];
        if (is_array($raw['categoryFields'] ?? null)) {
            foreach ($raw['categoryFields'] as $ck => $cv) {
                if (is_string($ck) && preg_match('/^[a-zA-Z0-9_-]{1,64}$/', $ck) && $cv !== null) {
                    $catFields[$ck] = self::assertStringWithin($cv, "Kategoriefeld {$ck}", 10000);
                }
            }
        }

        $specifics = [];
        if (is_array($raw['specifics'] ?? null)) {
            if (count($raw['specifics']) > self::MAX_SPECIFICS_PER_ARTICLE) {
                throw new InvalidArgumentException('Maximal ' . self::MAX_SPECIFICS_PER_ARTICLE . ' Artikelmerkmale pro Artikel erlaubt.');
            }
            foreach ($raw['specifics'] as $row) {
                if (!is_array($row)) {
                    continue;
                }
                $k = trim(self::assertStringWithin($row['key'] ?? '', 'Merkmal-Name', 200));
                $v = trim(self::assertStringWithin($row['value'] ?? '', 'Merkmal-Wert', 1000));
                if ($k !== '' || $v !== '') {
                    $specifics[] = ['key' => $k, 'value' => $v];
                }
            }
        }

        $outputs = [];
        if (is_array($raw['outputs'] ?? null)) {
            foreach ($raw['outputs'] as $o) {
                if (is_string($o) && in_array($o, self::OUTPUT_KEYS, true) && !in_array($o, $outputs, true)) {
                    $outputs[] = $o;
                }
            }
        }
        if (empty($outputs)) {
            $outputs = ['title', 'description', 'questions'];
        }

        $photos = [];
        if (is_array($raw['photos'] ?? null)) {
            if (count($raw['photos']) > self::MAX_PHOTOS_PER_ARTICLE) {
                throw new InvalidArgumentException('Maximal ' . self::MAX_PHOTOS_PER_ARTICLE . ' Fotos pro Artikel erlaubt.');
            }
            foreach ($raw['photos'] as $p) {
                if (!is_array($p)) {
                    continue;
                }
                $mediaId = Security::sanitizeId((string)($p['mediaId'] ?? ''));
                if ($mediaId === null) {
                    throw new InvalidArgumentException('Ungültige Foto-Medien-ID im Artikel.');
                }
                $photos[] = [
                    'id' => Security::sanitizeId((string)($p['id'] ?? '')) ?? ('ph_' . bin2hex(random_bytes(5))),
                    'mediaId' => $mediaId,
                    'name' => self::assertStringWithin($p['name'] ?? 'foto.jpg', 'Fotoname', 250),
                    'note' => self::assertStringWithin($p['note'] ?? '', 'Fotonotiz', 2000),
                    'tag' => self::assertStringWithin($p['tag'] ?? 'Sonstiges', 'Fototag', 80),
                    'isCover' => !empty($p['isCover']),
                    'piiChecked' => !empty($p['piiChecked']),
                    'width' => max(0, (int)($p['width'] ?? 0)),
                    'height' => max(0, (int)($p['height'] ?? 0)),
                    'origWidth' => max(0, (int)($p['origWidth'] ?? 0)),
                    'origHeight' => max(0, (int)($p['origHeight'] ?? 0)),
                    'bytes' => max(0, (int)($p['bytes'] ?? 0)),
                    'addedAt' => is_string($p['addedAt'] ?? null) ? $p['addedAt'] : $now
                ];
            }
        }
        if (count($photos) > 0 && !array_reduce($photos, static fn (bool $c, array $p): bool => $c || $p['isCover'], false)) {
            $photos[0]['isCover'] = true;
        }

        $receipts = [];
        if (is_array($raw['receipts'] ?? null)) {
            if (count($raw['receipts']) > self::MAX_RECEIPTS_PER_ARTICLE) {
                throw new InvalidArgumentException('Maximal ' . self::MAX_RECEIPTS_PER_ARTICLE . ' private Belege pro Artikel erlaubt.');
            }
            foreach ($raw['receipts'] as $rc) {
                if (!is_array($rc)) {
                    continue;
                }
                $mediaId = Security::sanitizeId((string)($rc['mediaId'] ?? ''));
                if ($mediaId === null) {
                    throw new InvalidArgumentException('Ungültige Beleg-Medien-ID im Artikel.');
                }
                $receipts[] = [
                    'id' => Security::sanitizeId((string)($rc['id'] ?? '')) ?? ('rc_' . bin2hex(random_bytes(5))),
                    'mediaId' => $mediaId,
                    'name' => self::assertStringWithin($rc['name'] ?? 'beleg', 'Belegname', 250),
                    'note' => self::assertStringWithin($rc['note'] ?? '', 'Belegnotiz', 1000),
                    'mime' => self::assertStringWithin($rc['mime'] ?? 'application/pdf', 'Beleg-MIME', 100),
                    'bytes' => max(0, (int)($rc['bytes'] ?? 0)),
                    'addedAt' => is_string($rc['addedAt'] ?? null) ? $rc['addedAt'] : $now
                ];
            }
        }

        $rawResult = is_array($raw['result'] ?? null) ? $raw['result'] : [];
        $result = [
            'ebayTitle' => self::assertStringWithin($rawResult['ebayTitle'] ?? '', 'eBay-Titel', 400),
            'descriptionPlain' => self::assertStringWithin($rawResult['descriptionPlain'] ?? '', 'Beschreibung', self::MAX_TEXT_LENGTH),
            'descriptionHtml' => self::assertStringWithin($rawResult['descriptionHtml'] ?? '', 'eBay-HTML', self::MAX_TEXT_LENGTH),
            'bulletsText' => self::assertStringWithin($rawResult['bulletsText'] ?? '', 'Highlights', 20000),
            'kleinanzeigenText' => self::assertStringWithin($rawResult['kleinanzeigenText'] ?? '', 'Kleinanzeigen-Text', 20000),
            'aiQuestions' => self::assertStringWithin($rawResult['aiQuestions'] ?? '', 'KI-Rückfragen', 20000),
            'rawAiResponse' => self::assertStringWithin($rawResult['rawAiResponse'] ?? '', 'KI-Rohantwort', self::MAX_TEXT_LENGTH),
            'updatedAt' => is_string($rawResult['updatedAt'] ?? null) ? $rawResult['updatedAt'] : ''
        ];

        $rawListing = is_array($raw['listing'] ?? null) ? $raw['listing'] : [];
        $numOrNull = static function (mixed $v): ?float {
            if ($v === null || $v === '') {
                return null;
            }
            if (is_numeric($v)) {
                return round((float)$v, 2);
            }
            return null;
        };
        $outcome = in_array((string)($rawListing['saleOutcome'] ?? ''), self::SALE_OUTCOMES, true)
            ? (string)$rawListing['saleOutcome']
            : ($status === 'storniert' ? 'cancelled' : 'normal');

        $listing = [
            'ebayLiveUrl' => self::assertStringWithin($rawListing['ebayLiveUrl'] ?? '', 'eBay-URL', 1500),
            'listedAt' => self::assertStringWithin($rawListing['listedAt'] ?? '', 'Einstelldatum', 40),
            'soldAt' => self::assertStringWithin($rawListing['soldAt'] ?? '', 'Verkaufsdatum', 40),
            'saleOutcome' => $outcome,
            'askingPriceEur' => $numOrNull($rawListing['askingPriceEur'] ?? null),
            'soldPriceEur' => $numOrNull($rawListing['soldPriceEur'] ?? null),
            'shippingChargedEur' => $numOrNull($rawListing['shippingChargedEur'] ?? null),
            'refundedEur' => $numOrNull($rawListing['refundedEur'] ?? null),
            'feesEur' => $numOrNull($rawListing['feesEur'] ?? null),
            'sellerShippingCostEur' => $numOrNull($rawListing['sellerShippingCostEur'] ?? null),
            'privateBuyerNote' => self::assertStringWithin($rawListing['privateBuyerNote'] ?? '', 'Käufernotiz', 4000),
            'trackingNumber' => self::assertStringWithin($rawListing['trackingNumber'] ?? '', 'Sendungsnummer', 200)
        ];

        $out = [
            'id' => $id,
            'createdAt' => is_string($raw['createdAt'] ?? null) && $raw['createdAt'] !== '' ? $raw['createdAt'] : $now,
            'updatedAt' => is_string($raw['updatedAt'] ?? null) && $raw['updatedAt'] !== '' ? $raw['updatedAt'] : $now,
            'status' => $status,
            'categoryGroup' => $catGroup,
            'fields' => $fields,
            'categoryFields' => (object)$catFields,
            'specifics' => $specifics,
            'outputs' => $outputs,
            'photos' => $photos,
            'receipts' => $receipts,
            'result' => $result,
            'listing' => $listing
        ];

        if (isset($raw['legacyMeta']) && is_array($raw['legacyMeta'])) {
            $out['legacyMeta'] = $raw['legacyMeta'];
        }
        return $out;
    }

    public static function normalizeState(array $raw): array
    {
        if (!Security::safeKeys($raw)) {
            throw new InvalidArgumentException('Ungültige Schlüssel im Arbeitsstand erkannt.');
        }

        $baseProfile = self::defaultSellerProfile();
        $inProfile = is_array($raw['sellerProfile'] ?? null) ? $raw['sellerProfile'] : [];
        $profile = [];
        foreach ($baseProfile as $k => $defVal) {
            if (is_bool($defVal)) {
                $profile[$k] = array_key_exists($k, $inProfile) ? (bool)$inProfile[$k] : $defVal;
            } elseif (is_array($defVal)) {
                $arr = is_array($inProfile[$k] ?? null) ? array_values(array_filter($inProfile[$k], static fn ($x) => is_string($x) && in_array($x, self::OUTPUT_KEYS, true))) : $defVal;
                $profile[$k] = count($arr) > 0 ? array_values(array_unique($arr)) : $defVal;
            } else {
                $v = $inProfile[$k] ?? $defVal;
                $profile[$k] = self::assertStringWithin($v, "Profilfeld {$k}", 10000);
            }
        }

        $templates = [];
        if (array_key_exists('templates', $raw) && is_array($raw['templates'])) {
            if (count($raw['templates']) > 100) {
                throw new InvalidArgumentException('Maximal 100 Vorlagen zulässig.');
            }
            foreach ($raw['templates'] as $tpl) {
                if (!is_array($tpl)) {
                    continue;
                }
                $tid = Security::sanitizeId((string)($tpl['id'] ?? '')) ?? ('tpl_' . bin2hex(random_bytes(4)));
                $catGroup = in_array((string)($tpl['categoryGroup'] ?? ''), self::CATEGORY_GROUPS, true) ? (string)$tpl['categoryGroup'] : 'allgemein';
                $fields = [];
                if (is_array($tpl['fields'] ?? null)) {
                    foreach ($tpl['fields'] as $fk => $fv) {
                        if (is_string($fk) && is_scalar($fv)) {
                            $fields[$fk] = self::assertStringWithin($fv, "Vorlagenfeld {$fk}", 6000);
                        }
                    }
                }
                $cFields = [];
                if (is_array($tpl['categoryFields'] ?? null)) {
                    foreach ($tpl['categoryFields'] as $ck => $cv) {
                        if (is_string($ck) && is_scalar($cv)) {
                            $cFields[$ck] = self::assertStringWithin($cv, "Vorlagen-Kategoriefeld {$ck}", 4000);
                        }
                    }
                }
                $templates[] = [
                    'id' => $tid,
                    'name' => self::assertStringWithin($tpl['name'] ?? 'Vorlage', 'Vorlagenname', 150),
                    'description' => self::assertStringWithin($tpl['description'] ?? '', 'Vorlagenbeschreibung', 600),
                    'categoryGroup' => $catGroup,
                    'fields' => (object)$fields,
                    'categoryFields' => (object)$cFields
                ];
            }
        } else {
            $templates = self::defaultTemplates();
        }

        $articles = [];
        $seenIds = [];
        if (is_array($raw['articles'] ?? null)) {
            foreach ($raw['articles'] as $art) {
                if (!is_array($art)) {
                    continue;
                }
                $norm = self::normalizeArticle($art, $profile);
                if (isset($seenIds[$norm['id']])) {
                    $norm['id'] = 'art_' . bin2hex(random_bytes(6));
                }
                $seenIds[$norm['id']] = true;
                $articles[] = $norm;
            }
        }

        $inSettings = is_array($raw['settings'] ?? null) ? $raw['settings'] : [];
        $theme = in_array((string)($inSettings['theme'] ?? ''), ['light', 'dark', 'system'], true) ? (string)$inSettings['theme'] : 'system';
        $editorMode = in_array((string)($inSettings['editorMode'] ?? ''), ['quick', 'full'], true) ? (string)$inSettings['editorMode'] : 'full';
        $defaultView = in_array((string)($inSettings['defaultView'] ?? ''), ['dashboard', 'editor', 'templates', 'workspace'], true) ? (string)$inSettings['defaultView'] : 'dashboard';
        $settings = [
            'theme' => $theme,
            'editorMode' => $editorMode,
            'defaultView' => $defaultView,
            'lastArticleId' => self::assertStringWithin($inSettings['lastArticleId'] ?? '', 'lastArticleId', 120)
        ];

        $history = [];
        if (is_array($raw['history'] ?? null)) {
            foreach (array_slice($raw['history'], -200) as $h) {
                if (!is_array($h)) {
                    continue;
                }
                $history[] = [
                    'id' => mb_substr((string)($h['id'] ?? bin2hex(random_bytes(4))), 0, 64),
                    'at' => mb_substr((string)($h['at'] ?? gmdate('c')), 0, 40),
                    'action' => mb_substr((string)($h['action'] ?? ''), 0, 60),
                    'articleId' => mb_substr((string)($h['articleId'] ?? ''), 0, 120),
                    'summary' => mb_substr((string)($h['summary'] ?? ''), 0, 300)
                ];
            }
        }

        return [
            'schemaVersion' => LD2_SCHEMA_VERSION,
            'sellerProfile' => $profile,
            'templates' => $templates,
            'articles' => $articles,
            'settings' => $settings,
            'history' => $history
        ];
    }

    /**
     * Losslessly converts a v1.1 "listing-desk" record (preserving all 26 fields, all 5 outputs, and unknown extra keys).
     */
    public static function convertV1Record(array $v1, array $profile, array $extractedPhotos = []): array
    {
        $fields = self::defaultArticleFields($profile);
        $v1Fields = is_array($v1['fields'] ?? null) ? $v1['fields'] : [];
        $unknownFields = [];
        foreach ($v1Fields as $k => $v) {
            if (!is_string($k) || !is_scalar($v)) {
                continue;
            }
            if (array_key_exists($k, $fields)) {
                $fields[$k] = (string)$v;
            } else {
                $unknownFields[$k] = (string)$v;
            }
        }

        $outputs = [];
        if (is_array($v1['outputs'] ?? null)) {
            foreach ($v1['outputs'] as $o) {
                if (is_string($o) && in_array($o, self::OUTPUT_KEYS, true) && !in_array($o, $outputs, true)) {
                    $outputs[] = $o;
                }
            }
        }
        if (empty($outputs)) {
            $outputs = ['title', 'description', 'questions'];
        }

        $payload = [
            'id' => Security::sanitizeId((string)($v1['id'] ?? '')) ?? ('art_' . bin2hex(random_bytes(6))),
            'createdAt' => is_string($v1['created'] ?? null) ? $v1['created'] : gmdate('c'),
            'updatedAt' => is_string($v1['updated'] ?? null) ? $v1['updated'] : gmdate('c'),
            'status' => 'entwurf',
            'categoryGroup' => 'allgemein',
            'fields' => $fields,
            'outputs' => $outputs,
            'photos' => $extractedPhotos
        ];
        if (count($unknownFields) > 0) {
            $payload['legacyMeta'] = ['v1ExtraFields' => $unknownFields];
        }
        return self::normalizeArticle($payload, $profile);
    }
}
