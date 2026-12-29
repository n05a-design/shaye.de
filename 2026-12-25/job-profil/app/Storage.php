<?php
declare(strict_types=1);

if (!defined('CS8_APP')) {
    http_response_code(403);
    exit('Forbidden');
}

final class Storage
{
    private const MAX_RECOVERY_POINTS = 10;
    public const MAX_HOT_HISTORY = 300;

    public static function ensureDirectories(string $dataDir): void
    {
        $subDirs = ['media', 'recovery', 'checkpoints', 'history', 'security', 'sessions', 'tmp', 'tmp/chunks', 'backups'];
        if (!is_dir($dataDir)) {
            if (!mkdir($dataDir, 0750, true) && !is_dir($dataDir)) {
                throw new RuntimeException('Datenverzeichnis konnte nicht erstellt werden.');
            }
        }
        foreach ($subDirs as $sub) {
            $p = $dataDir . '/' . $sub;
            $perm = $sub === 'sessions' ? 0700 : 0750;
            if (!is_dir($p)) {
                mkdir($p, $perm, true);
            }
            @chmod($p, $perm);
        }
        // Protect dataDir with .htaccess in case it resides inside webroot
        $ht = $dataDir . '/.htaccess';
        if (!is_file($ht)) {
            file_put_contents($ht, "<IfModule mod_authz_core.c>\n  Require all denied\n</IfModule>\n<IfModule !mod_authz_core.c>\n  Order allow,deny\n  Deny from all\n</IfModule>\n");
        }
    }

    private static function atomicWrite(string $path, string $content): void
    {
        $dir = dirname($path);
        $tmp = $dir . '/.__tmp_' . getmypid() . '_' . bin2hex(random_bytes(5));
        $fp = fopen($tmp, 'wb');
        if ($fp === false) {
            throw new RuntimeException("Temporäre Datei konnte nicht geöffnet werden: {$dir}");
        }
        try {
            $written = fwrite($fp, $content);
            if ($written === false || $written !== strlen($content)) {
                throw new RuntimeException('Schreibvorgang unvollständig (Speicherplatz prüfen).');
            }
            if (!fflush($fp) || (function_exists('fsync') && !fsync($fp))) {
                throw new RuntimeException('Datei konnte nicht dauerhaft gespeichert werden.');
            }
        } finally {
            fclose($fp);
        }
        @chmod($tmp, 0640);
        if (!rename($tmp, $path)) {
            @unlink($tmp);
            throw new RuntimeException('Atomares Umbenennen fehlgeschlagen.');
        }
    }

    // Lock hierarchy invariant: PHP session (closed prior to workspace lock) -> workspace.lock -> {state.lock | media.lock}.
    // state.lock and media.lock are never acquired together; releaseWorkspaceLock() runs before streaming downloads.
    public static function acquireWorkspaceLock(bool $exclusive = true)
    {
        $dir = Config::getDataDir();
        $fp = fopen($dir . '/workspace.lock', 'c+');
        if (!$fp || !flock($fp, $exclusive ? LOCK_EX : LOCK_SH)) {
            if ($fp) {
                fclose($fp);
            }
            throw new RuntimeException('Workspace-Sperre nicht verfügbar.');
        }
        if (is_file(self::journalPath())) {
            if (!$exclusive) {
                if (!flock($fp, LOCK_EX)) {
                    fclose($fp);
                    throw new RuntimeException('Workspace-Sperre für Transaktionswiederherstellung nicht verfügbar.');
                }
            }
            self::recoverInterruptedTransaction();
            if (!$exclusive) {
                flock($fp, LOCK_SH);
            }
        }
        return $fp;
    }

    public static function releaseWorkspaceLock(mixed &$fp): void
    {
        if (is_resource($fp)) {
            @flock($fp, LOCK_UN);
            @fclose($fp);
        }
        $fp = null;
    }

    private static function journalPath(): string { return Config::getDataDir() . '/transaction.pending.json'; }

    public static function getHistoryArchiveFiles(?string $dataDir = null): array
    {
        $dir = ($dataDir ?? Config::getDataDir()) . '/history';
        if (!is_dir($dir)) {
            return [];
        }
        $files = glob($dir . '/archive-*.json') ?: [];
        sort($files);
        return $files;
    }

    private static function rotateOverflowHistory(string $dataDir, array $state): array
    {
        $hist = is_array($state['v6']['history'] ?? null) ? array_values($state['v6']['history']) : [];
        if (count($hist) <= self::MAX_HOT_HISTORY) {
            // Recompute accurate archived count from disk if archive files exist
            $files = self::getHistoryArchiveFiles($dataDir);
            if (count($files) > 0) {
                $total = 0;
                foreach ($files as $f) {
                    $arr = json_decode((string)file_get_contents($f), true);
                    if (is_array($arr)) {
                        $total += count($arr);
                    }
                }
                $state['v6']['archivedHistoryCount'] = $total;
            }
            return $state;
        }

        $overflowCount = count($hist) - self::MAX_HOT_HISTORY;
        $toArchive = array_slice($hist, 0, $overflowCount);
        $state['v6']['history'] = array_slice($hist, $overflowCount);

        $histDir = $dataDir . '/history';
        if (!is_dir($histDir)) {
            mkdir($histDir, 0750, true);
        }

        $byYear = [];
        foreach ($toArchive as $entry) {
            if (!is_array($entry)) {
                continue;
            }
            $at = (string)($entry['at'] ?? '');
            $year = preg_match('/^(\d{4})-/', $at, $m) ? $m[1] : 'legacy';
            $byYear[$year][] = $entry;
        }

        foreach ($byYear as $year => $items) {
            $path = "{$histDir}/archive-{$year}.json";
            $existing = is_file($path) ? (json_decode((string)file_get_contents($path), true) ?: []) : [];
            $seen = [];
            foreach ($existing as $row) {
                if (is_array($row) && isset($row['id'])) {
                    $seen[(string)$row['id']] = true;
                }
            }
            foreach ($items as $row) {
                $id = (string)($row['id'] ?? '');
                if ($id === '' || !isset($seen[$id])) {
                    $existing[] = $row;
                    if ($id !== '') {
                        $seen[$id] = true;
                    }
                }
            }
            self::atomicWrite($path, json_encode($existing, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES) ?: '[]');
        }

        $totalArchived = 0;
        foreach (self::getHistoryArchiveFiles($dataDir) as $f) {
            $arr = json_decode((string)file_get_contents($f), true);
            if (is_array($arr)) {
                $totalArchived += count($arr);
            }
        }
        $state['v6']['archivedHistoryCount'] = $totalArchived;
        return $state;
    }

    public static function readArchivedHistory(?string $year = null, int $offset = 0, int $limit = 100): array
    {
        $files = self::getHistoryArchiveFiles();
        $years = [];
        $all = [];
        foreach ($files as $f) {
            if (preg_match('/archive-([A-Za-z0-9]+)\.json$/', $f, $m)) {
                $y = $m[1];
                $years[] = $y;
                if ($year !== null && $year !== '' && $year !== $y) {
                    continue;
                }
                $arr = json_decode((string)file_get_contents($f), true);
                if (is_array($arr)) {
                    foreach ($arr as $row) {
                        $all[] = $row;
                    }
                }
            }
        }
        $total = count($all);
        $offset = max(0, $offset);
        $limit = max(1, min(200, $limit));
        // Return newest-first slice from archive
        $rev = array_reverse($all);
        return [
            'years' => $years,
            'total' => $total,
            'items' => array_slice($rev, $offset, $limit)
        ];
    }

    public static function replaceHistoryArchivesFromMap(array $archiveFilesMap): void
    {
        $histDir = Config::getDataDir() . '/history';
        if (!is_dir($histDir)) {
            mkdir($histDir, 0750, true);
        }
        foreach (self::getHistoryArchiveFiles() as $existing) {
            @unlink($existing);
        }
        foreach ($archiveFilesMap as $filename => $content) {
            if (!preg_match('/^archive-[A-Za-z0-9]{4,12}\.json$/', $filename)) {
                continue;
            }
            $decoded = json_decode($content, true);
            if (is_array($decoded)) {
                self::atomicWrite("{$histDir}/{$filename}", json_encode($decoded, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES) ?: '[]');
            }
        }
    }

    public static function beginTransaction(bool $includeMedia = false): void
    {
        $dir = Config::getDataDir();
        if (is_file(self::journalPath())) throw new RuntimeException('Vorherige Transaktion nicht abgeschlossen.');
        $files = ['state.json', 'meta.json'];
        if ($includeMedia) $files[] = 'media-index.json';
        $before = [];
        foreach ($files as $name) {
            $raw = file_get_contents($dir . '/' . $name);
            if (!is_string($raw)) throw new RuntimeException('Transaktionssicherung fehlgeschlagen.');
            $before[$name] = $raw;
        }
        self::atomicWrite(self::journalPath(), json_encode($before, JSON_THROW_ON_ERROR));
    }

    public static function finishTransaction(): void
    {
        if (!unlink(self::journalPath())) throw new RuntimeException('Transaktion konnte nicht abgeschlossen werden.');
    }

    public static function recoverInterruptedTransaction(): void
    {
        if (!is_file(self::journalPath())) return;
        $before = json_decode((string)file_get_contents(self::journalPath()), true, 512, JSON_THROW_ON_ERROR);
        if (!is_array($before) || !isset($before['state.json'], $before['meta.json'])) throw new RuntimeException('Transaktionsjournal beschädigt.');
        $dir = Config::getDataDir();
        foreach ($before as $name => $raw) {
            if (!in_array($name, ['state.json', 'meta.json', 'media-index.json'], true) || !is_string($raw)) throw new RuntimeException('Transaktionsjournal ungültig.');
            self::atomicWrite($dir . '/' . $name, $raw);
        }
        self::finishTransaction();
    }

    public static function initializeFreshState(string $dataDir): void
    {
        self::ensureDirectories($dataDir);
        $statePath = $dataDir . '/state.json';
        if (is_file($statePath)) {
            return;
        }
        $initial = Migration::forJson(Migration::createInitialState());
        $json = json_encode($initial, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
        self::atomicWrite($statePath, $json);
        self::atomicWrite($dataDir . '/meta.json', json_encode([
            'revision' => 1,
            'updated' => gmdate('c'),
            'sha256' => hash('sha256', $json)
        ], JSON_PRETTY_PRINT));
        self::atomicWrite($dataDir . '/media-index.json', '{}');
    }

    public static function readState(): array
    {
        $dataDir = Config::getDataDir();
        $lockFp = fopen($dataDir . '/state.lock', 'c+');
        if ($lockFp === false) {
            throw new RuntimeException('State-Lock konnte nicht geöffnet werden.');
        }
        try {
            if (!flock($lockFp, LOCK_SH)) throw new RuntimeException('Dateisperre nicht verfügbar.');
            $statePath = $dataDir . '/state.json';
            $metaPath = $dataDir . '/meta.json';
            $raw = is_file($statePath) ? file_get_contents($statePath) : false;
            if (!is_string($raw) || $raw === '') {
                throw new RuntimeException('Arbeitsstand fehlt. Wiederherstellung erforderlich.');
            } else {
                $state = json_decode($raw, true);
                if (!is_array($state)) {
                    throw new RuntimeException('Gespeicherte state.json ist beschädigt.');
                }
            }
            $meta = is_file($metaPath) ? (json_decode((string)file_get_contents($metaPath), true) ?: []) : [];
            if (empty($meta['revision']) || !hash_equals((string)($meta['sha256'] ?? ''), hash('sha256', $raw))) {
                throw new RuntimeException('Arbeitsstand und Revisionsdaten stimmen nicht überein. Wiederherstellung erforderlich.');
            }
            return [
                'state' => Migration::forJson($state),
                'revision' => (int)($meta['revision'] ?? 1),
                'updated' => (string)($meta['updated'] ?? ($state['updated'] ?? '')),
                'sha256' => (string)($meta['sha256'] ?? hash('sha256', $raw))
            ];
        } finally {
            flock($lockFp, LOCK_UN);
            fclose($lockFp);
        }
    }

    public static function writeState(array $incomingState, ?int $expectedRevision, bool $force = false, string $reason = 'autosave'): array
    {
        $dataDir = Config::getDataDir();
        $catalog = cs8_load_catalog();
        $migrated = Migration::migrateToV8($incomingState, $catalog);
        $migrated['updated'] = gmdate('c');

        $lockFp = fopen($dataDir . '/state.lock', 'c+');
        if ($lockFp === false) {
            throw new RuntimeException('State-Lock konnte nicht geöffnet werden.');
        }
        try {
            if (!flock($lockFp, LOCK_EX)) throw new RuntimeException('Dateisperre nicht verfügbar.');
            $metaPath = $dataDir . '/meta.json';
            $statePath = $dataDir . '/state.json';
            $meta = is_file($metaPath) ? (json_decode((string)file_get_contents($metaPath), true) ?: []) : ['revision' => 1];
            $currentRaw = is_file($statePath) ? file_get_contents($statePath) : false;
            if (!is_string($currentRaw) || empty($meta['revision']) || !hash_equals((string)($meta['sha256'] ?? ''), hash('sha256', $currentRaw))) {
                throw new RuntimeException('Arbeitsstand inkonsistent. Überschreiben gesperrt.');
            }
            $currentRevision = (int)$meta['revision'];

            if ($expectedRevision !== null && $expectedRevision !== $currentRevision) {
                $serverRaw = is_file($statePath) ? (string)file_get_contents($statePath) : '{}';
                $serverState = json_decode($serverRaw, true) ?: Migration::createInitialState();
                return [
                    'conflict' => true,
                    'serverRevision' => $currentRevision,
                    'serverUpdated' => (string)($meta['updated'] ?? ''),
                    'serverState' => Migration::forJson($serverState),
                    'diff' => Migration::diffStates($serverState, $migrated)
                ];
            }

            // Rotate overflow history (> MAX_HOT_HISTORY) without silent deletion into history/archive-YYYY.json
            $migrated = self::rotateOverflowHistory($dataDir, $migrated);
            $forJson = Migration::forJson($migrated);
            $encoded = json_encode($forJson, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
            if (!is_string($encoded)) {
                throw new RuntimeException('Arbeitsstand konnte nicht serialisiert werden.');
            }

            // Create automatic recovery point before force-overwrite, import, or every 25 revisions
            $shouldSnapshot = $force || in_array($reason, ['import', 'partial-restore', 'restore', 'pre-update'], true) || ($currentRevision % 25 === 0);
            if ($shouldSnapshot && is_file($statePath)) {
                self::createRecoveryPointInternal($dataDir, $currentRevision, $reason);
            }

            $nextRevision = $currentRevision + 1;
            $sha = hash('sha256', $encoded);
            $updated = gmdate('c');

            $ownTransaction = !is_file(self::journalPath());
            if ($ownTransaction) self::beginTransaction();
            try {
                self::atomicWrite($statePath, $encoded);
                self::atomicWrite($metaPath, json_encode([
                    'revision' => $nextRevision, 'updated' => $updated, 'sha256' => $sha
                ], JSON_PRETTY_PRINT | JSON_THROW_ON_ERROR));
                if ($ownTransaction) self::finishTransaction();
            } catch (Throwable $e) {
                if ($ownTransaction) self::recoverInterruptedTransaction();
                throw $e;
            }

            return [
                'conflict' => false,
                'revision' => $nextRevision,
                'updated' => $updated,
                'sha256' => $sha,
                'state' => $forJson
            ];
        } finally {
            flock($lockFp, LOCK_UN);
            fclose($lockFp);
        }
    }

    private static function createRecoveryPointInternal(string $dataDir, int $revision, string $reason): void
    {
        $statePath = $dataDir . '/state.json';
        if (!is_file($statePath)) {
            return;
        }
        $recDir = $dataDir . '/recovery';
        if (!is_dir($recDir)) {
            mkdir($recDir, 0750, true);
        }
        $safeReason = preg_replace('/[^a-z0-9_]/i', '_', $reason) ?: 'auto';
        $ts = gmdate('Ymd_His');
        $id = "rec_{$revision}_{$ts}_{$safeReason}_" . bin2hex(random_bytes(3));
        $dest = "{$recDir}/{$id}.json";
        self::atomicWrite($dest, (string)file_get_contents($statePath));

        // Prune oldest beyond MAX_RECOVERY_POINTS
        $files = glob($recDir . '/rec_*.json') ?: [];
        usort($files, fn($a, $b) => filemtime($b) <=> filemtime($a));
        foreach (array_slice($files, self::MAX_RECOVERY_POINTS) as $old) {
            @unlink($old);
        }
    }

    public static function listRecoveryPoints(): array
    {
        $dataDir = Config::getDataDir();
        $recDir = $dataDir . '/recovery';
        $files = glob($recDir . '/rec_*.json') ?: [];
        usort($files, fn($a, $b) => filemtime($b) <=> filemtime($a));
        $out = [];
        foreach ($files as $f) {
            $id = basename($f, '.json');
            $raw = file_get_contents($f);
            $parsed = is_string($raw) ? (json_decode($raw, true) ?: []) : [];
            $summary = is_array($parsed) && isset($parsed['version']) ? Migration::summarize($parsed) : [];
            $out[] = [
                'id' => $id,
                'created' => gmdate('c', (int)filemtime($f)),
                'size' => (int)filesize($f),
                'summary' => $summary
            ];
        }
        return $out;
    }

    public static function readRecoveryPoint(string $id): array
    {
        if (!preg_match('/^rec_[A-Za-z0-9_-]{1,80}$/', $id)) {
            throw new InvalidArgumentException('Ungültige Recovery-ID.');
        }
        $path = Config::getDataDir() . '/recovery/' . $id . '.json';
        if (!is_file($path)) {
            throw new RuntimeException('Wiederherstellungspunkt nicht gefunden.');
        }
        $raw = (string)file_get_contents($path);
        $data = json_decode($raw, true);
        if (!is_array($data)) {
            throw new RuntimeException('Wiederherstellungspunkt beschädigt.');
        }
        return $data;
    }

    // --- Media Storage with Non-Guessable Filenames ---
    public static function readMediaIndex(): array
    {
        $dataDir = Config::getDataDir();
        $path = $dataDir . '/media-index.json';
        if (!is_file($path)) {
            return [];
        }
        $raw = file_get_contents($path);
        return is_string($raw) ? (json_decode($raw, true) ?: []) : [];
    }

    private static function withMediaLock(callable $fn): mixed
    {
        $dataDir = Config::getDataDir();
        $fp = fopen($dataDir . '/media.lock', 'c+');
        if ($fp === false) {
            throw new RuntimeException('Media-Lock konnte nicht geöffnet werden.');
        }
        try {
            if (!flock($fp, LOCK_EX)) throw new RuntimeException('Dateisperre nicht verfügbar.');
            return $fn($dataDir);
        } finally {
            flock($fp, LOCK_UN);
            fclose($fp);
        }
    }

    public static function storeUploadedMedia(string $id, string $origTmpPath, string $origFilename, ?string $thumbTmpPath = null, ?string $previewTmpPath = null): array
    {
        if (Security::sanitizeId($id) === null) {
            throw new InvalidArgumentException('Ungültige Asset-ID.');
        }
        $validated = Security::validateAndNormalizeMedia($origTmpPath, $origFilename);
        $hash = hash_file('sha256', $origTmpPath) ?: '';

        return self::withMediaLock(function (string $dataDir) use ($id, $origTmpPath, $thumbTmpPath, $previewTmpPath, $validated, $hash) {
            $index = self::readMediaIndex();
            $mediaDir = $dataDir . '/media';
            if (!is_dir($mediaDir)) {
                mkdir($mediaDir, 0750, true);
            }

            // Generate non-guessable storage filenames
            $origStoreName = bin2hex(random_bytes(16)) . '.dat';
            $origDest = $mediaDir . '/' . $origStoreName;
            if (!rename($origTmpPath, $origDest)) {
                if (!copy($origTmpPath, $origDest)) {
                    throw new RuntimeException('Mediendatei konnte nicht gespeichert werden.');
                }
                @unlink($origTmpPath);
            }
            @chmod($origDest, 0640);

            $thumbStoreName = '';
            $thumbMime = 'image/webp';
            if ($thumbTmpPath !== null && is_file($thumbTmpPath) && filesize($thumbTmpPath) > 0) {
                $thumbCheck = Security::validateAndNormalizeMedia($thumbTmpPath, 'thumb.webp');
                if ($thumbCheck['kind'] === 'image') {
                    $thumbStoreName = bin2hex(random_bytes(16)) . '.dat';
                    $thumbMime = $thumbCheck['mime'];
                    if (!rename($thumbTmpPath, $mediaDir . '/' . $thumbStoreName)) throw new RuntimeException('Thumbnail konnte nicht gespeichert werden.');
                    @chmod($mediaDir . '/' . $thumbStoreName, 0640);
                }
            }

            $prevStoreName = '';
            $prevMime = 'image/webp';
            if ($previewTmpPath !== null && is_file($previewTmpPath) && filesize($previewTmpPath) > 0) {
                $prevCheck = Security::validateAndNormalizeMedia($previewTmpPath, 'preview.webp');
                if ($prevCheck['kind'] === 'image') {
                    $prevStoreName = bin2hex(random_bytes(16)) . '.dat';
                    $prevMime = $prevCheck['mime'];
                    if (!rename($previewTmpPath, $mediaDir . '/' . $prevStoreName)) throw new RuntimeException('Vorschau konnte nicht gespeichert werden.');
                    @chmod($mediaDir . '/' . $prevStoreName, 0640);
                }
            }

            $oldIndex = isset($index[$id]) ? [$index[$id]] : [];

            $entry = [
                'id' => $id,
                'mime' => $validated['mime'],
                'kind' => $validated['kind'],
                'ext' => $validated['ext'],
                'size' => $validated['size'],
                'hash' => $hash,
                'origFile' => $origStoreName,
                'thumbFile' => $thumbStoreName,
                'thumbMime' => $thumbMime,
                'previewFile' => $prevStoreName,
                'previewMime' => $prevMime,
                'updated' => gmdate('c')
            ];
            $index[$id] = $entry;
            self::atomicWrite($dataDir . '/media-index.json', json_encode($index, JSON_PRETTY_PRINT | JSON_THROW_ON_ERROR));
            self::deleteUnreferencedMedia($oldIndex);
            return $entry;
        });
    }

    public static function updateMediaThumbnail(string $id, string $thumbTmpPath): array
    {
        if (Security::sanitizeId($id) === null) {
            throw new InvalidArgumentException('Ungültige Asset-ID.');
        }
        $thumbCheck = Security::validateAndNormalizeMedia($thumbTmpPath, 'thumb.webp');
        if ($thumbCheck['kind'] !== 'image') {
            throw new InvalidArgumentException('Titelbild muss ein Bild sein.');
        }
        return self::withMediaLock(function (string $dataDir) use ($id, $thumbTmpPath, $thumbCheck) {
            $index = self::readMediaIndex();
            if (!isset($index[$id])) {
                throw new RuntimeException('Asset nicht im Medienindex gefunden.');
            }
            $mediaDir = $dataDir . '/media';
            $oldIndex = [$index[$id]];
            $thumbName = bin2hex(random_bytes(16)) . '.dat';
            if (!rename($thumbTmpPath, $mediaDir . '/' . $thumbName)) throw new RuntimeException('Titelbild konnte nicht gespeichert werden.');
            @chmod($mediaDir . '/' . $thumbName, 0640);
            $index[$id]['thumbFile'] = $thumbName;
            $index[$id]['thumbMime'] = $thumbCheck['mime'];
            $index[$id]['updated'] = gmdate('c');
            self::atomicWrite($dataDir . '/media-index.json', json_encode($index, JSON_PRETTY_PRINT));
            self::deleteUnreferencedMedia($oldIndex);
            return $index[$id];
        });
    }

    public static function deleteMedia(string $id): void
    {
        if (Security::sanitizeId($id) === null) {
            throw new InvalidArgumentException('Ungültige Asset-ID.');
        }
        self::withMediaLock(function (string $dataDir) use ($id) {
            $index = self::readMediaIndex();
            if (!isset($index[$id])) {
                return;
            }
            $oldIndex = [$index[$id]];
            unset($index[$id]);
            self::atomicWrite($dataDir . '/media-index.json', json_encode($index, JSON_PRETTY_PRINT));
            self::deleteUnreferencedMedia($oldIndex);
        });
    }

    public static function replaceAllMediaFromStage(array $stagedMediaMap): array
    {
        return self::withMediaLock(function (string $dataDir) use ($stagedMediaMap) {
            $mediaDir = $dataDir . '/media';
            if (!is_dir($mediaDir)) {
                mkdir($mediaDir, 0750, true);
            }
            $oldIndex = self::readMediaIndex();
            $newIndex = [];

            foreach ($stagedMediaMap as $id => $rec) {
                $entry = [
                    'id' => $id,
                    'mime' => $rec['mime'],
                    'kind' => $rec['kind'],
                    'ext' => $rec['ext'],
                    'size' => $rec['size'],
                    'hash' => $rec['hash'],
                    'origFile' => '',
                    'thumbFile' => '',
                    'thumbMime' => (string)($rec['thumbMime'] ?? 'image/webp'),
                    'previewFile' => '',
                    'previewMime' => (string)($rec['previewMime'] ?? 'image/webp'),
                    'updated' => gmdate('c')
                ];
                foreach ([['origTmp', 'origFile'], ['thumbTmp', 'thumbFile'], ['prevTmp', 'previewFile']] as [$tmpKey, $destKey]) {
                    if (!empty($rec[$tmpKey]) && is_file($rec[$tmpKey])) {
                        $storeName = bin2hex(random_bytes(16)) . '.dat';
                        if (!copy($rec[$tmpKey], $mediaDir . '/' . $storeName)) throw new RuntimeException('Import-Mediendatei konnte nicht gespeichert werden.');
                        @chmod($mediaDir . '/' . $storeName, 0640);
                        $entry[$destKey] = $storeName;
                    }
                }
                $newIndex[$id] = $entry;
            }

            self::atomicWrite($dataDir . '/media-index.json', json_encode($newIndex, JSON_PRETTY_PRINT | JSON_THROW_ON_ERROR));
            // The import transaction keeps the old blobs until the journal is committed.
            return $oldIndex;
        });
    }

    public static function mergeMediaFromStage(array $stagedMediaMap, array $allowedIds): array
    {
        $allowedSet = array_flip($allowedIds);
        return self::withMediaLock(function (string $dataDir) use ($stagedMediaMap, $allowedSet) {
            $mediaDir = $dataDir . '/media';
            if (!is_dir($mediaDir)) {
                mkdir($mediaDir, 0750, true);
            }
            $index = self::readMediaIndex();
            $replacedOld = [];
            foreach ($stagedMediaMap as $id => $rec) {
                if (!isset($allowedSet[$id])) {
                    continue;
                }
                if (isset($index[$id])) {
                    $replacedOld[] = $index[$id];
                }
                $entry = [
                    'id' => $id,
                    'mime' => $rec['mime'],
                    'kind' => $rec['kind'],
                    'ext' => $rec['ext'],
                    'size' => $rec['size'],
                    'hash' => $rec['hash'],
                    'origFile' => '',
                    'thumbFile' => '',
                    'thumbMime' => (string)($rec['thumbMime'] ?? 'image/webp'),
                    'previewFile' => '',
                    'previewMime' => (string)($rec['previewMime'] ?? 'image/webp'),
                    'updated' => gmdate('c')
                ];
                foreach ([['origTmp', 'origFile'], ['thumbTmp', 'thumbFile'], ['prevTmp', 'previewFile']] as [$tmpKey, $destKey]) {
                    if (!empty($rec[$tmpKey]) && is_file($rec[$tmpKey])) {
                        $storeName = bin2hex(random_bytes(16)) . '.dat';
                        if (!copy($rec[$tmpKey], $mediaDir . '/' . $storeName)) {
                            throw new RuntimeException('Import-Mediendatei konnte nicht gespeichert werden.');
                        }
                        @chmod($mediaDir . '/' . $storeName, 0640);
                        $entry[$destKey] = $storeName;
                    }
                }
                $index[$id] = $entry;
            }
            self::atomicWrite($dataDir . '/media-index.json', json_encode($index, JSON_PRETTY_PRINT | JSON_THROW_ON_ERROR));
            return $replacedOld;
        });
    }

    public static function deleteUnreferencedMedia(array $oldIndex): void
    {
        $current = self::readMediaIndex();
        $keep = [];
        foreach ($current as $entry) foreach (['origFile','thumbFile','previewFile'] as $f) if (!empty($entry[$f])) $keep[$entry[$f]] = true;
        foreach ($oldIndex as $entry) foreach (['origFile','thumbFile','previewFile'] as $f) {
            $name = $entry[$f] ?? '';
            if (preg_match('/^[a-f0-9]{32}\.dat$/', $name) && !isset($keep[$name])) @unlink(Config::getDataDir() . '/media/' . $name);
        }
    }

    public static function resolveMediaFile(string $id, string $variant = 'original'): ?array
    {
        if (Security::sanitizeId($id) === null) {
            return null;
        }
        $index = self::readMediaIndex();
        if (!isset($index[$id])) {
            return null;
        }
        $entry = $index[$id];
        $mediaDir = Config::getDataDir() . '/media';

        $file = match ($variant) {
            'thumb' => $entry['thumbFile'] ?: ($entry['previewFile'] ?: ($entry['kind'] === 'image' ? $entry['origFile'] : '')),
            'preview' => $entry['previewFile'] ?: ($entry['kind'] === 'image' ? $entry['origFile'] : ''),
            default => $entry['origFile']
        };
        if ($file === '' || !is_file($mediaDir . '/' . $file)) {
            return null;
        }

        $mime = $entry['mime'];
        if ($variant === 'thumb' && $file !== $entry['origFile']) {
            $mime = (string)($entry['thumbMime'] ?? 'image/webp');
        } elseif ($variant === 'preview' && $file !== $entry['origFile']) {
            $mime = (string)($entry['previewMime'] ?? 'image/webp');
        }

        return [
            'path' => $mediaDir . '/' . $file,
            'mime' => $mime,
            'kind' => $entry['kind'],
            'ext' => $entry['ext'],
            'isOriginal' => $file === $entry['origFile']
        ];
    }

    public static function cleanupStaleTmp(int $maxAgeSeconds = 86400): void
    {
        $tmpDir = Config::getDataDir() . '/tmp';
        if (!is_dir($tmpDir)) {
            return;
        }
        $cutoff = time() - $maxAgeSeconds;
        foreach (array_merge(
            glob($tmpDir . '/stg_*') ?: [],
            glob($tmpDir . '/stgset_*') ?: [],
            glob($tmpDir . '/plan_*.json') ?: [],
            glob($tmpDir . '/chunks/chk_*') ?: [],
            glob($tmpDir . '/up_*') ?: [],
            glob($tmpDir . '/th_*') ?: [],
            glob($tmpDir . '/pv_*') ?: [],
            glob($tmpDir . '/imp_*') ?: [],
            glob($tmpDir . '/asm_*') ?: [],
            glob($tmpDir . '/export_*.career') ?: []
        ) as $entry) {
            $mt = @filemtime($entry);
            if ($mt !== false && $mt < $cutoff) {
                if (is_dir($entry)) {
                    Archive::removeDirectory($entry);
                } else {
                    @unlink($entry);
                }
            }
        }
    }

    public static function getDiskStats(): array
    {
        $dataDir = Config::getDataDir();
        $stateBytes = is_file($dataDir . '/state.json') ? (int)filesize($dataDir . '/state.json') : 0;
        $mediaBytes = 0;
        foreach (glob($dataDir . '/media/*.dat') ?: [] as $f) {
            $mediaBytes += (int)filesize($f);
        }
        $recBytes = 0;
        foreach (glob($dataDir . '/recovery/*.json') ?: [] as $f) {
            $recBytes += (int)filesize($f);
        }
        $histBytes = 0;
        foreach (glob($dataDir . '/history/*.json') ?: [] as $f) {
            $histBytes += (int)filesize($f);
        }
        $cpBytes = 0;
        foreach (glob($dataDir . '/checkpoints/*.json') ?: [] as $f) {
            $cpBytes += (int)filesize($f);
        }
        $free = @disk_free_space($dataDir);
        return [
            'stateBytes' => $stateBytes,
            'mediaBytes' => $mediaBytes,
            'recoveryBytes' => $recBytes,
            'historyArchiveBytes' => $histBytes,
            'checkpointBytes' => $cpBytes,
            'totalUsedBytes' => $stateBytes + $mediaBytes + $recBytes + $histBytes + $cpBytes,
            'freeDiskBytes' => is_float($free) || is_int($free) ? (int)$free : null
        ];
    }
}
