<?php
declare(strict_types=1);

define('CS8_APP', true);
define('CS8_ROOT', dirname(__DIR__));

require_once CS8_ROOT . '/app/bootstrap.php';

cs8_require_secure_transport();
cs8_start_session();

$route = (string)($_GET['route'] ?? '');
$method = strtoupper((string)($_SERVER['REQUEST_METHOD'] ?? 'GET'));

try {
    // Public health check (never exposes user data or secret paths)
    if ($route === 'system/health' && $method === 'GET') {
        cs8_json([
            'ok' => true,
            'version' => CS8_VERSION,
            'schemaVersion' => CS8_SCHEMA_VERSION,
            'installed' => Config::isInstalled(),
            'authenticated' => Auth::isAuthenticated(),
            'https' => cs8_is_https()
        ]);
    }

    if (!Config::isInstalled()) {
        cs8_json(['error' => 'NOT_INSTALLED', 'message' => 'Anwendung ist noch nicht eingerichtet.'], 503);
    }

    // --- Authentication Endpoints ---
    if ($route === 'auth/login' && $method === 'POST') {
        $body = cs8_read_json_body(64 * 1024);
        $res = Auth::login((string)($body['username'] ?? ''), (string)($body['password'] ?? ''));
        cs8_json(['ok' => true, ...$res]);
    }

    if ($route === 'auth/logout' && $method === 'POST') {
        if (Auth::isAuthenticated()) {
            Security::verifyCsrf();
        }
        Auth::logout();
        cs8_json(['ok' => true]);
    }

    if ($route === 'auth/session' && $method === 'GET') {
        if (!Auth::isAuthenticated()) {
            session_write_close();
            cs8_json(['authenticated' => false], 401);
        }
        $csrf = (string)$_SESSION['csrf'];
        session_write_close();
        $acc = Auth::readAccount();
        cs8_json([
            'authenticated' => true,
            'username' => $acc['username'] ?? '',
            'csrfToken' => $csrf
        ]);
    }

    // --- All routes below require authenticated session ---
    Auth::requireAuth();

    $mutating = in_array($method, ['POST', 'PUT', 'PATCH', 'DELETE'], true);
    if ($mutating) {
        Security::verifyCsrf();
    }

    // Password change mutates session ID & CSRF -> keep session open here, close cleanly before output
    if ($route === 'auth/password' && $method === 'POST') {
        $body = cs8_read_json_body(64 * 1024);
        $res = Auth::changePassword((string)($body['currentPassword'] ?? ''), (string)($body['newPassword'] ?? ''));
        session_write_close();
        cs8_json($res);
    }

    // Release PHP session file lock BEFORE acquiring workspace lock or streaming media/archives
    // so parallel requests with the identical CS8_SESSID cookie never block each other.
    session_write_close();

    if ($route === 'auth/recovery-key' && $method === 'GET') {
        $rk = Auth::ensureRecoveryKey();
        cs8_json(['ok' => true, ...$rk]);
    }

    $workspaceLock = Storage::acquireWorkspaceLock($method !== 'GET');

    // --- State Sync Endpoints ---
    if ($route === 'state' && $method === 'GET') {
        $data = Storage::readState();
        header('ETag: "' . $data['sha256'] . '"');
        cs8_json($data);
    }

    if ($route === 'state' && $method === 'PUT') {
        $body = cs8_read_json_body(32 * 1024 * 1024);
        if (!isset($body['state']) || !is_array($body['state'])) {
            cs8_json(['error' => 'Fehlendes state-Objekt.'], 400);
        }
        if (!isset($body['expectedRevision']) || !is_int($body['expectedRevision']) || $body['expectedRevision'] < 1) {
            cs8_json(['error' => 'Gültige expectedRevision erforderlich.'], 400);
        }
        $expectedRev = $body['expectedRevision'];
        $force = ($body['force'] ?? false) === true;
        $reason = is_string($body['reason'] ?? null) ? $body['reason'] : ($force ? 'conflict-override' : 'autosave');
        $res = Storage::writeState($body['state'], $expectedRev, $force, $reason);
        if (!empty($res['conflict'])) {
            cs8_json($res, 409);
        }
        cs8_json($res);
    }

    // --- Media Endpoints ---
    if ($route === 'media' && $method === 'GET') {
        cs8_json(['items' => Storage::readMediaIndex()]);
    }

    if ($route === 'media/upload' && $method === 'POST') {
        $id = Security::sanitizeId((string)($_POST['id'] ?? ''));
        if ($id === null) {
            cs8_json(['error' => 'Ungültige Asset-ID.'], 400);
        }
        if (empty($_FILES['original']['tmp_name']) || (int)($_FILES['original']['error'] ?? 1) !== UPLOAD_ERR_OK) {
            cs8_json(['error' => 'Upload fehlgeschlagen oder Datei überschreitet Hosting-Limit.'], 400);
        }

        $dataDir = Config::getDataDir();
        $tmpOrig = $dataDir . '/tmp/up_' . bin2hex(random_bytes(8));
        if (!move_uploaded_file($_FILES['original']['tmp_name'], $tmpOrig)) {
            if (!rename($_FILES['original']['tmp_name'], $tmpOrig)) {
                cs8_json(['error' => 'Temporäre Upload-Datei konnte nicht verschoben werden.'], 500);
            }
        }

        $tmpThumb = null;
        if (!empty($_FILES['thumb']['tmp_name']) && (int)($_FILES['thumb']['error'] ?? 1) === UPLOAD_ERR_OK) {
            $tmpThumb = $dataDir . '/tmp/th_' . bin2hex(random_bytes(8));
            if (!move_uploaded_file($_FILES['thumb']['tmp_name'], $tmpThumb)) {
                @rename($_FILES['thumb']['tmp_name'], $tmpThumb);
            }
        }

        $tmpPrev = null;
        if (!empty($_FILES['preview']['tmp_name']) && (int)($_FILES['preview']['error'] ?? 1) === UPLOAD_ERR_OK) {
            $tmpPrev = $dataDir . '/tmp/pv_' . bin2hex(random_bytes(8));
            if (!move_uploaded_file($_FILES['preview']['tmp_name'], $tmpPrev)) {
                @rename($_FILES['preview']['tmp_name'], $tmpPrev);
            }
        }

        try {
            $entry = Storage::storeUploadedMedia(
                $id,
                $tmpOrig,
                (string)($_FILES['original']['name'] ?? 'upload.bin'),
                $tmpThumb,
                $tmpPrev
            );
            cs8_json(['ok' => true, 'entry' => $entry]);
        } catch (Throwable $e) {
            @unlink($tmpOrig);
            if ($tmpThumb) {
                @unlink($tmpThumb);
            }
            if ($tmpPrev) {
                @unlink($tmpPrev);
            }
            cs8_json(['error' => $e->getMessage()], 400);
        }
    }

    if ($route === 'media/thumb' && $method === 'POST') {
        $id = Security::sanitizeId((string)($_POST['id'] ?? ''));
        if ($id === null || empty($_FILES['thumb']['tmp_name'])) {
            cs8_json(['error' => 'Ungültige Anfrage.'], 400);
        }
        $tmpThumb = Config::getDataDir() . '/tmp/th_' . bin2hex(random_bytes(8));
        if (!move_uploaded_file($_FILES['thumb']['tmp_name'], $tmpThumb)) {
            @rename($_FILES['thumb']['tmp_name'], $tmpThumb);
        }
        $entry = Storage::updateMediaThumbnail($id, $tmpThumb);
        cs8_json(['ok' => true, 'entry' => $entry]);
    }

    // Shared chunk-upload session helpers (used by both media and backup staging)
    $initChunkSession = static function (array $meta): array {
        $totalChunks = (int)($meta['totalChunks'] ?? 0);
        if ($totalChunks < 1 || $totalChunks > 2048) {
            cs8_json(['error' => 'Ungültige Chunk-Initialisierung (erlaubt: 1–2048 Chunks).'], 400);
        }
        Storage::cleanupStaleTmp();
        $uploadId = 'chk_' . bin2hex(random_bytes(8));
        $dir = Config::getDataDir() . '/tmp/chunks/' . $uploadId;
        mkdir($dir, 0750, true);
        file_put_contents($dir . '/meta.json', json_encode($meta + ['created' => time(), 'accumulatedBytes' => 0]));
        return ['uploadId' => $uploadId];
    };

    $saveChunkPart = static function (): void {
        $uploadId = (string)($_POST['uploadId'] ?? '');
        $index = (int)($_POST['index'] ?? -1);
        if (!preg_match('/^chk_[a-f0-9]{16}$/', $uploadId) || $index < 0 || $index >= 2048) {
            cs8_json(['error' => 'Ungültige Chunk-Parameter.'], 400);
        }
        $dir = Config::getDataDir() . '/tmp/chunks/' . $uploadId;
        if (!is_dir($dir) || empty($_FILES['chunk']['tmp_name'])) {
            cs8_json(['error' => 'Upload-Sitzung nicht gefunden oder Chunk fehlt.'], 400);
        }
        $meta = is_file($dir . '/meta.json') ? (json_decode((string)file_get_contents($dir . '/meta.json'), true) ?: []) : [];
        $chunkSize = (int)@filesize($_FILES['chunk']['tmp_name']);
        $acc = (int)($meta['accumulatedBytes'] ?? 0) + $chunkSize;
        $maxCap = (($meta['kind'] ?? 'media') === 'media') ? (Archive::MAX_SINGLE_FILE + 2 * 1024 * 1024) : (Archive::MAX_TOTAL_UNCOMPRESSED + 16 * 1024 * 1024);
        if ($acc > $maxCap) {
            Archive::removeDirectory($dir);
            cs8_json(['error' => 'Kumulierte Upload-Größe überschreitet das zulässige Sicherheitslimit.'], 413);
        }
        $dest = "{$dir}/part_{$index}";
        if (!move_uploaded_file($_FILES['chunk']['tmp_name'], $dest)) {
            @rename($_FILES['chunk']['tmp_name'], $dest);
        }
        $meta['accumulatedBytes'] = $acc;
        file_put_contents($dir . '/meta.json', json_encode($meta));
        cs8_json(['ok' => true, 'index' => $index]);
    };

    $cancelChunkSession = static function (): void {
        $body = cs8_read_json_body(32 * 1024);
        $uploadId = (string)($body['uploadId'] ?? '');
        if (preg_match('/^chk_[a-f0-9]{16}$/', $uploadId)) {
            Archive::removeDirectory(Config::getDataDir() . '/tmp/chunks/' . $uploadId);
        }
        cs8_json(['ok' => true]);
    };

    $assembleChunks = static function (string $uploadId): array {
        if (!preg_match('/^chk_[a-f0-9]{16}$/', $uploadId)) {
            cs8_json(['error' => 'Ungültige Upload-ID.'], 400);
        }
        $dataDir = Config::getDataDir();
        $dir = $dataDir . '/tmp/chunks/' . $uploadId;
        $meta = is_file($dir . '/meta.json') ? json_decode((string)file_get_contents($dir . '/meta.json'), true) : null;
        if (!is_array($meta)) {
            cs8_json(['error' => 'Upload-Metadaten fehlen.'], 404);
        }
        $assembled = $dataDir . '/tmp/asm_' . bin2hex(random_bytes(8));
        $out = fopen($assembled, 'wb');
        if ($out === false) {
            cs8_json(['error' => 'Temporäre Zieldatei fehlgeschlagen.'], 500);
        }
        for ($i = 0; $i < (int)$meta['totalChunks']; $i++) {
            $part = "{$dir}/part_{$i}";
            if (!is_file($part)) {
                fclose($out);
                @unlink($assembled);
                cs8_json(['error' => "Fehlender Chunk {$i}."], 400);
            }
            $in = fopen($part, 'rb');
            if ($in) {
                stream_copy_to_stream($in, $out);
                fclose($in);
            }
        }
        fclose($out);
        return ['dir' => $dir, 'meta' => $meta, 'path' => $assembled];
    };

    // Resumable Chunked Upload Endpoints (handles large videos/PDFs safely within Hosting POST limits)
    if ($route === 'media/chunk-init' && $method === 'POST') {
        $body = cs8_read_json_body(64 * 1024);
        $id = Security::sanitizeId((string)($body['id'] ?? ''));
        $filename = (string)($body['filename'] ?? 'upload.bin');
        $totalChunks = (int)($body['totalChunks'] ?? 0);
        if ($id === null) {
            cs8_json(['error' => 'Ungültige Asset-ID.'], 400);
        }
        $created = $initChunkSession(['kind' => 'media', 'id' => $id, 'filename' => $filename, 'totalChunks' => $totalChunks]);
        cs8_json(['ok' => true, 'uploadId' => $created['uploadId']]);
    }

    if ($route === 'media/chunk-part' && $method === 'POST') {
        $saveChunkPart();
    }

    if ($route === 'media/chunk-cancel' && $method === 'POST') {
        $cancelChunkSession();
    }

    if ($route === 'media/chunk-finish' && $method === 'POST') {
        $asm = $assembleChunks((string)($_POST['uploadId'] ?? ''));
        $dataDir = Config::getDataDir();
        $dir = $asm['dir'];
        $meta = $asm['meta'];
        $assembled = $asm['path'];

        $tmpThumb = null;
        if (!empty($_FILES['thumb']['tmp_name']) && (int)($_FILES['thumb']['error'] ?? 1) === UPLOAD_ERR_OK) {
            $tmpThumb = $dataDir . '/tmp/th_' . bin2hex(random_bytes(8));
            if (!move_uploaded_file($_FILES['thumb']['tmp_name'], $tmpThumb)) {
                @rename($_FILES['thumb']['tmp_name'], $tmpThumb);
            }
        }
        $tmpPrev = null;
        if (!empty($_FILES['preview']['tmp_name']) && (int)($_FILES['preview']['error'] ?? 1) === UPLOAD_ERR_OK) {
            $tmpPrev = $dataDir . '/tmp/pv_' . bin2hex(random_bytes(8));
            if (!move_uploaded_file($_FILES['preview']['tmp_name'], $tmpPrev)) {
                @rename($_FILES['preview']['tmp_name'], $tmpPrev);
            }
        }

        try {
            $entry = Storage::storeUploadedMedia((string)$meta['id'], $assembled, (string)$meta['filename'], $tmpThumb, $tmpPrev);
            Archive::removeDirectory($dir);
            cs8_json(['ok' => true, 'entry' => $entry]);
        } catch (Throwable $e) {
            @unlink($assembled);
            if ($tmpThumb) {
                @unlink($tmpThumb);
            }
            if ($tmpPrev) {
                @unlink($tmpPrev);
            }
            Archive::removeDirectory($dir);
            cs8_json(['error' => $e->getMessage()], 400);
        }
    }

    if ($route === 'media/file' && $method === 'GET') {
        $id = Security::sanitizeId((string)($_GET['id'] ?? ''));
        $variant = (string)($_GET['variant'] ?? 'original');
        if (!in_array($variant, ['original', 'thumb', 'preview'], true)) {
            $variant = 'original';
        }
        $resolved = $id !== null ? Storage::resolveMediaFile($id, $variant) : null;
        if ($resolved === null) {
            Storage::releaseWorkspaceLock($workspaceLock);
            http_response_code(404);
            exit('Not found');
        }
        // Open file descriptor WHILE holding shared workspace.lock so concurrent deletes/restores cannot cause open races
        $fp = @fopen($resolved['path'], 'rb');
        $stat = $fp ? fstat($fp) : false;
        $size = is_array($stat) ? (int)($stat['size'] ?? -1) : -1;
        Storage::releaseWorkspaceLock($workspaceLock);
        if ($fp === false || $size < 0) {
            if (is_resource($fp)) {
                fclose($fp);
            }
            http_response_code(500);
            exit('Read error');
        }

        while (ob_get_level() > 0) {
            @ob_end_clean();
        }

        $isSvg = $resolved['mime'] === 'image/svg+xml';
        $isPdf = $resolved['mime'] === 'application/pdf';
        // SVG stays strictly sandboxed & attachment on original; PDF & images/video allow SAMEORIGIN framing without CSP sandbox so native PDF viewers render in Chrome/Safari/Firefox
        cs8_send_security_headers(false, $isSvg ? 'DENY' : 'SAMEORIGIN');
        header('Content-Type: ' . $resolved['mime']);
        header('Accept-Ranges: bytes');
        if ($isSvg) {
            header("Content-Security-Policy: default-src 'none'; sandbox");
        } elseif ($isPdf) {
            header("Content-Security-Policy: frame-ancestors 'self'");
        }
        if ($isSvg && $resolved['isOriginal']) {
            header('Content-Disposition: attachment; filename="' . $id . '.svg"');
        } else {
            header('Content-Disposition: inline; filename="' . $id . '.' . $resolved['ext'] . '"');
        }

        // HTTP Byte-Range support (required for Safari <video> playback & resumable transfers)
        $start = 0;
        $end = $size - 1;
        $rangeHeader = (string)($_SERVER['HTTP_RANGE'] ?? '');
        if ($rangeHeader !== '' && $size > 0 && preg_match('/^bytes=(\d*)-(\d*)$/i', trim($rangeHeader), $m)) {
            if ($m[1] === '' && $m[2] === '') {
                fclose($fp);
                http_response_code(416);
                header("Content-Range: bytes */{$size}");
                exit;
            }
            if ($m[1] === '') {
                $suffixLen = (int)$m[2];
                $start = max(0, $size - $suffixLen);
            } else {
                $start = (int)$m[1];
                if ($m[2] !== '') {
                    $end = min($size - 1, (int)$m[2]);
                }
            }
            if ($start > $end || $start >= $size) {
                fclose($fp);
                http_response_code(416);
                header("Content-Range: bytes */{$size}");
                exit;
            }
            http_response_code(206);
            header("Content-Range: bytes {$start}-{$end}/{$size}");
        }

        $length = max(0, $end - $start + 1);
        header('Content-Length: ' . (string)$length);

        try {
            if ($start > 0) {
                fseek($fp, $start);
            }
            $remaining = $length;
            while ($remaining > 0 && !feof($fp) && !connection_aborted()) {
                $chunk = fread($fp, (int)min(65536, $remaining));
                if ($chunk === false || $chunk === '') {
                    break;
                }
                echo $chunk;
                flush();
                $remaining -= strlen($chunk);
            }
        } finally {
            fclose($fp);
        }
        exit;
    }

    if ($route === 'media' && $method === 'DELETE') {
        $id = Security::sanitizeId((string)($_GET['id'] ?? ''));
        if ($id === null) {
            cs8_json(['error' => 'Ungültige Asset-ID.'], 400);
        }
        Storage::deleteMedia($id);
        cs8_json(['ok' => true]);
    }

    // --- Backup, Preflight, Segments, Partial, Checkpoints & Recovery Endpoints ---
    if ($route === 'backup/preflight' && $method === 'GET') {
        $cur = Storage::readState();
        $segTarget = isset($_GET['segmentBytes']) ? (int)$_GET['segmentBytes'] : null;
        cs8_json(['ok' => true, 'revision' => $cur['revision'], ...Archive::preflightExport($cur['state'], $segTarget)]);
    }

    if ($route === 'backup/segment-plan' && $method === 'POST') {
        $body = cs8_read_json_body(64 * 1024);
        $cur = Storage::readState();
        $segTarget = isset($body['segmentBytes']) ? (int)$body['segmentBytes'] : null;
        $plan = Archive::createSegmentPlan($cur['state'], $cur['revision'], $segTarget);
        cs8_json(['ok' => true, 'plan' => $plan]);
    }

    if ($route === 'backup/export-segment' && $method === 'GET') {
        $cur = Storage::readState();
        $setId = (string)($_GET['setId'] ?? '');
        $part = (int)($_GET['part'] ?? 0);
        try {
            $zipPath = Archive::buildSegmentZipFile($setId, $part, $cur['state'], $cur['revision']);
        } catch (RuntimeException $e) {
            cs8_json(['error' => 'SEGMENT_EXPORT_BLOCKED', 'message' => $e->getMessage()], 409);
        }
        register_shutdown_function(static function () use ($zipPath): void {
            if (is_file($zipPath)) {
                @unlink($zipPath);
            }
        });
        $zipFp = @fopen($zipPath, 'rb');
        $zipStat = $zipFp ? fstat($zipFp) : false;
        $zipSize = is_array($zipStat) ? (int)($zipStat['size'] ?? -1) : -1;
        Storage::releaseWorkspaceLock($workspaceLock);
        if ($zipFp === false || $zipSize < 0) {
            if (is_resource($zipFp)) fclose($zipFp);
            @unlink($zipPath);
            cs8_json(['error' => 'Segment-Archiv konnte nicht geöffnet werden.'], 500);
        }
        while (ob_get_level() > 0) @ob_end_clean();
        cs8_send_security_headers(false);
        header('Content-Type: application/zip');
        header('Content-Disposition: attachment; filename="Studio_' . $setId . '_Teil-' . $part . '.career"');
        header('Content-Length: ' . (string)$zipSize);
        try {
            while (!feof($zipFp) && !connection_aborted()) {
                $chunk = fread($zipFp, 65536);
                if ($chunk === false || $chunk === '') break;
                echo $chunk;
                flush();
            }
        } finally {
            fclose($zipFp);
            @unlink($zipPath);
        }
        exit;
    }

    if ($route === 'backup/export-career' && $method === 'GET') {
        $cur = Storage::readState();
        try {
            $zipPath = Archive::buildCareerZipFile($cur['state']);
        } catch (RuntimeException $e) {
            $code = in_array($e->getCode(), [409, 422, 507], true) ? $e->getCode() : 400;
            cs8_json([
                'error' => $code === 422 ? 'ARCHIVE_EXCEEDS_SINGLE_LIMIT' : ($code === 507 ? 'INSUFFICIENT_STORAGE' : 'EXPORT_PREFLIGHT_FAILED'),
                'message' => $e->getMessage(),
                'preflight' => Archive::preflightExport($cur['state'])
            ], $code);
        }
        register_shutdown_function(static function () use ($zipPath): void {
            if (is_file($zipPath)) {
                @unlink($zipPath);
            }
        });
        $zipFp = @fopen($zipPath, 'rb');
        $zipStat = $zipFp ? fstat($zipFp) : false;
        $zipSize = is_array($zipStat) ? (int)($zipStat['size'] ?? -1) : -1;
        Storage::releaseWorkspaceLock($workspaceLock);
        if ($zipFp === false || $zipSize < 0) {
            if (is_resource($zipFp)) {
                fclose($zipFp);
            }
            @unlink($zipPath);
            cs8_json(['error' => 'Backup-Datei konnte nicht zum Download geöffnet werden.'], 500);
        }
        while (ob_get_level() > 0) {
            @ob_end_clean();
        }
        cs8_send_security_headers(false);
        header('Content-Type: application/zip');
        header('Content-Disposition: attachment; filename="Career-Studio-V8_' . gmdate('Y-m-d_H-i') . '.career"');
        header('Content-Length: ' . (string)$zipSize);
        try {
            while (!feof($zipFp) && !connection_aborted()) {
                $chunk = fread($zipFp, 65536);
                if ($chunk === false || $chunk === '') {
                    break;
                }
                echo $chunk;
                flush();
            }
        } finally {
            fclose($zipFp);
            @unlink($zipPath);
        }
        exit;
    }

    if ($route === 'backup/export-partial' && $method === 'POST') {
        $body = cs8_read_json_body(128 * 1024);
        $cur = Storage::readState();
        $format = ($body['format'] ?? 'career') === 'json' ? 'json' : 'career';
        $spec = [
            'scopeType' => (string)($body['scopeType'] ?? 'answer'),
            'scopeId' => (string)($body['scopeId'] ?? ''),
            'label' => (string)($body['label'] ?? ''),
            'includeMedia' => ($body['includeMedia'] ?? true) !== false
        ];
        if ($format === 'json') {
            $json = PartialArchive::buildPartialJsonDocument($cur['state'], $cur['revision'], $spec);
            Storage::releaseWorkspaceLock($workspaceLock);
            cs8_send_security_headers(false);
            header('Content-Type: application/json; charset=utf-8');
            header('Content-Disposition: attachment; filename="Studio_Teilbereich_' . $spec['scopeType'] . '_' . gmdate('Y-m-d_H-i') . '.json"');
            header('Content-Length: ' . (string)strlen($json));
            echo $json;
            exit;
        }
        $zipPath = PartialArchive::buildPartialZipFile($cur['state'], $cur['revision'], $spec);
        register_shutdown_function(static function () use ($zipPath): void {
            if (is_file($zipPath)) @unlink($zipPath);
        });
        $zipFp = @fopen($zipPath, 'rb');
        $zipStat = $zipFp ? fstat($zipFp) : false;
        $zipSize = is_array($zipStat) ? (int)($zipStat['size'] ?? -1) : -1;
        Storage::releaseWorkspaceLock($workspaceLock);
        if ($zipFp === false || $zipSize < 0) {
            if (is_resource($zipFp)) fclose($zipFp);
            @unlink($zipPath);
            cs8_json(['error' => 'Teilarchiv konnte nicht geöffnet werden.'], 500);
        }
        while (ob_get_level() > 0) @ob_end_clean();
        cs8_send_security_headers(false);
        header('Content-Type: application/zip');
        header('Content-Disposition: attachment; filename="Studio_Teilbereich_' . $spec['scopeType'] . '_' . gmdate('Y-m-d_H-i') . '.career"');
        header('Content-Length: ' . (string)$zipSize);
        try {
            while (!feof($zipFp) && !connection_aborted()) {
                $chunk = fread($zipFp, 65536);
                if ($chunk === false || $chunk === '') break;
                echo $chunk;
                flush();
            }
        } finally {
            fclose($zipFp);
            @unlink($zipPath);
        }
        exit;
    }

    if ($route === 'backup/export-json' && $method === 'GET') {
        $cur = Storage::readState();
        Storage::releaseWorkspaceLock($workspaceLock);
        $json = json_encode($cur['state'], JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES) ?: '{}';
        cs8_send_security_headers(false);
        header('Content-Type: application/json; charset=utf-8');
        header('Content-Disposition: attachment; filename="Career-Studio-V8_NurText_' . gmdate('Y-m-d_H-i') . '.json"');
        header('Content-Length: ' . (string)strlen($json));
        echo $json;
        exit;
    }

    if ($route === 'backup/recovery-list' && $method === 'GET') {
        cs8_json(['items' => Storage::listRecoveryPoints()]);
    }

    if ($route === 'backup/recovery-restore' && $method === 'POST') {
        $body = cs8_read_json_body(64 * 1024);
        $id = (string)($body['id'] ?? '');
        $recState = Storage::readRecoveryPoint($id);
        if (!empty($body['previewOnly'])) {
            $cur = Storage::readState()['state'];
            cs8_json(['diff' => Migration::diffStates($cur, Migration::migrateToV8($recState, cs8_load_catalog()))]);
        }
        $res = Storage::writeState($recState, null, true, 'restore');
        cs8_json($res);
    }

    if ($route === 'backup/stage' && $method === 'POST') {
        if (empty($_FILES['file']['tmp_name']) || (int)($_FILES['file']['error'] ?? 1) !== UPLOAD_ERR_OK) {
            cs8_json(['error' => 'Importdatei fehlt oder ist zu groß für das Hosting-Limit.'], 400);
        }
        $dataDir = Config::getDataDir();
        $tmpPath = $dataDir . '/tmp/imp_' . bin2hex(random_bytes(8));
        if (!move_uploaded_file($_FILES['file']['tmp_name'], $tmpPath)) {
            @rename($_FILES['file']['tmp_name'], $tmpPath);
        }
        try {
            $staged = Archive::stageImportFile($tmpPath, (string)($_FILES['file']['name'] ?? 'backup.json'));
            @unlink($tmpPath);
            cs8_json(['ok' => true, ...$staged]);
        } catch (Throwable $e) {
            @unlink($tmpPath);
            cs8_json(['error' => $e->getMessage()], 400);
        }
    }

    if ($route === 'backup/chunk-init' && $method === 'POST') {
        $body = cs8_read_json_body(64 * 1024);
        $created = $initChunkSession([
            'kind' => 'backup',
            'filename' => (string)($body['filename'] ?? 'backup.career'),
            'totalChunks' => (int)($body['totalChunks'] ?? 0)
        ]);
        cs8_json(['ok' => true, 'uploadId' => $created['uploadId']]);
    }

    if ($route === 'backup/chunk-part' && $method === 'POST') {
        $saveChunkPart();
    }

    if ($route === 'backup/chunk-cancel' && $method === 'POST') {
        $cancelChunkSession();
    }

    if ($route === 'backup/chunk-finish' && $method === 'POST') {
        $asm = $assembleChunks((string)($_POST['uploadId'] ?? ''));
        try {
            $staged = Archive::stageImportFile($asm['path'], (string)($asm['meta']['filename'] ?? 'backup.career'));
            @unlink($asm['path']);
            Archive::removeDirectory($asm['dir']);
            cs8_json(['ok' => true, ...$staged]);
        } catch (Throwable $e) {
            @unlink($asm['path']);
            Archive::removeDirectory($asm['dir']);
            cs8_json(['error' => $e->getMessage()], 400);
        }
    }

    if ($route === 'backup/commit' && $method === 'POST') {
        $body = cs8_read_json_body(64 * 1024);
        $stageId = (string)($body['stageId'] ?? '');
        $res = Archive::commitStage($stageId);
        if (!empty($res['conflict'])) cs8_json(['error' => 'Arbeitsstand wurde seit der Import-Vorschau geändert. Bitte Import neu starten.', ...$res], 409);
        cs8_json(['ok' => true, ...$res]);
    }

    if ($route === 'backup/commit-partial' && $method === 'POST') {
        $body = cs8_read_json_body(1024 * 1024);
        $stageId = (string)($body['stageId'] ?? '');
        $expectedRev = (int)($body['expectedRevision'] ?? 0);
        $decisions = is_array($body['decisions'] ?? null) ? $body['decisions'] : [];
        $preserveRights = ($body['preserveExistingRights'] ?? true) !== false;
        $applyResume = !empty($body['applyResumePosition']);
        if ($expectedRev < 1) {
            cs8_json(['error' => 'Gültige expectedRevision erforderlich.'], 400);
        }
        $res = Archive::commitPartialStage($stageId, $expectedRev, $decisions, $preserveRights, $applyResume);
        if (!empty($res['conflict'])) {
            cs8_json(['error' => 'Arbeitsstand wurde seit der Teilimport-Vorschau geändert.', ...$res], 409);
        }
        cs8_json(['ok' => true, ...$res]);
    }

    // --- Granular Checkpoints, Milestones & Archived History ---
    if ($route === 'checkpoint/list' && $method === 'GET') {
        cs8_json(['items' => Checkpoints::list()]);
    }

    if ($route === 'checkpoint/create' && $method === 'POST') {
        $body = cs8_read_json_body(128 * 1024);
        $cur = Storage::readState();
        $res = Checkpoints::create($cur['state'], $cur['revision'], [
            'kind' => ($body['kind'] ?? 'auto') === 'milestone' ? 'milestone' : 'auto',
            'title' => (string)($body['title'] ?? ''),
            'area' => (string)($body['area'] ?? ''),
            'scopeType' => (string)($body['scopeType'] ?? 'sequence'),
            'scopeId' => (string)($body['scopeId'] ?? '')
        ]);
        cs8_json(['ok' => true, ...$res]);
    }

    if ($route === 'checkpoint/preview-restore' && $method === 'POST') {
        $body = cs8_read_json_body(64 * 1024);
        $cp = Checkpoints::load((string)($body['id'] ?? ''));
        $cur = Storage::readState();
        $analysis = SelectiveRestore::analyze($cur['state'], $cur['revision'], $cp['partial'], $cp['manifest'], []);
        cs8_json(['ok' => true, 'checkpoint' => $cp['meta'], 'analysis' => $analysis]);
    }

    if ($route === 'checkpoint/restore' && $method === 'POST') {
        $body = cs8_read_json_body(256 * 1024);
        $cp = Checkpoints::load((string)($body['id'] ?? ''));
        $cur = Storage::readState();
        $expected = isset($body['expectedRevision']) ? (int)$body['expectedRevision'] : $cur['revision'];
        if ($expected !== $cur['revision']) {
            cs8_json(['conflict' => true, 'serverRevision' => $cur['revision'], 'serverUpdated' => $cur['updated'], 'serverState' => $cur['state']], 409);
        }
        $decisions = is_array($body['decisions'] ?? null) ? $body['decisions'] : [];
        $preserveRights = ($body['preserveExistingRights'] ?? true) !== false;
        $applyResume = ($body['applyResumePosition'] ?? true) !== false;
        $applied = SelectiveRestore::apply($cur['state'], $cur['revision'], $cp['partial'], $cp['manifest'], $decisions, [], $preserveRights, $applyResume);
        $res = Storage::writeState($applied['nextState'], $cur['revision'], false, 'partial-restore');
        cs8_json(['ok' => true, 'stats' => $applied['stats'], ...$res]);
    }

    if ($route === 'checkpoint' && $method === 'DELETE') {
        Checkpoints::delete((string)($_GET['id'] ?? ''));
        cs8_json(['ok' => true]);
    }

    if ($route === 'history/archive' && $method === 'GET') {
        $year = isset($_GET['year']) ? (string)$_GET['year'] : null;
        $offset = isset($_GET['offset']) ? (int)$_GET['offset'] : 0;
        $limit = isset($_GET['limit']) ? (int)$_GET['limit'] : 100;
        cs8_json(['ok' => true, ...Storage::readArchivedHistory($year, $offset, $limit)]);
    }

    if ($route === 'backup/cancel' && $method === 'POST') {
        $body = cs8_read_json_body(64 * 1024);
        Archive::cancelStage((string)($body['stageId'] ?? ''));
        cs8_json(['ok' => true]);
    }

    if ($route === 'system/compat' && $method === 'GET') {
        $cfg = Config::getRuntimeConfig();
        cs8_json([
            'compat' => Compat::run(Config::getDataDir()),
            'disk' => Storage::getDiskStats(),
            'storageMode' => $cfg['storageMode'] ?? 'unknown',
            'dataDir' => Config::getDataDir()
        ]);
    }

    cs8_json(['error' => 'NOT_FOUND', 'message' => 'Unbekannter API-Endpunkt.'], 404);
} catch (InvalidArgumentException $e) {
    cs8_json(['error' => 'VALIDATION_ERROR', 'message' => $e->getMessage()], 400);
} catch (Throwable $e) {
    cs8_json(['error' => 'SERVER_ERROR', 'message' => $e->getMessage()], 500);
}
