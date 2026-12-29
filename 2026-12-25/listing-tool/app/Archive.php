<?php
declare(strict_types=1);

if (!defined('LD2_APP')) {
    http_response_code(403);
    exit('Forbidden');
}

final class Archive
{
    public const MAX_ENTRIES = 2000;
    public const MAX_TOTAL_UNCOMPRESSED = 500 * 1024 * 1024;
    public const MAX_SINGLE_FILE = 64 * 1024 * 1024;
    public const MAX_BROWSER_ENCRYPT_BYTES = 96 * 1024 * 1024;
    public const MAX_V1_JSON_BYTES = 64 * 1024 * 1024;

    private static function assertZipOk(bool $ok, string $context): void
    {
        if (!$ok) {
            throw new RuntimeException("ZIP-Verarbeitungsfehler ({$context}).");
        }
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
            $path = $dir . '/' . $item;
            if (is_dir($path) && !is_link($path)) {
                self::removeDirectory($path);
            } else {
                @unlink($path);
            }
        }
        @rmdir($dir);
    }

    public static function slugify(string $name, string $fallback = 'artikel'): string
    {
        return PromptBuilder::slugSegment($name, $fallback, 65);
    }

    public static function photoFilename(array $photo, int $index, array $mediaIndex = []): string
    {
        $manifest = PromptBuilder::buildPhotoManifest([$photo], $mediaIndex);
        $entry = $manifest[0] ?? null;
        if ($entry === null) {
            return sprintf('foto-%02d-foto.jpg', $index + 1);
        }
        return preg_replace('/^foto-\d+-/', sprintf('foto-%02d-', $index + 1), $entry['filename']) ?? $entry['filename'];
    }

    public static function preflightExport(array $state): array
    {
        $dataDir = Config::getDataDir();
        $mediaDir = $dataDir . '/media';
        $mediaIndex = Storage::readMediaIndex();
        $stateJson = json_encode($state, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES) ?: '{}';
        $stateBytes = strlen($stateJson);

        $usedIds = [];
        foreach (($state['articles'] ?? []) as $art) {
            foreach (($art['photos'] ?? []) as $p) {
                if (!empty($p['mediaId'])) {
                    $usedIds[(string)$p['mediaId']] = true;
                }
            }
            foreach (($art['receipts'] ?? []) as $rc) {
                if (!empty($rc['mediaId'])) {
                    $usedIds[(string)$rc['mediaId']] = true;
                }
            }
        }

        $mediaBytes = 0;
        $entries = 3; // manifest.json, workspace.json, media-index.json
        $missing = [];
        $hashMismatch = [];
        $roleErrors = [];

        try {
            Storage::validateStateMediaReferences($state, $mediaIndex, $mediaDir);
        } catch (DomainException $e) {
            $roleErrors[] = $e->getMessage();
        }

        foreach (array_keys($usedIds) as $mid) {
            if (!isset($mediaIndex[$mid])) {
                $missing[] = $mid;
                continue;
            }
            $rec = $mediaIndex[$mid];
            foreach (['origFile', 'thumbFile'] as $fk) {
                $fn = (string)($rec[$fk] ?? '');
                if ($fn === '') {
                    continue;
                }
                $fp = $mediaDir . '/' . $fn;
                if (!is_file($fp)) {
                    if ($fk === 'origFile') {
                        $missing[] = $mid;
                    }
                    continue;
                }
                if ($fk === 'origFile') {
                    $expectedSha = (string)($rec['sha256'] ?? '');
                    if ($expectedSha === '' || !hash_equals($expectedSha, hash_file('sha256', $fp))) {
                        $hashMismatch[] = $mid;
                    }
                }
                $mediaBytes += (int)filesize($fp);
                $entries++;
            }
        }

        $totalBytes = $stateBytes + $mediaBytes + 32 * 1024;
        $freeDiskRaw = @disk_free_space($dataDir);
        $freeDisk = (is_float($freeDiskRaw) || is_int($freeDiskRaw)) ? (int)$freeDiskRaw : null;
        $enoughDisk = $freeDisk === null || $freeDisk >= ($totalBytes + 16 * 1024 * 1024);

        $blockingReasons = [];
        if (count($missing) > 0) {
            $blockingReasons[] = 'Fehlende Mediendateien: ' . implode(', ', $missing);
        }
        if (count($hashMismatch) > 0) {
            $blockingReasons[] = 'Prüfsummen-Fehler bei Medien: ' . implode(', ', $hashMismatch);
        }
        if (count($roleErrors) > 0) {
            $blockingReasons[] = implode(' | ', $roleErrors);
        }
        if ($totalBytes > self::MAX_TOTAL_UNCOMPRESSED) {
            $blockingReasons[] = 'Archivgröße überschreitet 500 MB Sicherheitslimit.';
        }
        if ($entries > self::MAX_ENTRIES) {
            $blockingReasons[] = 'Eintragsanzahl überschreitet Limit (2.000).';
        }
        if (!$enoughDisk) {
            $blockingReasons[] = 'Unzureichender freier Serverspeicher für Backup-Erstellung.';
        }

        return [
            'ok' => count($blockingReasons) === 0,
            'blockingReasons' => $blockingReasons,
            'browserEncryptSupported' => count($blockingReasons) === 0 && $totalBytes <= self::MAX_BROWSER_ENCRYPT_BYTES,
            'articleCount' => count($state['articles'] ?? []),
            'mediaCount' => count($usedIds),
            'missingMedia' => $missing,
            'hashMismatch' => $hashMismatch,
            'roleErrors' => $roleErrors,
            'estimatedBytes' => $totalBytes,
            'stateBytes' => $stateBytes,
            'mediaBytes' => $mediaBytes,
            'entryCount' => $entries,
            'freeDiskBytes' => $freeDisk
        ];
    }

    public static function exportWorkspaceZip(array $state): string
    {
        if (!class_exists('ZipArchive')) {
            throw new RuntimeException('PHP-Erweiterung zip (ZipArchive) nicht verfügbar.');
        }
        $preflight = self::preflightExport($state);
        if (!$preflight['ok']) {
            throw new DomainException('Backup-Preflight fehlgeschlagen: ' . implode(' ', $preflight['blockingReasons']));
        }

        Storage::cleanupStaleTmp();
        $dataDir = Config::getDataDir();
        $mediaDir = $dataDir . '/media';
        $mediaIndex = Storage::readMediaIndex();

        $tmpZip = $dataDir . '/tmp/export_pack_' . bin2hex(random_bytes(8)) . '.zip';
        $zip = new ZipArchive();
        if ($zip->open($tmpZip, ZipArchive::CREATE | ZipArchive::OVERWRITE) !== true) {
            throw new RuntimeException('Temporäres Backup-Archiv konnte nicht erstellt werden.');
        }

        try {
            $checksums = [];
            $addString = static function (string $name, string $content) use ($zip, &$checksums): void {
                self::assertZipOk($zip->addFromString($name, $content), "addFromString:{$name}");
                $checksums[$name] = hash('sha256', $content);
            };

            $usedIds = [];
            foreach (($state['articles'] ?? []) as $art) {
                foreach (($art['photos'] ?? []) as $p) {
                    if (!empty($p['mediaId'])) {
                        $usedIds[(string)$p['mediaId']] = true;
                    }
                }
                foreach (($art['receipts'] ?? []) as $rc) {
                    if (!empty($rc['mediaId'])) {
                        $usedIds[(string)$rc['mediaId']] = true;
                    }
                }
            }

            $exportedMediaIndex = [];
            foreach (array_keys($usedIds) as $mid) {
                $rec = $mediaIndex[$mid];
                $exportedMediaIndex[$mid] = $rec;
                foreach (['origFile', 'thumbFile'] as $fk) {
                    $fn = (string)($rec[$fk] ?? '');
                    if ($fn === '') {
                        continue;
                    }
                    $fp = $mediaDir . '/' . $fn;
                    if (!is_file($fp)) {
                        if ($fk === 'origFile') {
                            throw new DomainException("Mediendatei fehlt während Archivierung: {$mid}");
                        }
                        $exportedMediaIndex[$mid]['thumbFile'] = '';
                        continue;
                    }
                    $arcName = 'media/' . $fn;
                    self::assertZipOk($zip->addFile($fp, $arcName), "addFile:{$arcName}");
                    $checksums[$arcName] = hash_file('sha256', $fp);
                }
            }

            $wsJson = json_encode($state, JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_THROW_ON_ERROR);
            $idxJson = json_encode(count($exportedMediaIndex) ? $exportedMediaIndex : new stdClass(), JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_THROW_ON_ERROR);
            $addString('workspace.json', $wsJson);
            $addString('media-index.json', $idxJson);

            $manifest = [
                'format' => 'listing-desk-pack',
                'version' => 2,
                'appVersion' => LD2_VERSION,
                'schemaVersion' => LD2_SCHEMA_VERSION,
                'exportedAt' => gmdate('c'),
                'articleCount' => count($state['articles'] ?? []),
                'mediaCount' => count($exportedMediaIndex),
                'checksums' => $checksums
            ];
            self::assertZipOk(
                $zip->addFromString('manifest.json', json_encode($manifest, JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_THROW_ON_ERROR)),
                'addFromString:manifest.json'
            );
            self::assertZipOk($zip->close(), 'close');
            return $tmpZip;
        } catch (Throwable $e) {
            @$zip->close();
            @unlink($tmpZip);
            throw $e;
        }
    }

    /**
     * Strictly validates every photo of an article against media-index.json, role='photo', kind='image',
     * disk presence, and SHA-256 before returning resolved paths + authoritative manifest.
     */
    private static function resolveAndVerifyArticlePhotos(array $article, bool $limitTo24 = false): array
    {
        $photos = is_array($article['photos'] ?? null) ? array_values($article['photos']) : [];
        if ($limitTo24) {
            $photos = array_slice($photos, 0, 24);
        }
        $mediaIndex = Storage::readMediaIndex();
        $mediaDir = Config::getDataDir() . '/media';
        $manifest = PromptBuilder::buildPhotoManifest($photos, $mediaIndex);

        $resolvedFiles = [];
        foreach ($manifest as $pm) {
            $mid = $pm['mediaId'];
            if ($mid === '' || !isset($mediaIndex[$mid])) {
                throw new DomainException("Fehlende Foto-Referenz beim Export: {$mid}");
            }
            $rec = $mediaIndex[$mid];
            if (($rec['role'] ?? '') !== 'photo' || ($rec['kind'] ?? '') !== 'image') {
                throw new DomainException("MEDIA_ROLE_MISMATCH: Medium {$mid} hat Rolle '" . ($rec['role'] ?? '?') . "' und darf nicht als Produktfoto exportiert werden.");
            }
            $fpath = $mediaDir . '/' . ($rec['origFile'] ?? '');
            if (!is_file($fpath)) {
                throw new DomainException("Fotodatei fehlt auf dem Server: {$mid}");
            }
            $expectedSha = (string)($rec['sha256'] ?? '');
            if ($expectedSha === '' || !hash_equals($expectedSha, hash_file('sha256', $fpath))) {
                throw new DomainException("Integritätsfehler (SHA-256) bei Produktfoto {$mid}.");
            }
            $resolvedFiles[] = [
                'manifest' => $pm,
                'path' => $fpath,
                'mime' => (string)($rec['mime'] ?? 'image/jpeg')
            ];
        }

        return ['manifest' => $manifest, 'files' => $resolvedFiles];
    }

    public static function buildVerifiedArticlePrompt(array $article, array $sellerProfile): string
    {
        $verified = self::resolveAndVerifyArticlePhotos($article, false);
        return PromptBuilder::buildChatGptPrompt($article, $sellerProfile, $verified['manifest']);
    }

    public static function buildStandaloneDossierHtml(array $article, array $sellerProfile): string
    {
        $verified = self::resolveAndVerifyArticlePhotos($article, false);
        $totalBytes = 0;
        foreach ($verified['files'] as $item) $totalBytes += (int)filesize($item['path']);
        if ($totalBytes > 24 * 1024 * 1024) {
            throw new DomainException('HTML-Dossier zu groß. Bitte ChatGPT-ZIP verwenden.');
        }
        $dataUrls = [];
        foreach ($verified['files'] as $item) {
            $raw = file_get_contents($item['path']);
            if (!is_string($raw)) {
                throw new RuntimeException('Fotodatei konnte nicht gelesen werden.');
            }
            $dataUrls[$item['manifest']['index']] = 'data:' . $item['mime'] . ';base64,' . base64_encode($raw);
        }
        return PromptBuilder::buildDossierHtml($article, $sellerProfile, $verified['manifest'], $dataUrls);
    }

    public static function exportArticleZip(array $article, array $sellerProfile, bool $photosOnly = false): string
    {
        if (!class_exists('ZipArchive')) {
            throw new RuntimeException('PHP-Erweiterung zip (ZipArchive) nicht verfügbar.');
        }
        $verified = self::resolveAndVerifyArticlePhotos($article, $photosOnly);

        $dataDir = Config::getDataDir();
        $totalBytes = 0;
        foreach ($verified['files'] as $item) {
            $totalBytes += (int)filesize($item['path']);
        }
        $free = @disk_free_space($dataDir);
        if ((is_float($free) || is_int($free)) && $free < ($totalBytes + 4 * 1024 * 1024)) {
            throw new DomainException('Unzureichender freier Speicherplatz für ZIP-Export.');
        }

        Storage::cleanupStaleTmp();
        $tmpZip = $dataDir . '/tmp/export_art_' . bin2hex(random_bytes(8)) . '.zip';
        $zip = new ZipArchive();
        if ($zip->open($tmpZip, ZipArchive::CREATE | ZipArchive::OVERWRITE) !== true) {
            throw new RuntimeException('Artikel-ZIP konnte nicht erstellt werden.');
        }

        try {
            if (!$photosOnly) {
                $promptText = PromptBuilder::buildChatGptPrompt($article, $sellerProfile, $verified['manifest']);
                // Use relative image filenames inside ZIP dossier (resource-efficient!)
                $dossierHtml = PromptBuilder::buildDossierHtml($article, $sellerProfile, $verified['manifest'], null);

                self::assertZipOk(
                    $zip->addFromString(
                        '00-anleitung.txt',
                        "ZIP entpacken. Die Datei 01-chatgpt-briefing.txt und alle Produktfotos gemeinsam bei ChatGPT hochladen.\n" .
                        "Das HTML-Dossier (artikel-dossier.html) nutzt relative Bildpfade und kann direkt im entpackten Ordner geöffnet werden.\n" .
                        "Hinweis: Private Kaufbelege und interne Verkaufsdaten sind aus Datenschutzgründen NICHT in diesem Export enthalten.\n"
                    ),
                    'addFromString:00-anleitung.txt'
                );
                self::assertZipOk($zip->addFromString('01-chatgpt-briefing.txt', $promptText), 'addFromString:01-chatgpt-briefing.txt');
                self::assertZipOk($zip->addFromString('artikel-dossier.html', $dossierHtml), 'addFromString:artikel-dossier.html');
            }

            foreach ($verified['files'] as $item) {
                $fname = $item['manifest']['filename'];
                self::assertZipOk($zip->addFile($item['path'], $fname), "addFile:{$fname}");
            }

            self::assertZipOk($zip->close(), 'close');
            return $tmpZip;
        } catch (Throwable $e) {
            @$zip->close();
            @unlink($tmpZip);
            throw $e;
        }
    }

    public static function exportBatchZip(array $articles, array $sellerProfile): string
    {
        if (!class_exists('ZipArchive')) {
            throw new RuntimeException('PHP-Erweiterung zip (ZipArchive) nicht verfügbar.');
        }
        $resolvedAll = [];
        $totalBytes = 0;
        foreach ($articles as $art) {
            $v = self::resolveAndVerifyArticlePhotos($art, false);
            foreach ($v['files'] as $item) {
                $totalBytes += (int)filesize($item['path']);
            }
            $resolvedAll[] = ['article' => $art, 'verified' => $v];
        }

        $dataDir = Config::getDataDir();
        $free = @disk_free_space($dataDir);
        if ((is_float($free) || is_int($free)) && $free < ($totalBytes + 8 * 1024 * 1024)) {
            throw new DomainException('Unzureichender freier Speicherplatz für Sammel-ZIP.');
        }

        Storage::cleanupStaleTmp();
        $tmpZip = $dataDir . '/tmp/export_batch_' . bin2hex(random_bytes(8)) . '.zip';
        $zip = new ZipArchive();
        if ($zip->open($tmpZip, ZipArchive::CREATE | ZipArchive::OVERWRITE) !== true) {
            throw new RuntimeException('Sammel-ZIP konnte nicht erstellt werden.');
        }

        try {
            $usedFolders = [];
            foreach ($resolvedAll as $idx => $entry) {
                $art = $entry['article'];
                $v = $entry['verified'];
                $baseFolder = self::slugify((string)($art['fields']['title'] ?? ''), 'artikel-' . ($idx + 1));
                $folder = $baseFolder;
                $n = 2;
                while (isset($usedFolders[$folder])) {
                    $folder = $baseFolder . '-' . $n++;
                }
                $usedFolders[$folder] = true;

                $promptText = PromptBuilder::buildChatGptPrompt($art, $sellerProfile, $v['manifest']);
                $dossierHtml = PromptBuilder::buildDossierHtml($art, $sellerProfile, $v['manifest'], null);

                self::assertZipOk($zip->addFromString($folder . '/01-chatgpt-briefing.txt', $promptText), "addFromString:{$folder}/prompt");
                self::assertZipOk($zip->addFromString($folder . '/artikel-dossier.html', $dossierHtml), "addFromString:{$folder}/dossier");

                foreach ($v['files'] as $item) {
                    $fname = $item['manifest']['filename'];
                    self::assertZipOk($zip->addFile($item['path'], $folder . '/' . $fname), "addFile:{$folder}/{$fname}");
                }
            }

            self::assertZipOk($zip->close(), 'close');
            return $tmpZip;
        } catch (Throwable $e) {
            @$zip->close();
            @unlink($tmpZip);
            throw $e;
        }
    }

    private static function readZipEntryBounded(ZipArchive $zip, int $index, int $maxBytes): string
    {
        $fp = $zip->getStreamIndex($index);
        if (!$fp) {
            throw new RuntimeException('ZIP-Eintrag konnte nicht geöffnet werden.');
        }
        $buf = '';
        $readTotal = 0;
        try {
            while (!feof($fp)) {
                $chunk = fread($fp, 65536);
                if ($chunk === false) {
                    throw new RuntimeException('Fehler beim Lesen aus ZIP-Archiv.');
                }
                $readTotal += strlen($chunk);
                if ($readTotal > $maxBytes) {
                    throw new RuntimeException('Archiv-Eintrag überschreitet das zulässige Entpack-Limit (ZIP-Bomb-Schutz).');
                }
                $buf .= $chunk;
            }
        } finally {
            fclose($fp);
        }
        return $buf;
    }

    private static function streamZipEntryToFile(ZipArchive $zip, int $index, string $destPath, int $maxBytes, int &$runningTotal): int
    {
        $fp = $zip->getStreamIndex($index);
        if (!$fp) {
            throw new RuntimeException('ZIP-Eintrag konnte nicht geöffnet werden.');
        }
        $out = fopen($destPath, 'wb');
        if (!$out) {
            fclose($fp);
            throw new RuntimeException('Temporäre Zieldatei fehlgeschlagen.');
        }
        $entryBytes = 0;
        try {
            while (!feof($fp)) {
                $chunk = fread($fp, 65536);
                if ($chunk === false) {
                    throw new RuntimeException('Lesefehler im Archiv.');
                }
                $len = strlen($chunk);
                $entryBytes += $len;
                $runningTotal += $len;
                if ($entryBytes > self::MAX_SINGLE_FILE || $runningTotal > self::MAX_TOTAL_UNCOMPRESSED) {
                    throw new RuntimeException('Entpacktes Archiv überschreitet Sicherheitslimit (500 MB gesamt / 64 MB pro Datei).');
                }
                fwrite($out, $chunk);
            }
        } finally {
            fclose($fp);
            fclose($out);
        }
        return $entryBytes;
    }

    public static function stageImport(string $filePath, string $originalName, array $baseline): array
    {
        Storage::cleanupStaleTmp();
        $dataDir = Config::getDataDir();
        $stageId = 'stg_' . bin2hex(random_bytes(8));
        $stageDir = $dataDir . '/tmp/' . $stageId;
        mkdir($stageDir . '/media', 0750, true);

        try {
            $ext = strtolower(pathinfo($originalName, PATHINFO_EXTENSION));
            $head = file_get_contents($filePath, false, null, 0, 16) ?: '';
            $isZip = str_starts_with($head, "PK\x03\x04") || in_array($ext, ['listingpack', 'zip'], true);
            $currentState = $baseline['state'];
            $damageFingerprint = $baseline['damageFingerprint'];
            if ($damageFingerprint !== null && !$isZip) {
                throw new InvalidArgumentException('Für die Rettung ist ein vollständiges Listingpack mit Medien erforderlich.');
            }

            $importedState = null;
            $stagedMediaIndex = [];
            $sourceFormat = 'v2-json';

            if ($isZip) {
                $sourceFormat = 'listingpack-zip';
                if (!class_exists('ZipArchive')) {
                    throw new RuntimeException('ZIP-Import erfordert PHP ZipArchive.');
                }
                $zip = new ZipArchive();
                if ($zip->open($filePath) !== true) {
                    throw new RuntimeException('ZIP-/Listingpack-Archiv konnte nicht geöffnet werden.');
                }
                try {
                    if ($zip->numFiles > self::MAX_ENTRIES) {
                        throw new RuntimeException('Archiv enthält zu viele Einträge.');
                    }
                    $entryMap = [];
                    for ($i = 0; $i < $zip->numFiles; $i++) {
                        $stat = $zip->statIndex($i);
                        $name = (string)($stat['name'] ?? '');
                        if (!Security::isSafeArchivePath($name)) {
                            throw new RuntimeException("Unsicherer Archivpfad abgelehnt: {$name}");
                        }
                        if (str_ends_with($name, '/')) {
                            continue;
                        }
                        $entryMap[$name] = $i;
                    }

                    // Strict manifest + workspace + media-index validation (LD201-012)
                    if (!isset($entryMap['manifest.json'], $entryMap['workspace.json'], $entryMap['media-index.json'])) {
                        throw new RuntimeException('Unvollständiges Listingpack-Archiv: manifest.json, workspace.json oder media-index.json fehlt.');
                    }

                    $mRaw = self::readZipEntryBounded($zip, $entryMap['manifest.json'], 2 * 1024 * 1024);
                    $manifest = json_decode($mRaw, true);
                    if (!is_array($manifest) || ($manifest['format'] ?? '') !== 'listing-desk-pack' || !is_array($manifest['checksums'] ?? null)) {
                        throw new RuntimeException('Ungültiges oder manipuliertes Listingpack-Manifest.');
                    }

                    $wsRaw = self::readZipEntryBounded($zip, $entryMap['workspace.json'], 32 * 1024 * 1024);
                    $expWsSha = (string)($manifest['checksums']['workspace.json'] ?? '');
                    if ($expWsSha === '' || !hash_equals($expWsSha, hash('sha256', $wsRaw))) {
                        throw new RuntimeException('Integritätsprüfung fehlgeschlagen: workspace.json Prüfsumme stimmt nicht.');
                    }
                    $wsDecoded = json_decode($wsRaw, true);
                    if (!is_array($wsDecoded)) {
                        throw new RuntimeException('workspace.json ist kein gültiges JSON.');
                    }
                    $importedState = Schema::normalizeState($wsDecoded);

                    $miRaw = self::readZipEntryBounded($zip, $entryMap['media-index.json'], 8 * 1024 * 1024);
                    $expMiSha = (string)($manifest['checksums']['media-index.json'] ?? '');
                    if ($expMiSha === '' || !hash_equals($expMiSha, hash('sha256', $miRaw))) {
                        throw new RuntimeException('Integritätsprüfung fehlgeschlagen: media-index.json Prüfsumme stimmt nicht.');
                    }
                    $rawMediaIndex = json_decode($miRaw, true);
                    if (!is_array($rawMediaIndex)) {
                        throw new RuntimeException('media-index.json beschädigt.');
                    }

                    $runningBytes = strlen($wsRaw) + strlen($miRaw);
                    foreach ($rawMediaIndex as $mid => $rec) {
                        $cleanMid = Security::sanitizeId((string)$mid);
                        if ($cleanMid === null || !is_array($rec)) {
                            throw new RuntimeException('Ungültiger Eintrag in media-index.json.');
                        }
                        $origArc = 'media/' . basename((string)($rec['origFile'] ?? ''));
                        if (!isset($entryMap[$origArc])) {
                            throw new RuntimeException("Fehlende Mediendatei im Archiv: {$origArc}");
                        }
                        $localOrig = bin2hex(random_bytes(16)) . '.dat';
                        self::streamZipEntryToFile($zip, $entryMap[$origArc], $stageDir . '/media/' . $localOrig, self::MAX_SINGLE_FILE, $runningBytes);
                        $expMediaSha = (string)($manifest['checksums'][$origArc] ?? '');
                        $actMediaSha = hash_file('sha256', $stageDir . '/media/' . $localOrig);
                        if ($expMediaSha === '' || !hash_equals($expMediaSha, $actMediaSha)) {
                            throw new RuntimeException("Integritätsprüfung fehlgeschlagen für Mediendatei {$origArc}.");
                        }

                        $role = (($rec['role'] ?? '') === 'receipt') ? 'receipt' : ((($rec['role'] ?? '') === 'photo') ? 'photo' : '');
                        if ($role === '') {
                            throw new RuntimeException("Ungültige Medienrolle für {$cleanMid}.");
                        }
                        // The original name is a display label. V1.1 kept it after re-encoding photos to JPEG.
                        $vInfo = Security::validateMediaFile($stageDir . '/media/' . $localOrig, '', $role);

                        $localThumb = '';
                        $thumbFile = (string)($rec['thumbFile'] ?? '');
                        $thumbArc = 'media/' . basename($thumbFile);
                        // V2.0.2 could emit a stale thumbnail name without a ZIP entry or checksum.
                        if ($thumbFile !== '' && (isset($entryMap[$thumbArc]) || isset($manifest['checksums'][$thumbArc]))) {
                            if (!isset($entryMap[$thumbArc])) {
                                throw new RuntimeException("Fehlende Thumbnail-Datei im Archiv: {$thumbArc}");
                            }
                            $candThumb = bin2hex(random_bytes(16)) . '.thumb.dat';
                            self::streamZipEntryToFile($zip, $entryMap[$thumbArc], $stageDir . '/media/' . $candThumb, 8 * 1024 * 1024, $runningBytes);
                            $expThumbSha = (string)($manifest['checksums'][$thumbArc] ?? '');
                            if ($expThumbSha === '' || !hash_equals($expThumbSha, hash_file('sha256', $stageDir . '/media/' . $candThumb))) {
                                throw new RuntimeException("Integritätsprüfung fehlgeschlagen für Thumbnail {$thumbArc}.");
                            }
                            Security::validateMediaFile($stageDir . '/media/' . $candThumb, 'thumb.jpg', 'photo');
                            $localThumb = $candThumb;
                        }

                        $stagedMediaIndex[$cleanMid] = [
                            'id' => $cleanMid,
                            'role' => $role,
                            'origName' => (string)($rec['origName'] ?? 'datei.jpg'),
                            'mime' => $vInfo['mime'],
                            'kind' => $vInfo['kind'],
                            'ext' => $vInfo['ext'],
                            'size' => $vInfo['size'],
                            'sha256' => $actMediaSha,
                            'origFile' => $localOrig,
                            'thumbFile' => $localThumb,
                            'createdAt' => (string)($rec['createdAt'] ?? gmdate('c'))
                        ];
                    }

                    // Validate that every photo/receipt reference in imported state matches staged media & role!
                    Storage::validateStateMediaReferences($importedState, $stagedMediaIndex, $stageDir . '/media');
                } finally {
                    $zip->close();
                }
            } else {
                $fSize = filesize($filePath);
                if ($fSize === false || $fSize <= 0 || $fSize > self::MAX_V1_JSON_BYTES) {
                    throw new RuntimeException('JSON-Datei ist leer oder überschreitet das 64-MB-Limit.');
                }
                $rawJson = file_get_contents($filePath);
                if (!is_string($rawJson) || $rawJson === '') {
                    throw new RuntimeException('JSON-Datei ist leer.');
                }
                $decoded = json_decode($rawJson, true);
                if (!is_array($decoded) || !Security::safeKeys($decoded)) {
                    throw new RuntimeException('Ungültige JSON-Importdatei.');
                }

                if (($decoded['format'] ?? '') === 'listing-desk' && (int)($decoded['version'] ?? 0) === 1 && is_array($decoded['records'] ?? null)) {
                    $sourceFormat = 'v1.1-json';
                    $profile = $currentState['sellerProfile'] ?? Schema::defaultSellerProfile();
                    $convertedArticles = [];
                    foreach ($decoded['records'] as $v1Rec) {
                        if (!is_array($v1Rec)) {
                            continue;
                        }
                        $v1Photos = is_array($v1Rec['photos'] ?? null) ? $v1Rec['photos'] : [];
                        if (count($v1Photos) > Schema::MAX_PHOTOS_PER_ARTICLE) {
                            throw new RuntimeException('v1.1-Artikel überschreitet das Limit von ' . Schema::MAX_PHOTOS_PER_ARTICLE . ' Fotos.');
                        }
                        $extractedPhotos = [];
                        foreach ($v1Photos as $idx => $p) {
                            if (!is_array($p) || empty($p['data']) || !is_string($p['data'])) {
                                throw new RuntimeException('Ungültiges Foto-Objekt im v1.1-Datensatz.');
                            }
                            if (!preg_match('/^data:(image\/(?:jpeg|png|webp|gif));base64,([A-Za-z0-9+\/=]+)$/', $p['data'], $m)) {
                                throw new RuntimeException('Nicht unterstützte Data-URL im v1.1-Foto.');
                            }
                            $bin = base64_decode($m[2], true);
                            if ($bin === false || strlen($bin) === 0) {
                                throw new RuntimeException('Fehlerhafte Base64-Fotodaten im v1.1-Backup.');
                            }
                            $mimeToExt = ['image/jpeg' => 'jpg', 'image/png' => 'png', 'image/webp' => 'webp', 'image/gif' => 'gif'];
                            $expectedExt = $mimeToExt[$m[1]] ?? 'jpg';
                            $origName = mb_substr((string)($p['name'] ?? ('foto.' . $expectedExt)), 0, 250);
                            $safeFilename = preg_replace('/\.[^.]+$/', '', $origName) . '.' . $expectedExt;

                            $mid = 'med_v1_' . bin2hex(random_bytes(6));
                            $fname = bin2hex(random_bytes(16)) . '.dat';
                            file_put_contents($stageDir . '/media/' . $fname, $bin);
                            $vInfo = Security::validateMediaFile($stageDir . '/media/' . $fname, $safeFilename, 'photo');
                            $stagedMediaIndex[$mid] = [
                                'id' => $mid,
                                'role' => 'photo',
                                'origName' => $origName,
                                'mime' => $vInfo['mime'],
                                'kind' => 'image',
                                'ext' => $vInfo['ext'],
                                'size' => $vInfo['size'],
                                'sha256' => hash('sha256', $bin),
                                'origFile' => $fname,
                                'thumbFile' => '',
                                'createdAt' => gmdate('c')
                            ];
                            $extractedPhotos[] = [
                                'id' => 'ph_' . bin2hex(random_bytes(5)),
                                'mediaId' => $mid,
                                'name' => $origName,
                                'note' => mb_substr((string)($p['note'] ?? ''), 0, 2000),
                                'tag' => $idx === 0 ? 'Titelbild' : 'Sonstiges',
                                'isCover' => $idx === 0,
                                'piiChecked' => false,
                                'width' => 0,
                                'height' => 0,
                                'origWidth' => 0,
                                'origHeight' => 0,
                                'bytes' => strlen($bin),
                                'addedAt' => gmdate('c')
                            ];
                        }
                        $convertedArticles[] = Schema::convertV1Record($v1Rec, $profile, $extractedPhotos);
                    }
                    $importedState = Schema::createInitialState();
                    $importedState['sellerProfile'] = $profile;
                    $importedState['templates'] = $currentState['templates'] ?? Schema::defaultTemplates();
                    $importedState['articles'] = $convertedArticles;
                } else {
                    $candidate = is_array($decoded['state'] ?? null) ? $decoded['state'] : $decoded;
                    if (!is_array($candidate['articles'] ?? null) && !isset($candidate['sellerProfile'])) {
                        throw new RuntimeException('Unbekanntes JSON-Format. Erwartet Listing-Desk v1.1 oder V2 Backup.');
                    }
                    $importedState = Schema::normalizeState($candidate);
                    // Metadata-only JSON may only merge articles without dangling media or against existing media
                    Storage::validateStateMediaReferences($importedState, Storage::readMediaIndex(), Config::getDataDir() . '/media');
                }
            }

            $existingIds = [];
            foreach (($currentState['articles'] ?? []) as $a) {
                $existingIds[(string)$a['id']] = true;
            }
            $newCount = 0;
            $overlapCount = 0;
            $previewTitles = [];
            foreach (($importedState['articles'] ?? []) as $a) {
                if (isset($existingIds[(string)$a['id']])) {
                    $overlapCount++;
                } else {
                    $newCount++;
                }
                if (count($previewTitles) < 12) {
                    $previewTitles[] = trim((string)($a['fields']['title'] ?? '')) ?: 'Unbenannter Artikel';
                }
            }

            $stagedPayload = [
                'stageId' => $stageId,
                'baseRevision' => $baseline['revision'],
                'sourceFormat' => $sourceFormat,
                'createdAt' => gmdate('c'),
                'damageFingerprint' => $damageFingerprint,
                'state' => $importedState,
                'mediaIndex' => $stagedMediaIndex
            ];
            Storage::atomicWrite($stageDir . '/staged.json', json_encode($stagedPayload, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_THROW_ON_ERROR));

            return [
                'stageId' => $stageId,
                'baseRevision' => $baseline['revision'],
                'sourceFormat' => $sourceFormat,
                'importedArticles' => count($importedState['articles'] ?? []),
                'importedMedia' => count($stagedMediaIndex),
                'newArticles' => $newCount,
                'overlappingIds' => $overlapCount,
                'currentArticles' => count($currentState['articles'] ?? []),
                'previewTitles' => $previewTitles,
                'recoveryOnly' => $damageFingerprint !== null,
                'supportsReplace' => $sourceFormat !== 'v1.1-json'
            ];
        } catch (Throwable $e) {
            self::removeDirectory($stageDir);
            throw $e;
        }
    }

    public static function commitImport(string $stageId, string $mode = 'merge'): array
    {
        if (!preg_match('/^stg_[a-f0-9]{16}$/', $stageId)) {
            throw new InvalidArgumentException('Ungültige Stage-ID.');
        }
        if (!in_array($mode, ['merge', 'replace'], true)) {
            throw new InvalidArgumentException('Ungültiger Import-Modus.');
        }

        $dataDir = Config::getDataDir();
        $stageDir = $dataDir . '/tmp/' . $stageId;
        $stagedFile = $stageDir . '/staged.json';
        if (!is_file($stagedFile)) {
            throw new RuntimeException('Import-Staging nicht gefunden oder abgelaufen.');
        }
        $staged = json_decode((string)file_get_contents($stagedFile), true);
        if (!is_array($staged) || !is_array($staged['state'] ?? null)) {
            throw new RuntimeException('Staging-Daten beschädigt.');
        }

        $importedState = Schema::normalizeState($staged['state']);
        $stagedMedia = is_array($staged['mediaIndex'] ?? null) ? $staged['mediaIndex'] : [];
        $current = Storage::readRestoreBaseline();
        $rescue = $current['damageFingerprint'] !== null;
        if (($staged['baseRevision'] ?? null) !== $current['revision']
            || ($staged['damageFingerprint'] ?? null) !== $current['damageFingerprint']) {
            throw new RangeException('Der Serverstand hat sich geändert. Bitte Importdatei erneut prüfen.');
        }
        if ($mode === 'replace' && ($staged['sourceFormat'] ?? '') === 'v1.1-json') {
            throw new InvalidArgumentException('V1.1-Daten können nur zusammengeführt werden.');
        }
        if ($rescue && ($mode !== 'replace' || ($staged['sourceFormat'] ?? '') !== 'listingpack-zip')) {
            throw new InvalidArgumentException('Beschädigte Arbeitsstände können nur durch ein geprüftes Listingpack ersetzt werden.');
        }
        $curState = $current['state'];

        Storage::beginTransaction(true, $rescue);
        try {
            $mediaIndex = Storage::readMediaIndex();
            $mediaDir = $dataDir . '/media';
            $mediaIdRemap = [];

            foreach ($stagedMedia as $oldMid => $rec) {
                $srcOrig = $stageDir . '/media/' . ($rec['origFile'] ?? '');
                if (!is_file($srcOrig)) {
                    throw new RuntimeException("Gestagte Mediendatei fehlt: {$oldMid}");
                }
                $sha = (string)($rec['sha256'] ?? '');
                if ($sha === '' || !Storage::mediaHasChecksum($srcOrig, $sha)) {
                    throw new RuntimeException('Gestagte Mediendatei beschädigt. Bitte neu importieren.');
                }
                $foundExisting = null;
                foreach ($mediaIndex as $exId => $exRec) {
                    $existingFile = (string)($exRec['origFile'] ?? '');
                    if ($sha === '' || ($exRec['sha256'] ?? '') !== $sha
                        || ($exRec['role'] ?? 'photo') !== ($rec['role'] ?? 'photo')
                        || !preg_match('/^[a-f0-9]+\.dat$/D', $existingFile)) {
                        continue;
                    }
                    $existingPath = $mediaDir . '/' . $existingFile;
                    if (!Storage::mediaHasChecksum($existingPath, $sha)) {
                        // Keep the immutable ID referenced by older checkpoints.
                        Storage::repairMediaFile($srcOrig, $existingPath, $sha);
                    }
                    $foundExisting = $exId;
                    break;
                }
                if ($foundExisting !== null) {
                    $mediaIdRemap[$oldMid] = $foundExisting;
                    continue;
                }

                $targetMid = isset($mediaIndex[$oldMid]) ? ('med_' . bin2hex(random_bytes(6))) : $oldMid;
                $newOrigFile = bin2hex(random_bytes(16)) . '.dat';
                Storage::repairMediaFile($srcOrig, $mediaDir . '/' . $newOrigFile, $sha);

                $newThumbFile = '';
                if (!empty($rec['thumbFile']) && is_file($stageDir . '/media/' . $rec['thumbFile'])) {
                    $candThumb = bin2hex(random_bytes(16)) . '.thumb.dat';
                    $sourceThumb = $stageDir . '/media/' . $rec['thumbFile'];
                    $thumbSha = hash_file('sha256', $sourceThumb);
                    if (!is_string($thumbSha)) throw new RuntimeException('Thumbnail nicht lesbar.');
                    Storage::repairMediaFile($sourceThumb, $mediaDir . '/' . $candThumb, $thumbSha);
                    $newThumbFile = $candThumb;
                }
                $rec['id'] = $targetMid;
                $rec['origFile'] = $newOrigFile;
                $rec['thumbFile'] = $newThumbFile;
                $mediaIndex[$targetMid] = $rec;
                $mediaIdRemap[$oldMid] = $targetMid;
            }
            Storage::writeMediaIndex($mediaIndex);
            ld2_test_crash_if('after_media_index_before_state');

            foreach ($importedState['articles'] as &$art) {
                foreach ($art['photos'] as &$p) {
                    if (isset($mediaIdRemap[$p['mediaId']])) {
                        $p['mediaId'] = $mediaIdRemap[$p['mediaId']];
                    }
                }
                unset($p);
                foreach ($art['receipts'] as &$rc) {
                    if (isset($mediaIdRemap[$rc['mediaId']])) {
                        $rc['mediaId'] = $mediaIdRemap[$rc['mediaId']];
                    }
                }
                unset($rc);
            }
            unset($art);

            if ($mode === 'replace') {
                $finalState = $importedState;
            } else {
                $finalState = $curState;
                $existingIds = [];
                foreach ($finalState['articles'] as $ea) {
                    $existingIds[(string)$ea['id']] = true;
                }
                foreach ($importedState['articles'] as $ia) {
                    if (isset($existingIds[(string)$ia['id']])) {
                        $ia['id'] = 'art_' . bin2hex(random_bytes(6));
                        $ia['fields']['title'] = trim((string)($ia['fields']['title'] ?? '') ?: 'Unbenannter Artikel') . ' (Import)';
                    }
                    $existingIds[(string)$ia['id']] = true;
                    $finalState['articles'][] = $ia;
                }
                $tplIds = [];
                foreach ($finalState['templates'] as $t) {
                    $tplIds[(string)$t['id']] = true;
                }
                foreach ($importedState['templates'] as $it) {
                    if (!isset($tplIds[(string)$it['id']])) {
                        $finalState['templates'][] = $it;
                    }
                }
            }

            if (!Storage::verifyMediaIntegrity($finalState, false)['ok']) {
                throw new DomainException('Import blockiert: Medienintegrität fehlgeschlagen.');
            }
            $res = Storage::writeState($finalState, $current['revision'], false, 'import-commit', $rescue);
            if (empty($res['ok'])) {
                throw new RangeException('Der Serverstand hat sich geändert. Bitte Importdatei erneut prüfen.');
            }
            Storage::finishTransaction();
            self::removeDirectory($stageDir);
            try {
                Storage::garbageCollectMedia($finalState, false, 3600);
            } catch (Throwable) {
                error_log('Listing Desk: Medienbereinigung nach Import fehlgeschlagen.');
            }

            return [
                'ok' => true,
                'revision' => $res['revision'],
                'updated' => $res['updated'],
                'state' => Schema::normalizeState($finalState)
            ];
        } catch (Throwable $e) {
            Storage::recoverInterruptedTransaction();
            throw $e;
        }
    }
}
