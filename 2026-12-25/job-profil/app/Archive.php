<?php
declare(strict_types=1);

if (!defined('CS8_APP')) {
    http_response_code(403);
    exit('Forbidden');
}

final class Archive
{
    public const MAX_ENTRIES = 2000;
    public const MAX_TOTAL_UNCOMPRESSED = 500 * 1024 * 1024;    // 524.288.000 B
    public const MAX_SINGLE_FILE = 64 * 1024 * 1024;            //  67.108.864 B (konsistent mit Security.php)
    public const DEFAULT_SEGMENT_TARGET = 200 * 1024 * 1024;    // 209.715.200 B
    public const MAX_BROWSER_ENCRYPT_BYTES = 96 * 1024 * 1024;  // 100.663.296 B

    private static function appendStateJsonFiles(array $state, callable $addString): void
    {
        $state = json_decode(json_encode($state, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES) ?: '{}', true) ?: [];
        $asObj = static fn (mixed $v): mixed => (is_array($v) && count($v) === 0) ? new stdClass() : $v;
        $stateObj = Migration::forJson($state);

        $addString('workspace.json', json_encode($stateObj, JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES) ?: '{}');
        $addString('profile.json', json_encode([
            'appVersion' => 8,
            'identity' => $asObj($state['identity'] ?? []),
            'values' => $state['v6']['values'] ?? [],
            'valueNotes' => $state['v6']['valueNotes'] ?? '',
            'interests' => $state['v6']['interests'] ?? [],
            'profile' => $asObj($state['profile'] ?? []),
            'claims' => $state['v5']['claims'] ?? []
        ], JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE) ?: '{}');
        $addString('answers.json', json_encode($asObj($state['answers'] ?? []), JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE) ?: '{}');
        $addString('projects.json', json_encode([
            'beruflicheProjekte' => $state['records']['Berufliche Projekte'] ?? [],
            'unabhaengigeProjekte' => $state['records']['Unabhängige Projekte'] ?? [],
            'projektMeta' => $asObj($state['v7']['projectMeta'] ?? []),
            'projektBewertung' => $state['records']['Projektbewertung'] ?? []
        ], JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE) ?: '{}');
        $addString('competencies.json', json_encode([
            'skills' => $asObj($state['v6']['skills'] ?? []),
            'branches' => $asObj($state['v6']['branches'] ?? []),
            'links' => $asObj($state['v6']['links'] ?? []),
            'follow' => $asObj($state['v6']['follow'] ?? [])
        ], JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE) ?: '{}');
        $addString('portfolio.json', json_encode([
            'mediaAssets' => $state['v7']['mediaAssets'] ?? [],
            'collections' => $state['v7']['collections'] ?? [],
            'portfolioCollections' => $state['v7']['portfolioCollections'] ?? [],
            'documents' => $state['v7']['documents'] ?? []
        ], JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE) ?: '{}');
        $addString('applications.json', json_encode([
            'jobs' => $state['v5']['jobs'] ?? [],
            'activeJob' => $state['v5']['activeJob'] ?? '',
            'jobMeta' => $state['v5']['jobMeta'] ?? [],
            'tracker' => $state['records']['Bewerbungen & Feedback'] ?? []
        ], JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE) ?: '{}');
        $addString('history.json', json_encode([
            'history' => $state['v6']['history'] ?? [],
            'archivedHistoryCount' => (int)($state['v6']['archivedHistoryCount'] ?? 0),
            'checkpoints' => $state['v6']['checkpoints'] ?? [],
            'analyses' => $state['v6']['analyses'] ?? []
        ], JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE) ?: '{}');
        $addString('permissions.json', json_encode([
            'excerpts' => $state['v5']['excerpts'] ?? [],
            'rightsRegister' => $state['records']['Rechte & Freigaben'] ?? []
        ], JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE) ?: '{}');
    }

    /**
     * Exact preflight sizing, integrity, temp-disk and segment plan calculation before any archive build.
     */
    public static function preflightExport(array $state, ?int $segmentTargetBytes = null): array
    {
        $dataDir = Config::getDataDir();
        $mediaDir = $dataDir . '/media';
        $mediaIndex = Storage::readMediaIndex();
        $targetBytes = max(10 * 1024 * 1024, min(self::MAX_TOTAL_UNCOMPRESSED - 32 * 1024 * 1024, $segmentTargetBytes ?? self::DEFAULT_SEGMENT_TARGET));

        $stateJson = json_encode(Migration::forJson($state), JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES) ?: '{}';
        $stateBytes = strlen($stateJson);
        $jsonPackageBytes = $stateBytes * 2 + 16 * 1024; // workspace.json + modular JSON views + manifest overhead

        $histArchiveFiles = Storage::getHistoryArchiveFiles($dataDir);
        $historyArchiveBytes = 0;
        foreach ($histArchiveFiles as $hf) {
            $historyArchiveBytes += (int)@filesize($hf);
        }

        $baseTextBytes = $jsonPackageBytes + $historyArchiveBytes;
        $baseEntryCount = 10 + count($histArchiveFiles); // manifest + 9 json + history archives

        $mediaEntries = [];
        $missingMediaIds = [];
        $oversizeSingleIds = [];
        $mediaBytes = 0;
        $mediaFileEntryCount = 0;

        foreach (($state['v7']['mediaAssets'] ?? []) as $asset) {
            $id = (string)($asset['id'] ?? '');
            if ($id === '' || !isset($mediaIndex[$id])) {
                $missingMediaIds[] = $id !== '' ? $id : '(unbekannt)';
                continue;
            }
            $rec = $mediaIndex[$id];
            $itemBytes = 0;
            $itemZipEntries = 0;
            foreach ([['origFile', true], ['thumbFile', false], ['previewFile', false]] as [$field, $required]) {
                $fname = (string)($rec[$field] ?? '');
                if ($fname === '') {
                    if ($required) {
                        $missingMediaIds[] = $id;
                    }
                    continue;
                }
                $fpath = $mediaDir . '/' . $fname;
                if (!is_file($fpath)) {
                    $missingMediaIds[] = $id;
                    continue;
                }
                $sz = (int)filesize($fpath);
                if ($sz > self::MAX_SINGLE_FILE) {
                    $oversizeSingleIds[] = $id;
                }
                $itemBytes += $sz;
                $itemZipEntries++;
            }
            $mediaBytes += $itemBytes;
            $mediaFileEntryCount += $itemZipEntries;
            $mediaEntries[] = [
                'id' => $id,
                'bytes' => $itemBytes,
                'zipEntries' => $itemZipEntries
            ];
        }

        $missingMediaIds = array_values(array_unique($missingMediaIds));
        $oversizeSingleIds = array_values(array_unique($oversizeSingleIds));

        $estimatedUncompressedBytes = $baseTextBytes + $mediaBytes;
        $totalEntryCount = $baseEntryCount + $mediaFileEntryCount;

        $freeDiskRaw = @disk_free_space($dataDir);
        $freeDiskBytes = (is_float($freeDiskRaw) || is_int($freeDiskRaw)) ? (int)$freeDiskRaw : null;

        $withinSingleSize = $estimatedUncompressedBytes <= self::MAX_TOTAL_UNCOMPRESSED;
        $withinEntryCount = $totalEntryCount <= self::MAX_ENTRIES;
        $noMissingMedia = count($missingMediaIds) === 0;
        $noOversizeFiles = count($oversizeSingleIds) === 0;

        $singleTempNeeded = $withinSingleSize ? ($estimatedUncompressedBytes + 16 * 1024 * 1024) : ($targetBytes + 16 * 1024 * 1024);
        $enoughDiskSingle = $freeDiskBytes === null || $freeDiskBytes >= ($estimatedUncompressedBytes + 16 * 1024 * 1024);
        $enoughDiskSegment = $freeDiskBytes === null || $freeDiskBytes >= ($targetBytes + 16 * 1024 * 1024);

        $singleArchiveRestorable = $withinSingleSize && $withinEntryCount && $noMissingMedia && $noOversizeFiles && $enoughDiskSingle;
        $browserEncryptSupported = $singleArchiveRestorable && $estimatedUncompressedBytes <= self::MAX_BROWSER_ENCRYPT_BYTES;

        // Build deterministic segment plan (Part 1 carries full state + history; Parts 1..N distribute media cleanly)
        $segments = [];
        $curIds = [];
        $curBytes = $baseTextBytes;
        $curEntries = $baseEntryCount;
        $partIndex = 1;

        foreach ($mediaEntries as $m) {
            $wouldBytes = $curBytes + $m['bytes'];
            $wouldEntries = $curEntries + $m['zipEntries'];
            if (count($curIds) > 0 && ($wouldBytes > $targetBytes || $wouldEntries > (self::MAX_ENTRIES - 50))) {
                $segments[] = [
                    'partIndex' => $partIndex++,
                    'includesState' => ($partIndex - 1) === 1,
                    'estimatedBytes' => $curBytes,
                    'entryCount' => $curEntries,
                    'mediaCount' => count($curIds),
                    'mediaIds' => $curIds
                ];
                $curIds = [];
                $curBytes = 32 * 1024; // manifest overhead for media continuation part
                $curEntries = 1;
            }
            $curIds[] = $m['id'];
            $curBytes += $m['bytes'];
            $curEntries += $m['zipEntries'];
        }
        $segments[] = [
            'partIndex' => $partIndex,
            'includesState' => $partIndex === 1,
            'estimatedBytes' => $curBytes,
            'entryCount' => $curEntries,
            'mediaCount' => count($curIds),
            'mediaIds' => $curIds
        ];

        $totalParts = count($segments);
        foreach ($segments as &$seg) {
            $seg['totalParts'] = $totalParts;
        }
        unset($seg);

        $blockingReasons = [];
        if (!$noMissingMedia) {
            $blockingReasons[] = 'Fehlende Mediendateien: ' . implode(', ', $missingMediaIds);
        }
        if (!$noOversizeFiles) {
            $blockingReasons[] = 'Einzeldatei überschreitet 64 MiB Sicherheitslimit: ' . implode(', ', $oversizeSingleIds);
        }
        if (!$withinSingleSize) {
            $blockingReasons[] = sprintf(
                'Geschätzter Gesamtbestand (%s) überschreitet das Einzelarchiv-Limit (%s). Bitte segmentiertes Gesamtbackup (%d Teile) oder Nur-Text-JSON verwenden.',
                self::fmtBytes($estimatedUncompressedBytes),
                self::fmtBytes(self::MAX_TOTAL_UNCOMPRESSED),
                $totalParts
            );
        }
        if (!$withinEntryCount) {
            $blockingReasons[] = "Archiveinträge ({$totalEntryCount}) überschreiten Limit (" . self::MAX_ENTRIES . ') — segmentiertes Backup nutzen.';
        }
        if (!$enoughDiskSingle && $freeDiskBytes !== null) {
            $blockingReasons[] = 'Zu wenig freier Serverspeicher für ein monolithisches Einzelarchiv (' . self::fmtBytes($freeDiskBytes) . ' frei).';
        }

        return [
            'ok' => $noMissingMedia && $noOversizeFiles && $enoughDiskSegment,
            'singleArchiveRestorable' => $singleArchiveRestorable,
            'segmentedRequired' => !$withinSingleSize || !$withinEntryCount,
            'segmentedRestorable' => $noMissingMedia && $noOversizeFiles && $enoughDiskSegment && $baseTextBytes <= self::MAX_TOTAL_UNCOMPRESSED,
            'browserEncryptSupported' => $browserEncryptSupported,
            'limits' => [
                'maxSingleFileBytes' => self::MAX_SINGLE_FILE,
                'maxTotalUncompressedBytes' => self::MAX_TOTAL_UNCOMPRESSED,
                'maxEntries' => self::MAX_ENTRIES,
                'recommendedSegmentBytes' => $targetBytes,
                'maxBrowserEncryptBytes' => self::MAX_BROWSER_ENCRYPT_BYTES
            ],
            'sizes' => [
                'stateBytes' => $stateBytes,
                'jsonPackageBytes' => $jsonPackageBytes,
                'historyArchiveBytes' => $historyArchiveBytes,
                'mediaBytes' => $mediaBytes,
                'estimatedUncompressedBytes' => $estimatedUncompressedBytes,
                'requiredTempBytes' => $singleTempNeeded,
                'freeDiskBytes' => $freeDiskBytes
            ],
            'counts' => [
                'answers' => count((array)($state['answers'] ?? [])),
                'hotHistory' => count($state['v6']['history'] ?? []),
                'archivedHistory' => (int)($state['v6']['archivedHistoryCount'] ?? 0),
                'media' => count($mediaEntries),
                'zipEntries' => $totalEntryCount
            ],
            'missingMediaIds' => $missingMediaIds,
            'oversizeSingleIds' => $oversizeSingleIds,
            'blockingReasons' => $blockingReasons,
            'segmentPlan' => [
                'totalParts' => $totalParts,
                'targetSegmentBytes' => $targetBytes,
                'segments' => $segments
            ]
        ];
    }

    private static function fmtBytes(int $bytes): string
    {
        if ($bytes < 1024) return $bytes . ' B';
        if ($bytes < 1024 * 1024) return number_format($bytes / 1024, 1, ',', '.') . ' KiB';
        return number_format($bytes / (1024 * 1024), 1, ',', '.') . ' MiB';
    }

    public static function createSegmentPlan(array $state, int $baseRevision, ?int $segmentTargetBytes = null): array
    {
        Storage::cleanupStaleTmp();
        $preflight = self::preflightExport($state, $segmentTargetBytes);
        if (!$preflight['segmentedRestorable']) {
            throw new RuntimeException(implode(' ', $preflight['blockingReasons']) ?: 'Segmentiertes Backup derzeit nicht möglich.');
        }

        $setId = 'seg_' . bin2hex(random_bytes(8));
        $plan = [
            'setId' => $setId,
            'baseRevision' => $baseRevision,
            'createdAt' => gmdate('c'),
            'totalParts' => $preflight['segmentPlan']['totalParts'],
            'targetSegmentBytes' => $preflight['segmentPlan']['targetSegmentBytes'],
            'allMediaIds' => array_map(static fn($a) => (string)($a['id'] ?? ''), $state['v7']['mediaAssets'] ?? []),
            'segments' => $preflight['segmentPlan']['segments']
        ];

        $path = Config::getDataDir() . "/tmp/plan_{$setId}.json";
        file_put_contents($path, json_encode($plan, JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES), LOCK_EX);
        return $plan;
    }

    private static function packMediaIdsIntoZip(array $state, array $allowedIds, array $mediaIndex, string $mediaDir, callable $addFile): array
    {
        $allowedSet = array_flip($allowedIds);
        $mediaMeta = [];
        foreach (($state['v7']['mediaAssets'] ?? []) as $asset) {
            $id = (string)($asset['id'] ?? '');
            if ($id === '' || !isset($allowedSet[$id])) {
                continue;
            }
            if (!isset($mediaIndex[$id])) {
                throw new RuntimeException('Vollständiges Backup nicht möglich: Medienreferenz fehlt (' . $id . ').');
            }
            $rec = $mediaIndex[$id];
            $folder = $rec['kind'] === 'pdf' ? 'assets/documents' : ($rec['kind'] === 'video' ? 'assets/media' : 'assets/images');
            $origPath = "{$folder}/{$id}.{$rec['ext']}";
            $thumbPath = !empty($rec['thumbFile']) ? "assets/thumbnails/{$id}.webp" : '';
            $prevPath = !empty($rec['previewFile']) ? "assets/images/{$id}_preview.webp" : '';

            $hasOrig = !empty($rec['origFile']) && $addFile($origPath, $mediaDir . '/' . $rec['origFile']);
            $hasThumb = $thumbPath !== '' && $addFile($thumbPath, $mediaDir . '/' . $rec['thumbFile']);
            $hasPrev = $prevPath !== '' && $addFile($prevPath, $mediaDir . '/' . $rec['previewFile']);
            if (!$hasOrig || ($thumbPath !== '' && !$hasThumb) || ($prevPath !== '' && !$hasPrev)) {
                throw new RuntimeException('Vollständiges Backup nicht möglich: Mediendatei fehlt (' . $id . ').');
            }

            $mediaMeta[] = [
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
        return $mediaMeta;
    }

    private static function finalizeZipOnDisk(string $tmpZip, array $filesToPack): void
    {
        if (class_exists('ZipArchive')) {
            $zip = new ZipArchive();
            if ($zip->open($tmpZip, ZipArchive::CREATE | ZipArchive::OVERWRITE) !== true) {
                throw new RuntimeException('ZIP-Archiv konnte nicht erstellt werden.');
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
            self::writePurePhpStoreZip($tmpZip, $filesToPack);
        }
    }

    // Builds a portable .career ZIP file directly on disk (fails closed BEFORE writing if >500 MB single limit or disk short).
    public static function buildCareerZipFile(array $state): string
    {
        $preflight = self::preflightExport($state);
        if (!$preflight['singleArchiveRestorable']) {
            $msg = implode(' ', $preflight['blockingReasons']) ?: 'Einzelarchiv überschreitet unterstützte Betriebs-/Importgrenzen.';
            $code = ($preflight['segmentedRequired'] ?? false) ? 422 : 409;
            if (($preflight['sizes']['freeDiskBytes'] ?? PHP_INT_MAX) < $preflight['sizes']['requiredTempBytes']) {
                $code = 507;
            }
            throw new RuntimeException($msg, $code);
        }

        $dataDir = Config::getDataDir();
        $tmpZip = $dataDir . '/tmp/export_' . bin2hex(random_bytes(8)) . '.career';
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

        self::appendStateJsonFiles($state, $addString);

        // Include rotated history archives so full backups are 100% lossless
        foreach (Storage::getHistoryArchiveFiles($dataDir) as $hf) {
            $addFile('history_archive/' . basename($hf), $hf);
        }

        $allMediaIds = array_map(static fn($a) => (string)($a['id'] ?? ''), $state['v7']['mediaAssets'] ?? []);
        $mediaMeta = self::packMediaIdsIntoZip($state, $allMediaIds, $mediaIndex, $mediaDir, $addFile);

        $manifestJson = json_encode([
            'format' => 'career-studio-v8-archive',
            'archiveKind' => 'full',
            'version' => 8,
            'schemaVersion' => CS8_SCHEMA_VERSION,
            'appRevision' => CS8_VERSION,
            'created' => gmdate('c'),
            'includesMedia' => count($mediaMeta) > 0,
            'mediaCount' => count($mediaMeta),
            'answerCount' => count((array)($state['answers'] ?? [])),
            'mediaIndex' => $mediaMeta,
            'checksums' => $checksums
        ], JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES) ?: '{}';

        array_unshift($filesToPack, ['name' => 'manifest.json', 'type' => 'string', 'data' => $manifestJson]);
        self::finalizeZipOnDisk($tmpZip, $filesToPack);
        return $tmpZip;
    }

    public static function buildSegmentZipFile(string $setId, int $partIndex, array $curState, int $curRevision): string
    {
        if (!preg_match('/^seg_[a-f0-9]{16}$/', $setId)) {
            throw new InvalidArgumentException('Ungültige Segment-Plan-ID.');
        }
        $dataDir = Config::getDataDir();
        $planPath = "{$dataDir}/tmp/plan_{$setId}.json";
        if (!is_file($planPath)) {
            throw new RuntimeException('Segment-Exportplan abgelaufen oder nicht gefunden.');
        }
        $plan = json_decode((string)file_get_contents($planPath), true);
        if (!is_array($plan) || (int)($plan['baseRevision'] ?? 0) !== $curRevision) {
            throw new RuntimeException('Arbeitsstand wurde seit Planerstellung geändert. Bitte Segment-Plan neu erzeugen.');
        }

        $segments = $plan['segments'] ?? [];
        $seg = null;
        foreach ($segments as $candidate) {
            if ((int)($candidate['partIndex'] ?? 0) === $partIndex) {
                $seg = $candidate;
                break;
            }
        }
        if ($seg === null) {
            throw new InvalidArgumentException("Unbekanntes Archivsegment {$partIndex}.");
        }

        $tmpZip = "{$dataDir}/tmp/export_{$setId}_p{$partIndex}_" . bin2hex(random_bytes(4)) . '.career';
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

        if (!empty($seg['includesState'])) {
            self::appendStateJsonFiles($curState, $addString);
            foreach (Storage::getHistoryArchiveFiles($dataDir) as $hf) {
                $addFile('history_archive/' . basename($hf), $hf);
            }
        }

        $mediaMeta = self::packMediaIdsIntoZip($curState, $seg['mediaIds'] ?? [], $mediaIndex, $mediaDir, $addFile);

        $manifestJson = json_encode([
            'format' => 'career-studio-v8-archive',
            'archiveKind' => 'segmented-full',
            'version' => 8,
            'schemaVersion' => CS8_SCHEMA_VERSION,
            'appRevision' => CS8_VERSION,
            'created' => gmdate('c'),
            'segment' => [
                'setId' => $setId,
                'partIndex' => $partIndex,
                'totalParts' => (int)$plan['totalParts'],
                'baseRevision' => $curRevision,
                'includesState' => !empty($seg['includesState']),
                'allMediaCount' => count($plan['allMediaIds'] ?? [])
            ],
            'includesMedia' => count($mediaMeta) > 0,
            'mediaCount' => count($mediaMeta),
            'mediaIndex' => $mediaMeta,
            'checksums' => $checksums
        ], JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES) ?: '{}';

        array_unshift($filesToPack, ['name' => 'manifest.json', 'type' => 'string', 'data' => $manifestJson]);
        self::finalizeZipOnDisk($tmpZip, $filesToPack);
        return $tmpZip;
    }

    // Pure-PHP STORE PKZIP writer fallback if ext-zip is missing
    public static function writePurePhpStoreZip(string $destPath, array $items): void
    {
        $fp = fopen($destPath, 'wb');
        if ($fp === false) {
            throw new RuntimeException('ZIP-Ausgabedatei konnte nicht geöffnet werden.');
        }
        $central = '';
        $offset = 0;
        try {
            foreach ($items as $item) {
                $name = $item['name'];
                $nameLen = strlen($name);
                if ($item['type'] === 'string') {
                    $data = $item['data'];
                    $size = strlen($data);
                    $crc = crc32($data);
                } else {
                    $size = (int)filesize($item['path']);
                    $ctx = hash_init('crc32b');
                    hash_update_file($ctx, $item['path']);
                    $crcHex = hash_final($ctx);
                    $crc = (int)hexdec($crcHex);
                    $data = null;
                }

                $lfh = pack('VvvvvvVVVvv', 0x04034b50, 20, 0x0800, 0, 0, 0, $crc, $size, $size, $nameLen, 0) . $name;
                fwrite($fp, $lfh);
                if ($data !== null) {
                    fwrite($fp, $data);
                } else {
                    $in = fopen($item['path'], 'rb');
                    if ($in) {
                        stream_copy_to_stream($in, $fp);
                        fclose($in);
                    }
                }

                $cdh = pack('VvvvvvvVVVvvvvvVV', 0x02014b50, 20, 20, 0x0800, 0, 0, 0, $crc, $size, $size, $nameLen, 0, 0, 0, 0, 0, $offset) . $name;
                $central .= $cdh;
                $offset += strlen($lfh) + $size;
            }
            $centralSize = strlen($central);
            fwrite($fp, $central);
            $eocd = pack('VvvvvVVv', 0x06054b50, 0, 0, count($items), count($items), $centralSize, $offset, 0);
            fwrite($fp, $eocd);
        } finally {
            fclose($fp);
        }
    }

    // Stages an uploaded .career ZIP (full, segmented-full, or partial) or .json into dataDir/tmp/
    public static function stageImportFile(string $tmpFilePath, string $filename): array
    {
        Storage::cleanupStaleTmp();
        $dataDir = Config::getDataDir();
        $catalog = cs8_load_catalog();
        $stageId = 'stg_' . bin2hex(random_bytes(8));
        $stageDir = $dataDir . '/tmp/' . $stageId;
        mkdir($stageDir, 0750, true);

        try {
            $head = (string)file_get_contents($tmpFilePath, false, null, 0, 4);
            $isZip = str_starts_with($head, "PK\x03\x04") || str_ends_with(strtolower($filename), '.career') || str_ends_with(strtolower($filename), '.zip');

            if (!$isZip) {
                $raw = file_get_contents($tmpFilePath);
                if (!is_string($raw)) {
                    throw new RuntimeException('Importdatei konnte nicht gelesen werden.');
                }
                $decoded = json_decode($raw, true);
                if (!is_array($decoded)) {
                    throw new RuntimeException('Ungültige JSON-Datei.');
                }

                // Partial JSON Archive?
                if (($decoded['format'] ?? '') === PartialArchive::FORMAT && ($decoded['archiveKind'] ?? '') === 'partial') {
                    if (!Security::safeKeys($decoded)) {
                        throw new RuntimeException('Unsichere Schlüssel in Teilarchiv abgelehnt.');
                    }
                    $manifest = is_array($decoded['manifest'] ?? null) ? $decoded['manifest'] : [];
                    $partial = is_array($decoded['partial'] ?? null) ? $decoded['partial'] : [];
                    $snapshot = Storage::readState();
                    $analysis = SelectiveRestore::analyze($snapshot['state'], $snapshot['revision'], $partial, $manifest, []);
                    file_put_contents($stageDir . '/partial.json', json_encode($partial, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES));
                    file_put_contents($stageDir . '/manifest.json', json_encode($manifest, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES));
                    file_put_contents($stageDir . '/meta.json', json_encode([
                        'stageKind' => 'partial',
                        'hasMedia' => false,
                        'mediaMap' => [],
                        'expectedRevision' => $snapshot['revision']
                    ]));
                    return [
                        'stageKind' => 'partial',
                        'stageId' => $stageId,
                        'manifest' => $manifest,
                        'analysis' => $analysis,
                        'warnings' => [],
                        'mediaCount' => 0
                    ];
                }

                // Full JSON Backup
                $migrated = Migration::migrateToV8($decoded, $catalog);
                file_put_contents($stageDir . '/state.json', json_encode($migrated, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES));
                $snapshot = Storage::readState();
                file_put_contents($stageDir . '/meta.json', json_encode(['stageKind' => 'full', 'hasMedia' => false, 'mediaMap' => [], 'expectedRevision' => $snapshot['revision']]));
                $current = $snapshot['state'];
                return [
                    'stageKind' => 'full',
                    'stageId' => $stageId,
                    'diff' => Migration::diffStates($current, $migrated),
                    'warnings' => Migration::validateV8($migrated, $catalog)['warnings'],
                    'mediaCount' => 0
                ];
            }

            if (!class_exists('ZipArchive')) {
                throw new RuntimeException('ZIP-Erweiterung auf diesem Server nicht aktiviert – bitte JSON-Import verwenden.');
            }
            $zip = new ZipArchive();
            if ($zip->open($tmpFilePath) !== true) {
                throw new RuntimeException('Beschädigtes .career ZIP-Archiv.');
            }

            if ($zip->numFiles > self::MAX_ENTRIES || $zip->numFiles === 0) {
                $zip->close();
                throw new RuntimeException('Archiv enthält unzulässig viele oder keine Einträge.');
            }

            // Header-precheck + strict path validation
            $declaredTotal = 0;
            for ($i = 0; $i < $zip->numFiles; $i++) {
                $stat = $zip->statIndex($i);
                if (!$stat) {
                    continue;
                }
                $name = (string)$stat['name'];
                if (!Security::isSafeArchivePath($name)) {
                    $zip->close();
                    throw new RuntimeException("Unsicherer Archivpfad abgelehnt: {$name}");
                }
                $uSize = (int)$stat['size'];
                if ($uSize > self::MAX_SINGLE_FILE) {
                    $zip->close();
                    throw new RuntimeException("Einzeldatei im Archiv überschreitet Limit (64 MiB): {$name}");
                }
                $declaredTotal += $uSize;
                if ($declaredTotal > self::MAX_TOTAL_UNCOMPRESSED) {
                    $zip->close();
                    throw new RuntimeException('Entpackte Archivgröße überschreitet 500 MB Sicherheitslimit.');
                }
            }

            $manifestRaw = $zip->getFromName('manifest.json');
            if (!is_string($manifestRaw)) {
                $zip->close();
                throw new RuntimeException('Archiv enthält kein gültiges manifest.json.');
            }
            $manifest = json_decode($manifestRaw, true);
            $fmt = (string)($manifest['format'] ?? '');
            if (!is_array($manifest) || !in_array($fmt, ['career-studio-v7-archive', 'career-studio-v8-archive', PartialArchive::FORMAT], true)) {
                $zip->close();
                throw new RuntimeException('Unbekanntes Archivformat.');
            }

            // Verify actual streamed uncompressed bytes & SHA-256 checksums for every file (anti-ZIP-bomb independent of header)
            $actualTotalStreamBytes = 0;
            foreach (($manifest['checksums'] ?? []) as $entryName => $expectedHash) {
                if (!Security::isSafeArchivePath((string)$entryName)) {
                    $zip->close();
                    throw new RuntimeException('Unsicherer Pfad im Manifest.');
                }
                $stream = $zip->getStream((string)$entryName);
                if ($stream === false) {
                    $zip->close();
                    throw new RuntimeException("Fehlender Archiveintrag: {$entryName}");
                }
                $ctx = hash_init('sha256');
                $entryBytes = 0;
                while (!feof($stream)) {
                    $buf = fread($stream, 65536);
                    if ($buf !== false && $buf !== '') {
                        $len = strlen($buf);
                        $entryBytes += $len;
                        $actualTotalStreamBytes += $len;
                        if ($entryBytes > self::MAX_SINGLE_FILE || $actualTotalStreamBytes > self::MAX_TOTAL_UNCOMPRESSED) {
                            fclose($stream);
                            $zip->close();
                            throw new RuntimeException('Tatsächliche entpackte Archivgröße überschreitet Sicherheitslimit (ZIP-Bomb-Schutz).');
                        }
                        hash_update($ctx, $buf);
                    }
                }
                fclose($stream);
                $actual = hash_final($ctx);
                if (is_string($expectedHash) && $expectedHash !== '' && !hash_equals($expectedHash, $actual)) {
                    $zip->close();
                    throw new RuntimeException("Prüfsummenfehler bei {$entryName}. Archiv beschädigt.");
                }
            }

            // Helper to extract media files into target directory
            $extractMediaList = static function (ZipArchive $z, array $mediaIndexList, string $outDir, array &$warnings): array {
                if (!is_dir($outDir)) {
                    mkdir($outDir, 0750, true);
                }
                $staged = [];
                foreach ($mediaIndexList as $item) {
                    $id = Security::sanitizeId((string)($item['id'] ?? ''));
                    if ($id === null) {
                        continue;
                    }
                    $extractVariant = static function (string $zipRel, string $suffix, string $fallbackExt) use ($z, $outDir, $id): string {
                        if ($zipRel === '' || !Security::isSafeArchivePath($zipRel)) {
                            return '';
                        }
                        $in = $z->getStream($zipRel);
                        if (!$in) {
                            return '';
                        }
                        $dest = "{$outDir}/{$id}_{$suffix}.{$fallbackExt}";
                        $out = fopen($dest, 'wb');
                        $written = 0;
                        if ($out) {
                            while (!feof($in)) {
                                $chunk = fread($in, 65536);
                                if ($chunk === false || $chunk === '') {
                                    break;
                                }
                                $written += strlen($chunk);
                                if ($written > self::MAX_SINGLE_FILE) {
                                    fclose($out);
                                    fclose($in);
                                    @unlink($dest);
                                    throw new RuntimeException("Mediendatei {$id} überschreitet 64 MiB Limit beim Entpacken.");
                                }
                                fwrite($out, $chunk);
                            }
                            fclose($out);
                        }
                        fclose($in);
                        return is_file($dest) ? $dest : '';
                    };

                    $origPath = $extractVariant((string)($item['origPath'] ?? ''), 'orig', pathinfo((string)($item['filename'] ?? 'file.png'), PATHINFO_EXTENSION) ?: 'png');
                    if ($origPath === '') {
                        $warnings[] = "Mediendatei für {$id} fehlte im Archiv.";
                        continue;
                    }
                    $val = Security::validateAndNormalizeMedia($origPath, (string)($item['filename'] ?? 'file.png'));
                    $thumbMime = 'image/webp';
                    $thumbPath = $extractVariant((string)($item['thumbPath'] ?? ''), 'thumb', 'webp');
                    if ($thumbPath !== '') {
                        $check = Security::validateAndNormalizeMedia($thumbPath, 'thumb.webp');
                        if ($check['kind'] !== 'image') throw new RuntimeException('Ungültige Thumbnail-Datei.');
                        $thumbMime = $check['mime'];
                    }
                    $prevMime = 'image/webp';
                    $prevPath = $extractVariant((string)($item['previewPath'] ?? ''), 'prev', 'webp');
                    if ($prevPath !== '') {
                        $check = Security::validateAndNormalizeMedia($prevPath, 'preview.webp');
                        if ($check['kind'] !== 'image') throw new RuntimeException('Ungültige Vorschau-Datei.');
                        $prevMime = $check['mime'];
                    }

                    $staged[$id] = [
                        'mime' => $val['mime'],
                        'kind' => $val['kind'],
                        'ext' => $val['ext'],
                        'size' => $val['size'],
                        'hash' => hash_file('sha256', $origPath) ?: '',
                        'origTmp' => $origPath,
                        'thumbTmp' => $thumbPath,
                        'thumbMime' => $thumbMime,
                        'prevTmp' => $prevPath,
                        'previewMime' => $prevMime
                    ];
                }
                return $staged;
            };

            // Case 1: Partial Archive ZIP (R07-R13, R24)
            if ($fmt === PartialArchive::FORMAT || ($manifest['archiveKind'] ?? '') === 'partial') {
                $partialRaw = $zip->getFromName('partial.json');
                if (!is_string($partialRaw)) {
                    $zip->close();
                    throw new RuntimeException('Teilarchiv enthält kein partial.json.');
                }
                $partial = json_decode($partialRaw, true);
                if (!is_array($partial) || !Security::safeKeys($partial)) {
                    $zip->close();
                    throw new RuntimeException('partial.json im Teilarchiv ist ungültig.');
                }
                $warnings = [];
                $stagedMedia = $extractMediaList($zip, $manifest['includedMedia'] ?? ($manifest['mediaIndex'] ?? []), $stageDir . '/media', $warnings);
                $zip->close();

                $snapshot = Storage::readState();
                $analysis = SelectiveRestore::analyze($snapshot['state'], $snapshot['revision'], $partial, $manifest, $stagedMedia);
                file_put_contents($stageDir . '/partial.json', json_encode($partial, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES));
                file_put_contents($stageDir . '/manifest.json', json_encode($manifest, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES));
                file_put_contents($stageDir . '/meta.json', json_encode([
                    'stageKind' => 'partial',
                    'hasMedia' => count($stagedMedia) > 0,
                    'mediaMap' => $stagedMedia,
                    'expectedRevision' => $snapshot['revision']
                ]));

                return [
                    'stageKind' => 'partial',
                    'stageId' => $stageId,
                    'manifest' => $manifest,
                    'analysis' => $analysis,
                    'warnings' => $warnings,
                    'mediaCount' => count($stagedMedia)
                ];
            }

            // Case 2: Segmented-Full Backup Set (Part k of N)
            if (($manifest['archiveKind'] ?? '') === 'segmented-full') {
                $segInfo = $manifest['segment'] ?? [];
                $setId = (string)($segInfo['setId'] ?? '');
                $partIdx = (int)($segInfo['partIndex'] ?? 0);
                $totalParts = (int)($segInfo['totalParts'] ?? 0);
                if (!preg_match('/^seg_[a-f0-9]{16}$/', $setId) || $partIdx < 1 || $totalParts < 1 || $partIdx > $totalParts) {
                    $zip->close();
                    throw new RuntimeException('Ungültige Segment-Metadaten im Archiv.');
                }

                // Switch temporary dir from single-part stageDir to deterministic stgset_<setId>
                self::removeDirectory($stageDir);
                $setStageId = 'stgset_' . substr($setId, 4);
                $setDir = $dataDir . '/tmp/' . $setStageId;
                if (!is_dir($setDir)) {
                    mkdir($setDir, 0750, true);
                }

                $metaPath = $setDir . '/meta.json';
                $snapshot = Storage::readState();
                $meta = is_file($metaPath)
                    ? (json_decode((string)file_get_contents($metaPath), true) ?: [])
                    : [
                        'stageKind' => 'segmented-full',
                        'setId' => $setId,
                        'totalParts' => $totalParts,
                        'receivedParts' => [],
                        'hasState' => false,
                        'hasMedia' => true,
                        'mediaMap' => [],
                        'historyArchives' => [],
                        'warnings' => [],
                        'expectedRevision' => $snapshot['revision']
                    ];

                if ((int)$meta['totalParts'] !== $totalParts) {
                    $zip->close();
                    throw new RuntimeException('Segment-Teil gehört zu einer anderen Teile-Anzahl.');
                }

                $warnings = $meta['warnings'] ?? [];
                if (!empty($segInfo['includesState'])) {
                    $wsRaw = $zip->getFromName('workspace.json');
                    if (!is_string($wsRaw)) {
                        $zip->close();
                        throw new RuntimeException('Segment 1 enthält kein workspace.json.');
                    }
                    $decodedState = json_decode($wsRaw, true);
                    if (!is_array($decodedState)) {
                        $zip->close();
                        throw new RuntimeException('workspace.json im Segment 1 ungültig.');
                    }
                    $migrated = Migration::migrateToV8($decodedState, $catalog);
                    $warnings = array_values(array_unique(array_merge($warnings, Migration::validateV8($migrated, $catalog)['warnings'])));
                    file_put_contents($setDir . '/state.json', json_encode($migrated, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES));
                    $meta['hasState'] = true;

                    for ($i = 0; $i < $zip->numFiles; $i++) {
                        $en = (string)($zip->getNameIndex($i) ?: '');
                        if (str_starts_with($en, 'history_archive/') && str_ends_with($en, '.json')) {
                            $hContent = $zip->getFromIndex($i);
                            if (is_string($hContent)) {
                                $meta['historyArchives'][basename($en)] = $hContent;
                            }
                        }
                    }
                }

                $newMedia = $extractMediaList($zip, $manifest['mediaIndex'] ?? [], $setDir . '/media', $warnings);
                $zip->close();

                $meta['mediaMap'] = array_replace($meta['mediaMap'] ?? [], $newMedia);
                $meta['receivedParts'] = array_values(array_unique(array_merge($meta['receivedParts'] ?? [], [$partIdx])));
                sort($meta['receivedParts']);
                $missingParts = [];
                for ($p = 1; $p <= $totalParts; $p++) {
                    if (!in_array($p, $meta['receivedParts'], true)) {
                        $missingParts[] = $p;
                    }
                }
                $meta['warnings'] = $warnings;
                $meta['readyToCommit'] = ($meta['hasState'] === true) && count($missingParts) === 0;
                file_put_contents($metaPath, json_encode($meta, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES));

                $diff = null;
                if ($meta['hasState'] && is_file($setDir . '/state.json')) {
                    $stData = json_decode((string)file_get_contents($setDir . '/state.json'), true);
                    if (is_array($stData)) {
                        $diff = Migration::diffStates($snapshot['state'], $stData);
                    }
                }

                return [
                    'stageKind' => 'segmented-full',
                    'stageId' => $setStageId,
                    'setId' => $setId,
                    'partIndex' => $partIdx,
                    'totalParts' => $totalParts,
                    'receivedParts' => $meta['receivedParts'],
                    'missingParts' => $missingParts,
                    'readyToCommit' => $meta['readyToCommit'],
                    'diff' => $diff,
                    'warnings' => $warnings,
                    'mediaCount' => count($meta['mediaMap'])
                ];
            }

            // Case 3: Standard Full .career Archive
            $workspaceRaw = $zip->getFromName('workspace.json');
            if (!is_string($workspaceRaw)) {
                $zip->close();
                throw new RuntimeException('Archiv enthält kein gültiges workspace.json.');
            }
            $decodedState = json_decode($workspaceRaw, true);
            if (!is_array($decodedState)) {
                $zip->close();
                throw new RuntimeException('workspace.json im Archiv ist ungültig.');
            }
            $migrated = Migration::migrateToV8($decodedState, $catalog);
            $warnings = Migration::validateV8($migrated, $catalog)['warnings'];
            $stagedMedia = $extractMediaList($zip, $manifest['mediaIndex'] ?? [], $stageDir . '/media', $warnings);

            $historyArchives = [];
            for ($i = 0; $i < $zip->numFiles; $i++) {
                $en = (string)($zip->getNameIndex($i) ?: '');
                if (str_starts_with($en, 'history_archive/') && str_ends_with($en, '.json')) {
                    $hContent = $zip->getFromIndex($i);
                    if (is_string($hContent)) {
                        $historyArchives[basename($en)] = $hContent;
                    }
                }
            }
            $zip->close();

            file_put_contents($stageDir . '/state.json', json_encode($migrated, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES));
            $snapshot = Storage::readState();
            file_put_contents($stageDir . '/meta.json', json_encode([
                'stageKind' => 'full',
                'hasMedia' => true,
                'mediaMap' => $stagedMedia,
                'historyArchives' => $historyArchives,
                'expectedRevision' => $snapshot['revision']
            ]));
            $current = $snapshot['state'];
            return [
                'stageKind' => 'full',
                'stageId' => $stageId,
                'diff' => Migration::diffStates($current, $migrated),
                'warnings' => $warnings,
                'mediaCount' => count($stagedMedia)
            ];
        } catch (Throwable $e) {
            self::removeDirectory($stageDir);
            throw $e;
        }
    }

    private static function resolveStageDir(string $stageId): string
    {
        if (!preg_match('/^(?:stg|stgset)_[a-f0-9]{16}$/', $stageId)) {
            throw new InvalidArgumentException('Ungültige Stage-ID.');
        }
        return Config::getDataDir() . '/tmp/' . $stageId;
    }

    public static function commitStage(string $stageId): array
    {
        $stageDir = self::resolveStageDir($stageId);
        $metaPath = $stageDir . '/meta.json';
        if (!is_file($metaPath)) {
            throw new RuntimeException('Import-Vorschau abgelaufen oder nicht gefunden.');
        }
        $meta = json_decode((string)file_get_contents($metaPath), true);
        if (!is_array($meta)) {
            throw new RuntimeException('Staging-Daten beschädigt.');
        }

        // Strict protection R24: Partial archives may NEVER overwrite the entire workspace via full commit!
        if (($meta['stageKind'] ?? 'full') === 'partial') {
            throw new InvalidArgumentException('Sicherheitsregel R24: Ein Teilarchiv darf nicht als vollständiger Arbeitsstand-Ersatz eingespielt werden.');
        }
        if (($meta['stageKind'] ?? 'full') === 'segmented-full' && empty($meta['readyToCommit'])) {
            throw new InvalidArgumentException('Segmentiertes Backup noch unvollständig. Bitte zuerst alle Teilarchive hochladen.');
        }

        $statePath = $stageDir . '/state.json';
        if (!is_file($statePath)) {
            throw new RuntimeException('Import-Zustand (state.json) fehlt im Staging.');
        }
        $state = json_decode((string)file_get_contents($statePath), true);
        if (!is_array($state)) {
            throw new RuntimeException('Staging-Daten beschädigt.');
        }

        $expected = $meta['expectedRevision'] ?? null;
        if (!is_int($expected)) {
            throw new RuntimeException('Import-Vorschau veraltet. Bitte erneut importieren.');
        }
        $oldMedia = [];
        $withMedia = !empty($meta['hasMedia']);
        if ($withMedia) Storage::beginTransaction(true);
        try {
            $res = Storage::writeState($state, $expected, false, 'import');
            if (!empty($res['conflict'])) {
                if ($withMedia) Storage::finishTransaction();
                return $res;
            }
            if (!empty($meta['historyArchives']) && is_array($meta['historyArchives'])) {
                Storage::replaceHistoryArchivesFromMap($meta['historyArchives']);
            }
            if ($withMedia) {
                $oldMedia = Storage::replaceAllMediaFromStage($meta['mediaMap'] ?? []);
                Storage::finishTransaction();
            }
        } catch (Throwable $e) {
            if ($withMedia) Storage::recoverInterruptedTransaction();
            throw $e;
        }
        if ($withMedia) Storage::deleteUnreferencedMedia($oldMedia);
        self::removeDirectory($stageDir);
        return $res;
    }

    public static function commitPartialStage(
        string $stageId,
        int $expectedRevision,
        array $decisions,
        bool $preserveExistingRights = true,
        bool $applyResumePosition = false
    ): array {
        $stageDir = self::resolveStageDir($stageId);
        $metaPath = $stageDir . '/meta.json';
        $partialPath = $stageDir . '/partial.json';
        $manifestPath = $stageDir . '/manifest.json';
        if (!is_file($metaPath) || !is_file($partialPath) || !is_file($manifestPath)) {
            throw new RuntimeException('Teilarchiv-Vorschau abgelaufen oder unvollständig.');
        }
        $meta = json_decode((string)file_get_contents($metaPath), true);
        $partial = json_decode((string)file_get_contents($partialPath), true);
        $manifest = json_decode((string)file_get_contents($manifestPath), true);
        if (!is_array($meta) || ($meta['stageKind'] ?? '') !== 'partial' || !is_array($partial) || !is_array($manifest)) {
            throw new RuntimeException('Ungültige Teilarchiv-Metadaten.');
        }

        $cur = Storage::readState();
        if ($cur['revision'] !== $expectedRevision) {
            return [
                'conflict' => true,
                'serverRevision' => $cur['revision'],
                'serverUpdated' => $cur['updated'],
                'serverState' => $cur['state']
            ];
        }

        $stagedMedia = is_array($meta['mediaMap'] ?? null) ? $meta['mediaMap'] : [];
        $applied = SelectiveRestore::apply(
            $cur['state'],
            $cur['revision'],
            $partial,
            $manifest,
            $decisions,
            $stagedMedia,
            $preserveExistingRights,
            $applyResumePosition
        );

        $mediaIdsToMerge = $applied['mediaIdsToMerge'];
        $withMedia = count($mediaIdsToMerge) > 0;
        $replacedOldMedia = [];

        if ($withMedia) Storage::beginTransaction(true);
        try {
            $res = Storage::writeState($applied['nextState'], $expectedRevision, false, 'partial-restore');
            if (!empty($res['conflict'])) {
                if ($withMedia) Storage::finishTransaction();
                return $res;
            }
            if ($withMedia) {
                $replacedOldMedia = Storage::mergeMediaFromStage($stagedMedia, $mediaIdsToMerge);
                Storage::finishTransaction();
            }
        } catch (Throwable $e) {
            if ($withMedia) Storage::recoverInterruptedTransaction();
            throw $e;
        }
        if ($withMedia && count($replacedOldMedia) > 0) {
            Storage::deleteUnreferencedMedia($replacedOldMedia);
        }
        self::removeDirectory($stageDir);
        $res['partialStats'] = $applied['stats'];
        return $res;
    }

    public static function cancelStage(string $stageId): void
    {
        if (!preg_match('/^(?:stg|stgset)_[a-f0-9]{16}$/', $stageId)) {
            return;
        }
        $stageDir = Config::getDataDir() . '/tmp/' . $stageId;
        self::removeDirectory($stageDir);
    }

    public static function removeDirectory(string $dir): void
    {
        if (!is_dir($dir)) {
            return;
        }
        $items = scandir($dir) ?: [];
        foreach ($items as $item) {
            if ($item === '.' || $item === '..') {
                continue;
            }
            $full = $dir . '/' . $item;
            if (is_dir($full)) {
                self::removeDirectory($full);
            } else {
                @unlink($full);
            }
        }
        @rmdir($dir);
    }
}
