<?php
declare(strict_types=1);

if (!defined('CS8_APP')) {
    http_response_code(403);
    exit('Forbidden');
}

final class PartialArchive
{
    public const FORMAT = 'career-studio-v8-partial';

    private static function collectCsvIds(string $raw): array
    {
        if (trim($raw) === '') {
            return [];
        }
        preg_match_all('/\b[A-Z]{2,5}-\d{2,6}\b/', $raw, $m);
        return array_values(array_unique($m[0] ?? []));
    }

    /**
     * Extracts a coherent, self-contained partial slice from full workspace state.
     * Preserves ALL private fields within scope (private backup class).
     */
    public static function extractScope(array $state, int $baseRevision, array $spec, ?array $catalog = null): array
    {
        $state = json_decode(json_encode($state, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES) ?: '{}', true) ?: [];
        $scopeType = (string)($spec['scopeType'] ?? 'answer');
        $scopeId = (string)($spec['scopeId'] ?? '');
        $includeMedia = ($spec['includeMedia'] ?? true) !== false;
        $label = trim((string)($spec['label'] ?? ''));
        $catalog = $catalog ?? cs8_load_catalog();

        $partial = [
            'answers' => [],
            'records' => [],
            'projectMeta' => [],
            'values' => null,
            'valueNotes' => null,
            'interests' => [],
            'skills' => [],
            'portfolioCollections' => [],
            'mediaAssets' => [],
            'jobs' => [],
            'claims' => [],
            'excerpts' => [],
            'analyses' => [],
            'documents' => [],
            'identity' => null,
            'resumePosition' => null
        ];

        $stableIds = [];
        $references = [];
        $releaseStatuses = [];
        $desiredMediaIds = [];
        $affectedRecords = [];

        $addAnswer = static function (string $key) use (&$state, &$partial, &$stableIds, &$references, &$releaseStatuses): void {
            if (!isset($state['answers'][$key]) || !is_array($state['answers'][$key])) {
                return;
            }
            $ans = $state['answers'][$key];
            $partial['answers'][$key] = $ans;
            $stableIds[] = $key;
            $releaseStatuses[$key] = (string)($ans['visibility'] ?? 'Nicht geprüft / intern');
            foreach (self::collectCsvIds((string)($ans['source'] ?? '')) as $rid) {
                $references[] = $rid;
            }
        };

        $addProject = static function (string $regName, array $rec) use (&$state, &$partial, &$stableIds, &$references, &$releaseStatuses, &$desiredMediaIds): void {
            $id = (string)($rec['id'] ?? '');
            if ($id === '') {
                return;
            }
            $partial['records'][$regName][] = $rec;
            $stableIds[] = $id;
            $d = is_array($rec['data'] ?? null) ? $rec['data'] : [];
            $releaseStatuses[$id] = (string)($d['Freigabestatus'] ?? ($d['Rechte & Freigaben'] ?? 'Ungeklärt'));
            foreach (self::collectCsvIds((string)($d['Quellen-ID / Beleg'] ?? '')) as $rid) {
                $references[] = $rid;
            }
            if (isset($state['v7']['projectMeta'][$id]) && is_array($state['v7']['projectMeta'][$id])) {
                $meta = $state['v7']['projectMeta'][$id];
                $partial['projectMeta'][$id] = $meta;
                foreach (($meta['assetIds'] ?? []) as $mid) {
                    $mid = (string)$mid;
                    $desiredMediaIds[] = $mid;
                    $references[] = $mid;
                }
            }
        };

        if ($scopeType === 'question' || $scopeType === 'answer') {
            $addAnswer($scopeId);
            if ($label === '') {
                $label = "Antwort {$scopeId}";
            }
        } elseif ($scopeType === 'sequence' || $scopeType === 'core') {
            $mode = $scopeId !== '' ? $scopeId : (string)($state['v6']['mode'] ?? 'Core Discovery (40)');
            $coreIds = array_values(array_unique(array_merge(
                array_column(array_filter($catalog['questions'] ?? [], static fn($q) => ($q['priority'] ?? '') === 'P1'), 'id')
            )));
            // Also include any answered keys belonging to core or active visits plus all answers if explicit core/mode
            foreach (array_keys((array)($state['answers'] ?? [])) as $k) {
                $baseQ = explode('@', (string)$k)[0];
                if ($scopeType === 'sequence' || in_array($baseQ, $coreIds, true) || !empty($state['v6']['visits'][$mode][$k])) {
                    $addAnswer((string)$k);
                }
            }
            $partial['resumePosition'] = [
                'lastMissionKey' => (string)($state['v6']['lastMissionKey'] ?? ''),
                'mode' => $mode,
                'resumeState' => $state['v7']['resumeState'] ?? []
            ];
            if ($label === '') {
                $label = "Interview-Sequenz ({$mode})";
            }
        } elseif ($scopeType === 'group') {
            $qIds = [];
            foreach (array_merge($catalog['questions'] ?? [], $state['customQuestions'] ?? []) as $q) {
                if (($q['group'] ?? '') === $scopeId) {
                    $qIds[$q['id']] = true;
                }
            }
            foreach (array_keys((array)($state['answers'] ?? [])) as $k) {
                $base = explode('@', (string)$k)[0];
                if (isset($qIds[$base])) {
                    $addAnswer((string)$k);
                }
            }
            if ($label === '') {
                $label = "Themengruppe {$scopeId}";
            }
        } elseif ($scopeType === 'values_interests') {
            $partial['values'] = $state['v6']['values'] ?? [];
            $partial['valueNotes'] = (string)($state['v6']['valueNotes'] ?? '');
            $partial['interests'] = $state['v6']['interests'] ?? [];
            $stableIds[] = 'V6-VALUES';
            foreach ($partial['interests'] as $it) {
                if (!empty($it['id'])) {
                    $stableIds[] = (string)$it['id'];
                    $releaseStatuses[(string)$it['id']] = !empty($it['publicApproved']) ? 'Öffentlich freigegeben' : 'Intern / Privat';
                }
            }
            if ($label === '') {
                $label = 'Werte- & Interessenprofil';
            }
        } elseif ($scopeType === 'skills') {
            $skillQIds = [];
            foreach (array_merge($catalog['questions'] ?? [], $state['customQuestions'] ?? []) as $q) {
                if (($q['kind'] ?? '') === 'skill') {
                    $skillQIds[$q['id']] = true;
                }
            }
            foreach (array_keys((array)($state['answers'] ?? [])) as $k) {
                $base = explode('@', (string)$k)[0];
                if (isset($skillQIds[$base])) {
                    $addAnswer((string)$k);
                }
            }
            foreach (($state['v6']['skills'] ?? []) as $k => $v) {
                $partial['skills'][$k] = $v;
                $stableIds[] = $k;
            }
            if ($label === '') {
                $label = 'Kompetenzbereich';
            }
        } elseif ($scopeType === 'project' || $scopeType === 'project_wizard') {
            foreach (['Berufliche Projekte', 'Unabhängige Projekte'] as $regName) {
                foreach (($state['records'][$regName] ?? []) as $rec) {
                    if ((string)($rec['id'] ?? '') === $scopeId) {
                        $addProject($regName, $rec);
                    }
                }
            }
            foreach (($state['v7']['mediaAssets'] ?? []) as $a) {
                if ((string)($a['projectId'] ?? '') === $scopeId && !empty($a['id'])) {
                    $desiredMediaIds[] = (string)$a['id'];
                }
            }
            if ($label === '') {
                $label = "Projekt {$scopeId}";
            }
        } elseif ($scopeType === 'portfolio') {
            foreach (($state['v7']['portfolioCollections'] ?? []) as $col) {
                if ($scopeId === '' || (string)($col['id'] ?? '') === $scopeId) {
                    $partial['portfolioCollections'][] = $col;
                    if (!empty($col['id'])) {
                        $stableIds[] = (string)$col['id'];
                    }
                    foreach (($col['assetIds'] ?? []) as $mid) {
                        $desiredMediaIds[] = (string)$mid;
                        $references[] = (string)$mid;
                    }
                }
            }
            if ($scopeId === '' || $partial['portfolioCollections'] === []) {
                foreach (($state['v7']['mediaAssets'] ?? []) as $a) {
                    if ($scopeId === '' || (string)($a['collection'] ?? '') === $scopeId) {
                        $desiredMediaIds[] = (string)$a['id'];
                    }
                }
            }
            if ($label === '') {
                $label = $scopeId !== '' ? "Portfolio {$scopeId}" : 'Portfolio-Sammlungen';
            }
        } elseif ($scopeType === 'document') {
            $partial['documents'] = $state['v7']['documents'] ?? [];
            $partial['identity'] = $state['identity'] ?? null;
            $stableIds[] = 'V7-DOCUMENTS';
            $stableIds[] = 'V8-IDENTITY';
            if ($label === '') {
                $label = 'Dokumentenentwürfe & Identität';
            }
        } elseif ($scopeType === 'job') {
            foreach (($state['v5']['jobs'] ?? []) as $job) {
                if ($scopeId === '' || (string)($job['id'] ?? '') === $scopeId) {
                    $partial['jobs'][] = $job;
                    if (!empty($job['id'])) {
                        $stableIds[] = (string)$job['id'];
                    }
                    foreach (($job['criteria'] ?? []) as $crit) {
                        foreach (self::collectCsvIds((string)($crit['evidence'] ?? '')) as $rid) {
                            $references[] = $rid;
                        }
                    }
                }
            }
            if ($label === '') {
                $label = $scopeId !== '' ? "Stellenakte {$scopeId}" : 'Stellenakten';
            }
        } elseif ($scopeType === 'ai') {
            $partial['claims'] = $state['v5']['claims'] ?? [];
            $partial['excerpts'] = $state['v5']['excerpts'] ?? [];
            $partial['analyses'] = $state['v6']['analyses'] ?? [];
            foreach ($partial['claims'] as $c) {
                if (!empty($c['id'])) {
                    $stableIds[] = (string)$c['id'];
                    $releaseStatuses[(string)$c['id']] = !empty($c['publicApproved']) ? 'Öffentlich freigegeben' : (string)($c['status'] ?? 'Entwurf');
                }
                foreach (($c['refs'] ?? []) as $r) {
                    $references[] = (string)$r;
                }
            }
            foreach ($partial['excerpts'] as $ex) {
                if (!empty($ex['id'])) {
                    $stableIds[] = (string)$ex['id'];
                    $releaseStatuses[(string)$ex['id']] = implode(', ', $ex['scopes'] ?? []) ?: 'Nicht freigegeben';
                }
                if (!empty($ex['source'])) {
                    $references[] = (string)$ex['source'];
                }
            }
            foreach ($partial['analyses'] as $an) {
                if (!empty($an['id'])) {
                    $stableIds[] = (string)$an['id'];
                }
            }
            if ($label === '') {
                $label = 'KI-Auswertungen & Aussagen';
            }
        } elseif ($scopeType === 'area') {
            $area = $scopeId ?: 'discover';
            if ($area === 'discover') {
                foreach (array_keys((array)($state['answers'] ?? [])) as $k) {
                    $addAnswer((string)$k);
                }
                $partial['values'] = $state['v6']['values'] ?? [];
                $partial['valueNotes'] = (string)($state['v6']['valueNotes'] ?? '');
                $partial['interests'] = $state['v6']['interests'] ?? [];
                $partial['skills'] = $state['v6']['skills'] ?? [];
                $partial['resumePosition'] = [
                    'lastMissionKey' => (string)($state['v6']['lastMissionKey'] ?? ''),
                    'mode' => (string)($state['v6']['mode'] ?? 'Core Discovery (40)')
                ];
            } elseif ($area === 'collect') {
                foreach (['Berufliche Projekte', 'Unabhängige Projekte'] as $regName) {
                    foreach (($state['records'][$regName] ?? []) as $rec) {
                        $addProject($regName, $rec);
                    }
                }
                foreach (($state['v7']['mediaAssets'] ?? []) as $a) {
                    if (!empty($a['id'])) {
                        $desiredMediaIds[] = (string)$a['id'];
                    }
                }
            } elseif ($area === 'create') {
                $partial['documents'] = $state['v7']['documents'] ?? [];
                $partial['identity'] = $state['identity'] ?? null;
                $partial['portfolioCollections'] = $state['v7']['portfolioCollections'] ?? [];
                $partial['claims'] = $state['v5']['claims'] ?? [];
                $partial['excerpts'] = $state['v5']['excerpts'] ?? [];
                foreach ($partial['portfolioCollections'] as $col) {
                    foreach (($col['assetIds'] ?? []) as $mid) {
                        $desiredMediaIds[] = (string)$mid;
                    }
                }
            } elseif ($area === 'explore') {
                $partial['jobs'] = $state['v5']['jobs'] ?? [];
                if (isset($state['records']['Bewerbungen & Feedback'])) {
                    $partial['records']['Bewerbungen & Feedback'] = $state['records']['Bewerbungen & Feedback'];
                }
            }
            if ($label === '') {
                $label = "Arbeitsbereich {$area}";
            }
        }

        // Collect requested mediaAssets metadata & resolve missing dependencies
        $desiredMediaIds = array_values(array_unique(array_filter($desiredMediaIds)));
        $mediaAssetById = [];
        foreach (($state['v7']['mediaAssets'] ?? []) as $a) {
            if (!empty($a['id'])) {
                $mediaAssetById[(string)$a['id']] = $a;
            }
        }
        $missingDependencies = [];
        foreach ($desiredMediaIds as $mid) {
            if (isset($mediaAssetById[$mid])) {
                $partial['mediaAssets'][] = $mediaAssetById[$mid];
                $stableIds[] = $mid;
                $releaseStatuses[$mid] = (string)($mediaAssetById[$mid]['rights'] ?? 'Ungeklärt');
                if (!$includeMedia) {
                    $missingDependencies[] = ['id' => $mid, 'reason' => 'Medienbinärdatei wegen Ohne-Medien-Export nicht enthalten'];
                }
            } else {
                $missingDependencies[] = ['id' => $mid, 'reason' => 'Referenziertes Medium nicht im Medienbestand'];
            }
        }

        // Check cross-references missing from partial scope
        $stableSet = array_flip(array_unique($stableIds));
        foreach (array_values(array_unique($references)) as $rid) {
            if (!isset($stableSet[$rid])) {
                $missingDependencies[] = ['id' => $rid, 'reason' => 'Referenziertes Objekt liegt außerhalb dieses Teilbereichs'];
            }
        }

        foreach (['answers', 'jobs', 'claims', 'excerpts', 'analyses', 'interests', 'portfolioCollections', 'mediaAssets'] as $k) {
            $cnt = is_array($partial[$k]) ? count($partial[$k]) : 0;
            if ($cnt > 0) {
                $affectedRecords[$k] = $cnt;
            }
        }
        $recCount = 0;
        foreach ($partial['records'] as $rows) {
            $recCount += is_array($rows) ? count($rows) : 0;
        }
        if ($recCount > 0) {
            $affectedRecords['records'] = $recCount;
        }

        $manifest = [
            'format' => self::FORMAT,
            'archiveKind' => 'partial',
            'version' => 8,
            'exportType' => 'partial-scope',
            'backupScope' => [
                'scopeType' => $scopeType,
                'scopeId' => $scopeId,
                'label' => $label,
                'includeMedia' => $includeMedia,
                'containsUnsavedChanges' => false
            ],
            'schemaVersion' => CS8_SCHEMA_VERSION,
            'appRevision' => CS8_VERSION,
            'exportedAt' => gmdate('c'),
            'baseRevision' => $baseRevision,
            'affectedRecords' => $affectedRecords,
            'stableIds' => array_values(array_unique($stableIds)),
            'references' => array_values(array_unique($references)),
            'releaseStatus' => $releaseStatuses,
            'includedMedia' => [],
            'missingDependencies' => $missingDependencies,
            'checksums' => []
        ];

        return ['manifest' => $manifest, 'partial' => $partial];
    }

    public static function buildPartialZipFile(array $state, int $baseRevision, array $spec): string
    {
        $dataDir = Config::getDataDir();
        $tmpZip = $dataDir . '/tmp/export_partial_' . bin2hex(random_bytes(8)) . '.career';
        $extracted = self::extractScope($state, $baseRevision, $spec);
        $manifest = $extracted['manifest'];
        $partial = $extracted['partial'];
        $includeMedia = ($manifest['backupScope']['includeMedia'] ?? true) === true;

        $mediaIndex = Storage::readMediaIndex();
        $mediaDir = $dataDir . '/media';
        $filesToPack = [];
        $checksums = [];

        $addString = static function (string $name, string $content) use (&$filesToPack, &$checksums): void {
            $checksums[$name] = hash('sha256', $content);
            $filesToPack[] = ['name' => $name, 'type' => 'string', 'data' => $content];
        };
        $addFile = static function (string $name, string $path) use (&$filesToPack, &$checksums): bool {
            if (!is_file($path)) {
                return false;
            }
            $checksums[$name] = hash_file('sha256', $path) ?: '';
            $filesToPack[] = ['name' => $name, 'type' => 'file', 'path' => $path];
            return true;
        };

        $includedMedia = [];
        if ($includeMedia) {
            foreach (($partial['mediaAssets'] ?? []) as $asset) {
                $id = (string)($asset['id'] ?? '');
                if ($id === '' || !isset($mediaIndex[$id])) {
                    $manifest['missingDependencies'][] = ['id' => $id, 'reason' => 'Mediendatei auf Server nicht vorhanden'];
                    continue;
                }
                $rec = $mediaIndex[$id];
                $folder = $rec['kind'] === 'pdf' ? 'assets/documents' : ($rec['kind'] === 'video' ? 'assets/media' : 'assets/images');
                $origPath = "{$folder}/{$id}.{$rec['ext']}";
                $thumbPath = !empty($rec['thumbFile']) ? "assets/thumbnails/{$id}.webp" : '';
                $prevPath = !empty($rec['previewFile']) ? "assets/images/{$id}_preview.webp" : '';
                $hasOrig = !empty($rec['origFile']) && $addFile($origPath, $mediaDir . '/' . $rec['origFile']);
                $hasThumb = $thumbPath !== '' && $addFile($thumbPath, $mediaDir . '/' . $rec['thumbFile']);
                $hasPrev = $prevPath !== '' && $addFile($prevPath, $mediaDir . '/' . $rec['previewFile']);
                if (!$hasOrig) {
                    $manifest['missingDependencies'][] = ['id' => $id, 'reason' => 'Binärdatei im Medienordner fehlt'];
                    continue;
                }
                $includedMedia[] = [
                    'id' => $id,
                    'filename' => (string)($asset['filename'] ?? "{$id}.{$rec['ext']}"),
                    'mime' => $rec['mime'],
                    'kind' => $rec['kind'],
                    'hash' => $rec['hash'],
                    'origPath' => $origPath,
                    'thumbPath' => $hasThumb ? $thumbPath : '',
                    'previewPath' => $hasPrev ? $prevPath : ''
                ];
            }
        }

        $manifest['includedMedia'] = $includedMedia;
        $manifest['mediaIndex'] = $includedMedia;

        $partialJson = json_encode($partial, JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES) ?: '{}';
        $addString('partial.json', $partialJson);

        $manifest['checksums'] = $checksums;
        $manifestJson = json_encode($manifest, JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES) ?: '{}';
        array_unshift($filesToPack, ['name' => 'manifest.json', 'type' => 'string', 'data' => $manifestJson]);

        if (class_exists('ZipArchive')) {
            $zip = new ZipArchive();
            if ($zip->open($tmpZip, ZipArchive::CREATE | ZipArchive::OVERWRITE) !== true) {
                throw new RuntimeException('Teilarchiv-ZIP konnte nicht erstellt werden.');
            }
            foreach ($filesToPack as $item) {
                if ($item['type'] === 'string') {
                    $zip->addFromString($item['name'], $item['data']);
                } else {
                    $zip->addFile($item['path'], $item['name']);
                }
            }
            $zip->close();
        } else {
            Archive::writePurePhpStoreZip($tmpZip, $filesToPack);
        }

        return $tmpZip;
    }

    public static function buildPartialJsonDocument(array $state, int $baseRevision, array $spec): string
    {
        $spec['includeMedia'] = false;
        $extracted = self::extractScope($state, $baseRevision, $spec);
        $partial = $extracted['partial'];
        $partialJson = json_encode($partial, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES) ?: '{}';
        $manifest = $extracted['manifest'];
        $manifest['checksums'] = ['partial.json' => hash('sha256', $partialJson)];

        return json_encode([
            'format' => self::FORMAT,
            'archiveKind' => 'partial',
            'version' => 8,
            'manifest' => $manifest,
            'partial' => $partial
        ], JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES) ?: '{}';
    }
}
