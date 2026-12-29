<?php
declare(strict_types=1);

if (!defined('LD2_APP')) {
    http_response_code(403);
    exit('Forbidden');
}

final class StateCorruptedException extends RuntimeException {}

final class Storage
{
    private const MAX_RECOVERY_POINTS = 15;
    private static int $txDepth = 0;

    public static function ensureDirectories(string $dataDir): void
    {
        $subDirs = ['media', 'recovery', 'checkpoints', 'security', 'sessions', 'tmp', 'tmp/chunks', 'backups'];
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
        $ht = $dataDir . '/.htaccess';
        if (!is_file($ht)) {
            file_put_contents($ht, "<IfModule mod_authz_core.c>\n  Require all denied\n</IfModule>\n<IfModule !mod_authz_core.c>\n  Order allow,deny\n  Deny from all\n</IfModule>\n");
        }
    }

    public static function atomicWrite(string $path, string $content): void
    {
        $dir = dirname($path);
        if (!is_dir($dir)) {
            mkdir($dir, 0750, true);
        }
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

    private static function journalPath(): string
    {
        return Config::getDataDir() . '/transaction.pending.json';
    }

    public static function beginTransaction(bool $includeMedia = false, bool $allowDamagedState = false): void
    {
        if (self::$txDepth > 0) {
            self::$txDepth++;
            return;
        }
        $dir = Config::getDataDir();
        if (is_file(self::journalPath())) {
            throw new RuntimeException('Vorherige Transaktion nicht abgeschlossen.');
        }
        $files = ['state.json', 'meta.json'];
        if ($includeMedia) {
            $files[] = 'media-index.json';
        }
        $before = [];
        foreach ($files as $name) {
            $path = $dir . '/' . $name;
            if ($allowDamagedState && $name !== 'media-index.json' && !file_exists($path)) {
                $before[$name] = null;
                continue;
            }
            $raw = file_get_contents($path);
            if (!is_string($raw)) {
                throw new RuntimeException("Transaktionssicherung fehlgeschlagen ({$name}).");
            }
            $before[$name] = $allowDamagedState ? ['base64' => base64_encode($raw)] : $raw;
        }
        self::atomicWrite(self::journalPath(), json_encode($before, JSON_THROW_ON_ERROR));
        self::$txDepth = 1;
    }

    public static function finishTransaction(): void
    {
        if (self::$txDepth > 1) {
            self::$txDepth--;
            return;
        }
        self::$txDepth = 0;
        if (is_file(self::journalPath()) && !unlink(self::journalPath())) {
            throw new RuntimeException('Transaktion konnte nicht abgeschlossen werden.');
        }
    }

    public static function recoverInterruptedTransaction(): void
    {
        self::$txDepth = 0;
        if (!is_file(self::journalPath())) {
            return;
        }
        $before = json_decode((string)file_get_contents(self::journalPath()), true, 512, JSON_THROW_ON_ERROR);
        if (!is_array($before) || !array_key_exists('state.json', $before) || !array_key_exists('meta.json', $before)) {
            throw new RuntimeException('Transaktionsjournal beschädigt.');
        }
        $dir = Config::getDataDir();
        foreach ($before as $name => $raw) {
            if (!in_array($name, ['state.json', 'meta.json', 'media-index.json'], true)) {
                throw new RuntimeException('Transaktionsjournal ungültig.');
            }
            $path = $dir . '/' . $name;
            if ($raw === null && $name !== 'media-index.json') {
                if (file_exists($path) && !unlink($path)) {
                    throw new RuntimeException('Transaktionsdatei konnte nicht zurückgesetzt werden.');
                }
                continue;
            }
            if (is_array($raw) && is_string($raw['base64'] ?? null)) {
                $raw = base64_decode($raw['base64'], true);
            }
            if (!is_string($raw)) {
                throw new RuntimeException('Transaktionsjournal ungültig.');
            }
            self::atomicWrite($path, $raw);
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
        $initial = Schema::createInitialState();
        $json = json_encode($initial, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
        self::atomicWrite($statePath, $json);
        self::atomicWrite($dataDir . '/meta.json', json_encode([
            'revision' => 1,
            'updated' => gmdate('c'),
            'sha256' => hash('sha256', $json)
        ], JSON_PRETTY_PRINT));
        self::atomicWrite($dataDir . '/media-index.json', '{}');
    }

    /**
     * Verifies that every mediaId referenced in state exists in $mediaIndex, on disk, and matches its declared role.
     */
    public static function validateStateMediaReferences(array $state, ?array $mediaIndex = null, ?string $mediaDir = null): void
    {
        $index = $mediaIndex ?? self::readMediaIndex();
        $dir = $mediaDir ?? (Config::getDataDir() . '/media');

        foreach (($state['articles'] ?? []) as $art) {
            $artId = (string)($art['id'] ?? 'unbekannt');
            foreach (($art['photos'] ?? []) as $p) {
                $mid = (string)($p['mediaId'] ?? '');
                if ($mid === '' || !isset($index[$mid])) {
                    throw new DomainException("Fehlende Foto-Referenz {$mid} in Artikel {$artId}.");
                }
                $rec = $index[$mid];
                if (($rec['role'] ?? '') !== 'photo' || ($rec['kind'] ?? '') !== 'image') {
                    throw new DomainException("MEDIA_ROLE_MISMATCH: Medium {$mid} hat Rolle '" . ($rec['role'] ?? '?') . "' und darf nicht als Produktfoto verwendet werden.");
                }
                $orig = (string)($rec['origFile'] ?? '');
                if ($orig === '' || !is_file($dir . '/' . $orig)) {
                    throw new DomainException("Physische Fotodatei fehlt für Medium {$mid}.");
                }
            }
            foreach (($art['receipts'] ?? []) as $rc) {
                $mid = (string)($rc['mediaId'] ?? '');
                if ($mid === '' || !isset($index[$mid])) {
                    throw new DomainException("Fehlende Beleg-Referenz {$mid} in Artikel {$artId}.");
                }
                $rec = $index[$mid];
                if (($rec['role'] ?? '') !== 'receipt') {
                    throw new DomainException("MEDIA_ROLE_MISMATCH: Medium {$mid} hat Rolle '" . ($rec['role'] ?? '?') . "' statt 'receipt'.");
                }
                $orig = (string)($rec['origFile'] ?? '');
                if ($orig === '' || !is_file($dir . '/' . $orig)) {
                    throw new DomainException("Physische Belegdatei fehlt für Medium {$mid}.");
                }
            }
        }
    }

    public static function readState(): array
    {
        $dataDir = Config::getDataDir();
        $lockFp = fopen($dataDir . '/state.lock', 'c+');
        if ($lockFp === false) {
            throw new RuntimeException('State-Lock konnte nicht geöffnet werden.');
        }
        try {
            if (!flock($lockFp, LOCK_SH)) {
                throw new RuntimeException('Dateisperre nicht verfügbar.');
            }
            $statePath = $dataDir . '/state.json';
            $metaPath = $dataDir . '/meta.json';
            $raw = is_file($statePath) ? file_get_contents($statePath) : false;
            if (!is_string($raw) || $raw === '') {
                throw new StateCorruptedException('STATE_CORRUPTED: Arbeitsstand fehlt. Wiederherstellung erforderlich.');
            }
            $metaRaw = is_file($metaPath) ? file_get_contents($metaPath) : false;
            $meta = is_string($metaRaw) ? json_decode($metaRaw, true) : null;
            if (!is_array($meta) || empty($meta['sha256']) || !is_string($meta['sha256'])) {
                throw new StateCorruptedException('STATE_CORRUPTED: Metadaten (meta.json) fehlen oder sind ungültig.');
            }
            $actualSha = hash('sha256', $raw);
            if (!hash_equals((string)$meta['sha256'], $actualSha)) {
                throw new StateCorruptedException('STATE_CORRUPTED: SHA-256-Prüfsumme von state.json stimmt nicht mit meta.json überein.');
            }

            $decoded = json_decode($raw, true);
            if (!is_array($decoded)) {
                throw new StateCorruptedException('STATE_CORRUPTED: Arbeitsstand beschädigt (ungültiges JSON).');
            }
            $state = Schema::normalizeState($decoded);
            $rev = max(1, (int)($meta['revision'] ?? 1));
            $updated = (string)($meta['updated'] ?? gmdate('c'));
            return [
                'revision' => $rev,
                'updated' => $updated,
                'sha256' => $actualSha,
                'state' => $state
            ];
        } finally {
            flock($lockFp, LOCK_UN);
            fclose($lockFp);
        }
    }

    public static function readRestoreBaseline(): array
    {
        try {
            return self::readState() + ['damageFingerprint' => null];
        } catch (StateCorruptedException) {
            $dir = Config::getDataDir();
            $hashes = [];
            foreach (['state.json', 'meta.json'] as $name) {
                $path = $dir . '/' . $name;
                $hash = file_exists($path) ? @hash_file('sha256', $path) : 'missing';
                if ($hash === false) {
                    throw new RuntimeException('Beschädigter Arbeitsstand kann nicht sicher gesichert werden.');
                }
                $hashes[] = $hash;
            }
            return [
                'revision' => self::readCurrentRevisionFromMeta(),
                'state' => Schema::createInitialState(),
                'damageFingerprint' => hash('sha256', implode(':', $hashes))
            ];
        }
    }

    public static function writeState(array $incomingState, int $expectedRevision, bool $force = false, string $reason = 'autosave', bool $recoverDamagedState = false): array
    {
        $dataDir = Config::getDataDir();
        $lockFp = fopen($dataDir . '/state.lock', 'c+');
        if ($lockFp === false) {
            throw new RuntimeException('State-Lock konnte nicht geöffnet werden.');
        }
        try {
            if (!flock($lockFp, LOCK_EX)) {
                throw new RuntimeException('Exklusive Dateisperre nicht verfügbar.');
            }
            $statePath = $dataDir . '/state.json';
            $metaPath = $dataDir . '/meta.json';
            $currentMeta = is_file($metaPath) ? (json_decode((string)file_get_contents($metaPath), true) ?: []) : ['revision' => 1];
            $currentRev = max(1, (int)($currentMeta['revision'] ?? 1));

            if ($expectedRevision !== $currentRev) {
                $curRaw = is_file($statePath) ? (string)file_get_contents($statePath) : '{}';
                $curDecoded = json_decode($curRaw, true) ?: [];
                return [
                    'ok' => false,
                    'conflict' => true,
                    'expectedRevision' => $expectedRevision,
                    'serverRevision' => $currentRev,
                    'serverUpdated' => (string)($currentMeta['updated'] ?? ''),
                    'serverState' => Schema::normalizeState($curDecoded)
                ];
            }

            $normalized = Schema::normalizeState($incomingState);
            self::validateStateMediaReferences($normalized);

            $newJson = json_encode($normalized, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_THROW_ON_ERROR);
            $newRev = $recoverDamagedState
                ? max($currentRev + 1, (int)floor(microtime(true) * 1000))
                : $currentRev + 1;
            $now = gmdate('c');
            $sha = hash('sha256', $newJson);

            // Capture recovery snapshot only when existing state is intact JSON AND matches meta SHA-256
            if (!$recoverDamagedState && is_file($statePath)) {
                $prevRaw = (string)file_get_contents($statePath);
                $prevExpectedSha = (string)($currentMeta['sha256'] ?? '');
                if ($prevExpectedSha !== '' && hash_equals($prevExpectedSha, hash('sha256', $prevRaw)) && is_array(json_decode($prevRaw, true))) {
                    self::saveRecoveryPoint($dataDir, $currentRev, $prevRaw, $reason);
                }
            }

            self::beginTransaction(false, $recoverDamagedState);
            try {
                ld2_test_crash_if('after_journal_before_state');
                self::atomicWrite($statePath, $newJson);
                ld2_test_crash_if('after_state_before_meta');
                self::atomicWrite($metaPath, json_encode([
                    'revision' => $newRev,
                    'updated' => $now,
                    'sha256' => $sha
                ], JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE));
                ld2_test_crash_if('after_meta_before_finish');
                self::finishTransaction();
            } catch (Throwable $txErr) {
                self::recoverInterruptedTransaction();
                throw $txErr;
            }

            return [
                'ok' => true,
                'conflict' => false,
                'revision' => $newRev,
                'updated' => $now,
                'sha256' => $sha
            ];
        } finally {
            flock($lockFp, LOCK_UN);
            fclose($lockFp);
        }
    }

    private static function saveRecoveryPoint(string $dataDir, int $revision, string $rawStateJson, string $reason): void
    {
        $recDir = $dataDir . '/recovery';
        if (!is_dir($recDir)) {
            mkdir($recDir, 0750, true);
        }
        $existing = glob($recDir . '/rev-*.json') ?: [];
        $major = in_array($reason, ['conflict-override', 'restore', 'import-commit', 'checkpoint-restore', 'manual'], true);
        if (!$major && count($existing) > 0) {
            sort($existing);
            $latest = end($existing);
            if ($latest && (time() - (int)@filemtime($latest)) < 30) {
                return;
            }
        }
        $stamp = gmdate('Ymd-His');
        $fname = sprintf('%s/rev-%06d-%s-%s.json', $recDir, $revision, $stamp, preg_replace('/[^a-z0-9_-]/i', '', $reason) ?: 'auto');
        self::atomicWrite($fname, $rawStateJson);

        $files = glob($recDir . '/rev-*.json') ?: [];
        sort($files);
        while (count($files) > self::MAX_RECOVERY_POINTS) {
            $old = array_shift($files);
            if ($old && is_file($old)) {
                @unlink($old);
            }
        }
    }

    public static function listRecoveryPoints(): array
    {
        $recDir = Config::getDataDir() . '/recovery';
        if (!is_dir($recDir)) {
            return [];
        }
        $files = glob($recDir . '/rev-*.json') ?: [];
        rsort($files);
        $out = [];
        foreach ($files as $f) {
            $base = basename($f);
            $rev = 0;
            $reason = 'auto';
            if (preg_match('/^rev-(\d+)-\d{8}-\d{6}-([^.]+)\.json$/', $base, $m)) {
                $rev = (int)$m[1];
                $reason = $m[2];
            }
            $data = json_decode((string)file_get_contents($f), true);
            $articleCount = is_array($data['articles'] ?? null) ? count($data['articles']) : 0;
            $out[] = [
                'id' => $base,
                'revision' => $rev,
                'reason' => $reason,
                'bytes' => (int)filesize($f),
                'articleCount' => $articleCount,
                'createdAt' => gmdate('c', (int)filemtime($f))
            ];
        }
        return $out;
    }

    private static function readCurrentRevisionFromMeta(): int
    {
        $metaPath = Config::getDataDir() . '/meta.json';
        $meta = is_file($metaPath) ? (json_decode((string)file_get_contents($metaPath), true) ?: []) : [];
        return max(1, (int)($meta['revision'] ?? 1));
    }

    public static function restoreRecoveryPoint(string $id, int $expectedRevision): array
    {
        if (!preg_match('/^rev-\d+-\d{8}-\d{6}-[A-Za-z0-9_-]+\.json$/', $id)) {
            throw new InvalidArgumentException('Ungültige Recovery-Point-ID.');
        }
        $path = Config::getDataDir() . '/recovery/' . $id;
        if (!is_file($path)) {
            throw new RuntimeException('Wiederherstellungspunkt nicht gefunden.');
        }
        $decoded = json_decode((string)file_get_contents($path), true);
        if (!is_array($decoded)) {
            throw new RuntimeException('Wiederherstellungspunkt ist beschädigt.');
        }
        $normalized = Schema::normalizeState($decoded);
        if (!self::verifyMediaIntegrity($normalized, false)['ok']) {
            throw new DomainException('Wiederherstellung blockiert: Medienintegrität fehlgeschlagen.');
        }
        if (self::readCurrentRevisionFromMeta() !== $expectedRevision) {
            throw new RangeException('Der Serverstand hat sich geändert. Bitte Wiederherstellung erneut bestätigen.');
        }
        $damaged = self::readRestoreBaseline()['damageFingerprint'] !== null;
        $res = self::writeState($normalized, $expectedRevision, false, 'restore', $damaged);
        return [
            'ok' => true,
            'revision' => $res['revision'],
            'updated' => $res['updated'],
            'state' => $normalized
        ];
    }

    public static function listCheckpoints(): array
    {
        $cpDir = Config::getDataDir() . '/checkpoints';
        if (!is_dir($cpDir)) {
            return [];
        }
        $files = glob($cpDir . '/cp-*.json') ?: [];
        rsort($files);
        $out = [];
        foreach ($files as $f) {
            $data = json_decode((string)file_get_contents($f), true);
            if (!is_array($data)) {
                continue;
            }
            $out[] = [
                'id' => basename($f, '.json'),
                'label' => (string)($data['label'] ?? 'Meilenstein'),
                'createdAt' => (string)($data['createdAt'] ?? ''),
                'articleCount' => is_array($data['state']['articles'] ?? null) ? count($data['state']['articles']) : 0,
                'bytes' => (int)filesize($f)
            ];
        }
        return $out;
    }

    public static function createCheckpoint(string $label): array
    {
        $label = trim(mb_substr($label, 0, 120)) ?: ('Sicherung ' . gmdate('Y-m-d H:i'));
        $cur = self::readState();
        $id = 'cp-' . gmdate('Ymd-His') . '-' . bin2hex(random_bytes(3));
        $payload = [
            'id' => $id,
            'label' => $label,
            'createdAt' => gmdate('c'),
            'revision' => $cur['revision'],
            'state' => $cur['state']
        ];
        $path = Config::getDataDir() . '/checkpoints/' . $id . '.json';
        self::atomicWrite($path, json_encode($payload, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_THROW_ON_ERROR));
        return [
            'id' => $id,
            'label' => $label,
            'createdAt' => $payload['createdAt'],
            'articleCount' => count($cur['state']['articles'] ?? [])
        ];
    }

    public static function restoreCheckpoint(string $id, int $expectedRevision): array
    {
        if (!preg_match('/^cp-\d{8}-\d{6}-[a-f0-9]{6}$/', $id)) {
            throw new InvalidArgumentException('Ungültige Checkpoint-ID.');
        }
        $path = Config::getDataDir() . '/checkpoints/' . $id . '.json';
        if (!is_file($path)) {
            throw new RuntimeException('Meilenstein nicht gefunden.');
        }
        $payload = json_decode((string)file_get_contents($path), true);
        if (!is_array($payload) || !is_array($payload['state'] ?? null)) {
            throw new RuntimeException('Meilenstein-Datei beschädigt.');
        }
        $normalized = Schema::normalizeState($payload['state']);
        if (!self::verifyMediaIntegrity($normalized, false)['ok']) {
            throw new DomainException('Wiederherstellung blockiert: Medienintegrität fehlgeschlagen.');
        }
        if (self::readCurrentRevisionFromMeta() !== $expectedRevision) {
            throw new RangeException('Der Serverstand hat sich geändert. Bitte Wiederherstellung erneut bestätigen.');
        }
        $damaged = self::readRestoreBaseline()['damageFingerprint'] !== null;
        $res = self::writeState($normalized, $expectedRevision, false, 'checkpoint-restore', $damaged);
        return [
            'ok' => true,
            'revision' => $res['revision'],
            'updated' => $res['updated'],
            'state' => $normalized
        ];
    }

    public static function deleteCheckpoint(string $id): void
    {
        if (!preg_match('/^cp-\d{8}-\d{6}-[a-f0-9]{6}$/', $id)) {
            throw new InvalidArgumentException('Ungültige Checkpoint-ID.');
        }
        $path = Config::getDataDir() . '/checkpoints/' . $id . '.json';
        if (is_file($path)) {
            @unlink($path);
        }
    }

    public static function readMediaIndex(): array
    {
        $path = Config::getDataDir() . '/media-index.json';
        if (!is_file($path)) {
            return [];
        }
        $data = json_decode((string)file_get_contents($path), true);
        return is_array($data) ? $data : [];
    }

    public static function writeMediaIndex(array $index): void
    {
        $path = Config::getDataDir() . '/media-index.json';
        $obj = count($index) === 0 ? new stdClass() : $index;
        self::atomicWrite($path, json_encode($obj, JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_THROW_ON_ERROR));
    }

    public static function mediaHasChecksum(string $path, string $sha256): bool
    {
        $actual = is_file($path) ? @hash_file('sha256', $path) : false;
        return is_string($actual) && hash_equals($sha256, $actual);
    }

    public static function repairMediaFile(string $source, string $destination, string $sha256): void
    {
        $tmp = $destination . '.' . bin2hex(random_bytes(8)) . '.tmp';
        try {
            if (!copy($source, $tmp) || !self::mediaHasChecksum($tmp, $sha256)) {
                throw new RuntimeException('Mediendatei konnte nicht mit geprüften Bytes repariert werden.');
            }
            @chmod($tmp, 0640);
            if (!rename($tmp, $destination)) {
                throw new RuntimeException('Reparierte Mediendatei konnte nicht aktiviert werden.');
            }
        } finally {
            if (is_file($tmp)) {
                @unlink($tmp);
            }
        }
    }

    public static function storeUploadedMedia(string $id, string $tmpOrig, string $origName, string $role = 'photo', ?string $tmpThumb = null): array
    {
        $cleanId = Security::sanitizeId($id);
        if ($cleanId === null) {
            throw new InvalidArgumentException('Ungültige Medien-ID.');
        }
        $info = Security::validateMediaFile($tmpOrig, $origName, $role);
        $dataDir = Config::getDataDir();
        $mediaDir = $dataDir . '/media';
        if (!is_dir($mediaDir)) {
            mkdir($mediaDir, 0750, true);
        }

        $lockFp = fopen($dataDir . '/media.lock', 'c+');
        if ($lockFp === false || !flock($lockFp, LOCK_EX)) {
            throw new RuntimeException('Medien-Sperre fehlgeschlagen.');
        }
        try {
            $sha256 = hash_file('sha256', $tmpOrig);
            $index = self::readMediaIndex();

            // Enforce immutability of existing media IDs
            if (isset($index[$cleanId])) {
                $existingRec = $index[$cleanId];
                if (($existingRec['sha256'] ?? '') === $sha256 && ($existingRec['role'] ?? '') === $role && self::mediaHasChecksum($mediaDir . '/' . ($existingRec['origFile'] ?? ''), $sha256)) {
                    @unlink($tmpOrig);
                    if ($tmpThumb) {
                        @unlink($tmpThumb);
                    }
                    $existingRec['lastUsedAt'] = gmdate('c');
                    $index[$cleanId] = $existingRec;
                    self::writeMediaIndex($index);
                    return ['id' => $cleanId, 'deduplicated' => true] + $existingRec;
                }
                throw new RuntimeException("MEDIA_ID_CONFLICT: Medien-ID {$cleanId} existiert bereits mit anderem Inhalt.");
            }

            // Content deduplication by SHA-256 + role
            foreach ($index as $existingId => $rec) {
                if (($rec['sha256'] ?? '') === $sha256 && ($rec['role'] ?? 'photo') === $role && self::mediaHasChecksum($mediaDir . '/' . ($rec['origFile'] ?? ''), $sha256)) {
                    @unlink($tmpOrig);
                    if ($tmpThumb) {
                        @unlink($tmpThumb);
                    }
                    $rec['lastUsedAt'] = gmdate('c');
                    $index[$existingId] = $rec;
                    self::writeMediaIndex($index);
                    return ['id' => $existingId, 'deduplicated' => true] + $rec;
                }
            }

            $origStored = bin2hex(random_bytes(16)) . '.dat';
            $origDest = $mediaDir . '/' . $origStored;
            if (!rename($tmpOrig, $origDest)) {
                throw new RuntimeException('Mediendatei konnte nicht gespeichert werden.');
            }
            @chmod($origDest, 0640);

            $thumbStored = '';
            if ($tmpThumb && is_file($tmpThumb) && filesize($tmpThumb) > 0) {
                try {
                    $tInfo = Security::validateMediaFile($tmpThumb, 'thumb.jpg', 'photo');
                    if ($tInfo['kind'] === 'image') {
                        $thumbStored = bin2hex(random_bytes(16)) . '.thumb.dat';
                        if (rename($tmpThumb, $mediaDir . '/' . $thumbStored)) {
                            @chmod($mediaDir . '/' . $thumbStored, 0640);
                        } else {
                            $thumbStored = '';
                        }
                    }
                } catch (Throwable) {
                    @unlink($tmpThumb);
                    $thumbStored = '';
                }
            }

            $entry = [
                'id' => $cleanId,
                'role' => $role,
                'origName' => mb_substr(basename($origName), 0, 250),
                'mime' => $info['mime'],
                'kind' => $info['kind'],
                'ext' => $info['ext'],
                'size' => $info['size'],
                'sha256' => $sha256,
                'origFile' => $origStored,
                'thumbFile' => $thumbStored,
                'createdAt' => gmdate('c')
            ];
            $index[$cleanId] = $entry;
            self::writeMediaIndex($index);
            return $entry + ['deduplicated' => false];
        } finally {
            flock($lockFp, LOCK_UN);
            fclose($lockFp);
        }
    }

    public static function resolveMediaFile(string $id, string $variant = 'orig'): ?array
    {
        $cleanId = Security::sanitizeId($id);
        if ($cleanId === null) {
            return null;
        }
        $index = self::readMediaIndex();
        if (!isset($index[$cleanId])) {
            return null;
        }
        $rec = $index[$cleanId];
        $mediaDir = Config::getDataDir() . '/media';
        if ($variant === 'thumb' && !empty($rec['thumbFile']) && is_file($mediaDir . '/' . $rec['thumbFile'])) {
            return [
                'path' => $mediaDir . '/' . $rec['thumbFile'],
                'mime' => 'image/jpeg',
                'name' => 'thumb-' . ($rec['origName'] ?? 'bild.jpg'),
                'kind' => 'image'
            ];
        }
        $origPath = $mediaDir . '/' . ($rec['origFile'] ?? '');
        if (!is_file($origPath)) {
            return null;
        }
        return [
            'path' => $origPath,
            'mime' => (string)($rec['mime'] ?? 'application/octet-stream'),
            'name' => (string)($rec['origName'] ?? 'datei.bin'),
            'kind' => (string)($rec['kind'] ?? 'image'),
            'role' => (string)($rec['role'] ?? 'photo'),
            'sha256' => (string)($rec['sha256'] ?? '')
        ];
    }

    private static function collectMediaIdsFromArticles(array $articles, array &$used): void
    {
        foreach ($articles as $art) {
            if (!is_array($art)) {
                continue;
            }
            foreach (($art['photos'] ?? []) as $p) {
                if (!empty($p['mediaId'])) {
                    $used[(string)$p['mediaId']] = true;
                }
            }
            foreach (($art['receipts'] ?? []) as $rc) {
                if (!empty($rc['mediaId'])) {
                    $used[(string)$rc['mediaId']] = true;
                }
            }
        }
    }

    /**
     * Collects ALL media IDs referenced across active state, recovery points,
     * manual checkpoints, and optionally in-flight staged imports / active chunk uploads (LD201-001).
     */
    public static function collectAllReferencedMediaIds(array $activeState, bool $includeInFlight = true): array
    {
        $used = [];
        $dataDir = Config::getDataDir();

        // 1. Active state
        self::collectMediaIdsFromArticles($activeState['articles'] ?? [], $used);

        // 2. Automatic recovery points
        foreach (glob($dataDir . '/recovery/rev-*.json') ?: [] as $rf) {
            $d = json_decode((string)@file_get_contents($rf), true);
            if (!is_array($d['articles'] ?? null)) {
                throw new RuntimeException('Historischer Sicherungspunkt unlesbar. Medienbereinigung gesperrt.');
            }
            self::collectMediaIdsFromArticles($d['articles'], $used);
        }

        // 3. Manual checkpoints
        foreach (glob($dataDir . '/checkpoints/cp-*.json') ?: [] as $cf) {
            $d = json_decode((string)@file_get_contents($cf), true);
            if (!is_array($d['state']['articles'] ?? null)) {
                throw new RuntimeException('Historischer Sicherungspunkt unlesbar. Medienbereinigung gesperrt.');
            }
            self::collectMediaIdsFromArticles($d['state']['articles'], $used);
        }

        if ($includeInFlight) {
            // 4. Staged imports in tmp/
            foreach (glob($dataDir . '/tmp/stg_*/staged.json') ?: [] as $sf) {
                $d = json_decode((string)@file_get_contents($sf), true);
                if (is_array($d['state']['articles'] ?? null)) {
                    self::collectMediaIdsFromArticles($d['state']['articles'], $used);
                }
            }

            // 5. Active chunk uploads
            foreach (glob($dataDir . '/tmp/chunks/chk_*/meta.json') ?: [] as $mf) {
                $d = json_decode((string)@file_get_contents($mf), true);
                if (is_array($d) && !empty($d['id'])) {
                    $used[(string)$d['id']] = true;
                }
            }
        }

        return $used;
    }

    /**
     * Deletes a media file ONLY if it is unreferenced across active state,
     * recovery points, checkpoints, staged imports, and active uploads.
     */
    public static function deleteMediaIfUnreferenced(string $id, array $state): bool
    {
        $cleanId = Security::sanitizeId($id);
        if ($cleanId === null) {
            return false;
        }
        $used = self::collectAllReferencedMediaIds($state);
        if (isset($used[$cleanId])) {
            return false;
        }

        $dataDir = Config::getDataDir();
        $lockFp = fopen($dataDir . '/media.lock', 'c+');
        if ($lockFp === false || !flock($lockFp, LOCK_EX)) {
            return false;
        }
        try {
            $index = self::readMediaIndex();
            if (!isset($index[$cleanId])) {
                return false;
            }
            $rec = $index[$cleanId];
            $ts = strtotime((string)($rec['lastUsedAt'] ?? $rec['createdAt'] ?? ''));
            if ($ts === false || time() - $ts < 3600) return false;
            $mediaDir = $dataDir . '/media';
            foreach (['origFile', 'thumbFile'] as $fKey) {
                if (!empty($rec[$fKey])) {
                    @unlink($mediaDir . '/' . $rec[$fKey]);
                }
            }
            unset($index[$cleanId]);
            self::writeMediaIndex($index);
            return true;
        } finally {
            flock($lockFp, LOCK_UN);
            fclose($lockFp);
        }
    }

    /**
     * Retention-safe garbage collection (never deletes referenced media or uploads within grace window).
     */
    public static function garbageCollectMedia(array $state, bool $ignoreGrace = false, int $graceSeconds = 3600): array
    {
        $used = self::collectAllReferencedMediaIds($state);
        $dataDir = Config::getDataDir();
        $lockFp = fopen($dataDir . '/media.lock', 'c+');
        if ($lockFp === false || !flock($lockFp, LOCK_EX)) {
            return ['removed' => 0, 'retainedGrace' => 0, 'retainedReferenced' => count($used)];
        }
        $removed = 0;
        $retainedGrace = 0;
        $now = time();
        try {
            $index = self::readMediaIndex();
            $mediaDir = $dataDir . '/media';
            foreach ($index as $mid => $rec) {
                if (isset($used[$mid])) {
                    continue;
                }
                $createdTs = strtotime((string)($rec['lastUsedAt'] ?? $rec['createdAt'] ?? ''));
                if (!$ignoreGrace && ($createdTs === false || ($now - $createdTs) < $graceSeconds)) {
                    $retainedGrace++;
                    continue;
                }
                foreach (['origFile', 'thumbFile'] as $fKey) {
                    if (!empty($rec[$fKey])) {
                        @unlink($mediaDir . '/' . $rec[$fKey]);
                    }
                }
                unset($index[$mid]);
                $removed++;
            }
            if ($removed > 0) {
                self::writeMediaIndex($index);
            }
            return [
                'removed' => $removed,
                'retainedGrace' => $retainedGrace,
                'retainedReferenced' => count($used)
            ];
        } finally {
            flock($lockFp, LOCK_UN);
            fclose($lockFp);
        }
    }

    public static function pruneOrphanedMedia(array $state): int
    {
        $res = self::garbageCollectMedia($state, false, 3600);
        return $res['removed'];
    }

    public static function verifyMediaIntegrity(array $state, bool $includeSnapshots = true): array
    {
        $dataDir = Config::getDataDir();
        $mediaDir = $dataDir . '/media';
        $index = self::readMediaIndex();
        $used = $includeSnapshots ? self::collectAllReferencedMediaIds($state, false) : [];
        if (!$includeSnapshots) {
            self::collectMediaIdsFromArticles($state['articles'] ?? [], $used);
        }

        $missing = [];
        $hashMismatch = [];
        $roleMismatch = [];
        $verifiedCount = 0;

        foreach (array_keys($used) as $mid) {
            if (!isset($index[$mid])) {
                $missing[] = $mid;
                continue;
            }
            $rec = $index[$mid];
            $orig = (string)($rec['origFile'] ?? '');
            $path = $mediaDir . '/' . $orig;
            if ($orig === '' || !is_file($path)) {
                $missing[] = $mid;
                continue;
            }
            $expectedSha = (string)($rec['sha256'] ?? '');
            $actualSha = hash_file('sha256', $path);
            if ($expectedSha === '' || !hash_equals($expectedSha, $actualSha)) {
                $hashMismatch[] = $mid;
                continue;
            }
            $verifiedCount++;
        }

        try {
            self::validateStateMediaReferences($state, $index, $mediaDir);
        } catch (DomainException $e) {
            $roleMismatch[] = $e->getMessage();
        }

        return [
            'ok' => count($missing) === 0 && count($hashMismatch) === 0 && count($roleMismatch) === 0,
            'verifiedCount' => $verifiedCount,
            'totalReferenced' => count($used),
            'missing' => $missing,
            'hashMismatch' => $hashMismatch,
            'roleMismatch' => $roleMismatch
        ];
    }

    public static function cleanupStaleTmp(int $maxAgeSeconds = 3600): void
    {
        $tmpDir = Config::getDataDir() . '/tmp';
        if (!is_dir($tmpDir)) {
            return;
        }
        $now = time();
        foreach (scandir($tmpDir) ?: [] as $entry) {
            if ($entry === '.' || $entry === '..') {
                continue;
            }
            $full = $tmpDir . '/' . $entry;
            if ($entry === 'chunks') {
                foreach (scandir($full) ?: [] as $c) {
                    if ($c === '.' || $c === '..') {
                        continue;
                    }
                    $cd = $full . '/' . $c;
                    if (is_dir($cd) && ($now - (int)@filemtime($cd)) > $maxAgeSeconds) {
                        Archive::removeDirectory($cd);
                    }
                }
                continue;
            }
            if (($now - (int)@filemtime($full)) > $maxAgeSeconds) {
                if (is_dir($full)) {
                    Archive::removeDirectory($full);
                } else {
                    @unlink($full);
                }
            }
        }
    }

    public static function diskStats(): array
    {
        $dataDir = Config::getDataDir();
        $mediaDir = $dataDir . '/media';
        $mediaBytes = 0;
        $mediaFiles = 0;
        if (is_dir($mediaDir)) {
            foreach (scandir($mediaDir) ?: [] as $f) {
                if ($f === '.' || $f === '..') {
                    continue;
                }
                $p = $mediaDir . '/' . $f;
                if (is_file($p)) {
                    $mediaBytes += (int)filesize($p);
                    $mediaFiles++;
                }
            }
        }
        $free = @disk_free_space($dataDir);
        $stateSize = is_file($dataDir . '/state.json') ? (int)filesize($dataDir . '/state.json') : 0;
        return [
            'stateBytes' => $stateSize,
            'mediaBytes' => $mediaBytes,
            'mediaFileCount' => $mediaFiles,
            'freeDiskBytes' => (is_float($free) || is_int($free)) ? (int)$free : null
        ];
    }
}
