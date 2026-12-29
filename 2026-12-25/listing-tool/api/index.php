<?php
declare(strict_types=1);

define('LD2_APP', true);
define('LD2_ROOT', dirname(__DIR__));

require_once LD2_ROOT . '/app/bootstrap.php';

ld2_require_secure_transport();
ld2_start_session();

$route = (string)($_GET['route'] ?? '');
$method = strtoupper((string)($_SERVER['REQUEST_METHOD'] ?? 'GET'));

try {
    if ($route === 'system/health' && $method === 'GET') {
        ld2_json([
            'ok' => true,
            'version' => LD2_VERSION,
            'schemaVersion' => LD2_SCHEMA_VERSION,
            'installed' => Config::isInstalled(),
            'authenticated' => Auth::isAuthenticated(),
            'https' => ld2_is_https()
        ]);
    }

    if (!Config::isInstalled()) {
        ld2_json(['error' => 'NOT_INSTALLED', 'message' => 'Anwendung ist noch nicht eingerichtet.'], 503);
    }

    // Login MUST verify CSRF token (LD201-005)
    if ($route === 'auth/login' && $method === 'POST') {
        Security::verifyCsrf();
        $body = ld2_read_json_body(64 * 1024);
        $res = Auth::login((string)($body['username'] ?? ''), (string)($body['password'] ?? ''));
        ld2_json(['ok' => true, ...$res]);
    }

    if ($route === 'auth/logout' && $method === 'POST') {
        if (Auth::isAuthenticated()) {
            Security::verifyCsrf();
        }
        Auth::logout();
        ld2_json(['ok' => true]);
    }

    if ($route === 'auth/session' && $method === 'GET') {
        if (!Auth::isAuthenticated()) {
            session_write_close();
            ld2_json(['authenticated' => false], 401);
        }
        $csrf = (string)$_SESSION['csrf'];
        session_write_close();
        $acc = Auth::readAccount();
        ld2_json([
            'authenticated' => true,
            'username' => $acc['username'] ?? '',
            'csrfToken' => $csrf
        ]);
    }

    Auth::requireAuth();

    $mutating = in_array($method, ['POST', 'PUT', 'PATCH', 'DELETE'], true);
    if ($mutating) {
        Security::verifyCsrf();
    }

    if ($route === 'auth/password' && $method === 'POST') {
        $body = ld2_read_json_body(64 * 1024);
        $res = Auth::changePassword((string)($body['currentPassword'] ?? ''), (string)($body['newPassword'] ?? ''));
        session_write_close();
        ld2_json($res);
    }

    // Release PHP session file lock before acquiring workspace lock or streaming files
    session_write_close();

    if ($route === 'auth/recovery-key' && $method === 'GET') {
        $rk = Auth::ensureRecoveryKey();
        ld2_json(['ok' => true, ...$rk]);
    }

    $workspaceLock = Storage::acquireWorkspaceLock($method !== 'GET');

    // --- State Sync ---
    if ($route === 'state' && $method === 'GET') {
        $data = Storage::readState();
        header('ETag: "' . $data['sha256'] . '"');
        ld2_json($data);
    }

    if ($route === 'state' && $method === 'PUT') {
        $body = ld2_read_json_body(32 * 1024 * 1024);
        if (!isset($body['state']) || !is_array($body['state'])) {
            ld2_json(['error' => 'Fehlendes state-Objekt.'], 400);
        }
        if (!isset($body['expectedRevision']) || !is_int($body['expectedRevision']) || $body['expectedRevision'] < 1) {
            ld2_json(['error' => 'Gültige expectedRevision erforderlich.'], 400);
        }
        $expectedRev = $body['expectedRevision'];
        $force = ($body['force'] ?? false) === true;
        $reason = is_string($body['reason'] ?? null) ? $body['reason'] : ($force ? 'conflict-override' : 'autosave');
        Storage::readState();
        $res = Storage::writeState($body['state'], $expectedRev, $force, $reason);
        if (!empty($res['conflict'])) {
            ld2_json($res, 409);
        }
        ld2_json($res);
    }

    // --- Media ---
    if ($route === 'media' && $method === 'GET') {
        ld2_json(['items' => Storage::readMediaIndex()]);
    }

    if ($route === 'media/integrity' && $method === 'GET') {
        $cur = Storage::readState();
        ld2_json(Storage::verifyMediaIntegrity($cur['state'], true));
    }

    if ($route === 'media/gc' && $method === 'POST') {
        $cur = Storage::readState();
        $res = Storage::garbageCollectMedia($cur['state'], false, 3600);
        ld2_json(['ok' => true] + $res);
    }

    if ($route === 'media/upload' && $method === 'POST') {
        $id = Security::sanitizeId((string)($_POST['id'] ?? ''));
        $role = ($_POST['role'] ?? 'photo') === 'receipt' ? 'receipt' : 'photo';
        if ($id === null) {
            ld2_json(['error' => 'Ungültige Medien-ID.'], 400);
        }
        if (empty($_FILES['original']['tmp_name']) || (int)($_FILES['original']['error'] ?? 1) !== UPLOAD_ERR_OK) {
            ld2_json(['error' => 'Upload fehlgeschlagen oder Datei überschreitet Hosting-Limit.'], 400);
        }
        $dataDir = Config::getDataDir();
        $tmpOrig = $dataDir . '/tmp/up_' . bin2hex(random_bytes(8));
        if (!move_uploaded_file($_FILES['original']['tmp_name'], $tmpOrig)) {
            if (!rename($_FILES['original']['tmp_name'], $tmpOrig)) {
                ld2_json(['error' => 'Temporäre Upload-Datei konnte nicht verschoben werden.'], 500);
            }
        }
        $tmpThumb = null;
        if (!empty($_FILES['thumb']['tmp_name']) && (int)($_FILES['thumb']['error'] ?? 1) === UPLOAD_ERR_OK) {
            $tmpThumb = $dataDir . '/tmp/th_' . bin2hex(random_bytes(8));
            if (!move_uploaded_file($_FILES['thumb']['tmp_name'], $tmpThumb)) {
                @rename($_FILES['thumb']['tmp_name'], $tmpThumb);
            }
        }
        try {
            $entry = Storage::storeUploadedMedia($id, $tmpOrig, (string)($_FILES['original']['name'] ?? 'upload.bin'), $role, $tmpThumb);
            ld2_json(['ok' => true, 'entry' => $entry]);
        } catch (Throwable $e) {
            @unlink($tmpOrig);
            if ($tmpThumb) {
                @unlink($tmpThumb);
            }
            $code = str_contains($e->getMessage(), 'MEDIA_ID_CONFLICT') ? 409 : 400;
            ld2_json(['error' => $e->getMessage()], $code);
        }
    }

    // Shared chunk helpers
    $initChunkSession = static function (array $meta): array {
        $totalChunks = (int)($meta['totalChunks'] ?? 0);
        if ($totalChunks < 1 || $totalChunks > 2048) {
            ld2_json(['error' => 'Ungültige Chunk-Initialisierung (erlaubt: 1–2048 Chunks).'], 400);
        }
        Storage::cleanupStaleTmp();
        $uploadId = 'chk_' . bin2hex(random_bytes(8));
        $dir = Config::getDataDir() . '/tmp/chunks/' . $uploadId;
        if (!mkdir($dir, 0750, true)) {
            throw new RuntimeException('Upload-Verzeichnis konnte nicht erstellt werden.');
        }
        Storage::atomicWrite($dir . '/meta.json', json_encode($meta + ['created' => time()], JSON_THROW_ON_ERROR));
        return ['uploadId' => $uploadId];
    };

    $saveChunkPart = static function (): void {
        $uploadId = (string)($_POST['uploadId'] ?? '');
        $index = (int)($_POST['index'] ?? -1);
        if (!preg_match('/^chk_[a-f0-9]{16}$/', $uploadId) || $index < 0 || $index >= 2048) {
            ld2_json(['error' => 'Ungültige Chunk-Parameter.'], 400);
        }
        $dir = Config::getDataDir() . '/tmp/chunks/' . $uploadId;
        if (!is_dir($dir) || empty($_FILES['chunk']['tmp_name'])) {
            ld2_json(['error' => 'Upload-Sitzung nicht gefunden oder Chunk fehlt.'], 400);
        }
        $meta = is_file($dir . '/meta.json') ? (json_decode((string)file_get_contents($dir . '/meta.json'), true) ?: []) : [];
        if ($index >= (int)($meta['totalChunks'] ?? 0) || (int)($_FILES['chunk']['error'] ?? UPLOAD_ERR_NO_FILE) !== UPLOAD_ERR_OK) {
            ld2_json(['error' => 'Ungültiger oder unvollständiger Chunk.'], 400);
        }
        $chunkSize = filesize($_FILES['chunk']['tmp_name']);
        if ($chunkSize === false || $chunkSize < 1) {
            ld2_json(['error' => 'Leerer Chunk.'], 400);
        }
        $dest = "{$dir}/part_{$index}";
        $acc = $chunkSize;
        foreach (glob($dir . '/part_*') ?: [] as $part) {
            if ($part === $dest) continue;
            $size = filesize($part);
            if ($size === false) throw new RuntimeException('Chunk-Größe nicht lesbar.');
            $acc += $size;
        }
        $maxCap = (($meta['kind'] ?? 'media') === 'media') ? (34 * 1024 * 1024) : (Archive::MAX_TOTAL_UNCOMPRESSED + 16 * 1024 * 1024);
        if ($acc > $maxCap) {
            Archive::removeDirectory($dir);
            ld2_json(['error' => 'Kumulierte Upload-Größe überschreitet das zulässige Sicherheitslimit.'], 413);
        }
        if (!move_uploaded_file($_FILES['chunk']['tmp_name'], $dest)) {
            throw new RuntimeException('Chunk konnte nicht gespeichert werden.');
        }
        clearstatcache(true, $dest);
        if (filesize($dest) !== $chunkSize) {
            @unlink($dest);
            throw new RuntimeException('Chunk unvollständig gespeichert.');
        }
        ld2_json(['ok' => true, 'index' => $index]);
    };

    $cancelChunkSession = static function (): void {
        $body = ld2_read_json_body(32 * 1024);
        $uploadId = (string)($body['uploadId'] ?? '');
        if (preg_match('/^chk_[a-f0-9]{16}$/', $uploadId)) {
            Archive::removeDirectory(Config::getDataDir() . '/tmp/chunks/' . $uploadId);
        }
        ld2_json(['ok' => true]);
    };

    $assembleChunks = static function (string $uploadId): array {
        if (!preg_match('/^chk_[a-f0-9]{16}$/', $uploadId)) {
            ld2_json(['error' => 'Ungültige Upload-ID.'], 400);
        }
        $dataDir = Config::getDataDir();
        $dir = $dataDir . '/tmp/chunks/' . $uploadId;
        $meta = is_file($dir . '/meta.json') ? json_decode((string)file_get_contents($dir . '/meta.json'), true) : null;
        if (!is_array($meta)) {
            ld2_json(['error' => 'Upload-Metadaten fehlen.'], 404);
        }
        $assembled = $dataDir . '/tmp/asm_' . bin2hex(random_bytes(8));
        $out = fopen($assembled, 'wb');
        if ($out === false) {
            ld2_json(['error' => 'Temporäre Zieldatei fehlgeschlagen.'], 500);
        }
        for ($i = 0; $i < (int)$meta['totalChunks']; $i++) {
            $part = "{$dir}/part_{$i}";
            if (!is_file($part)) {
                fclose($out);
                @unlink($assembled);
                ld2_json(['error' => "Fehlender Chunk {$i}."], 400);
            }
            $in = fopen($part, 'rb');
            $size = filesize($part);
            $written = $in ? stream_copy_to_stream($in, $out) : false;
            if ($in) fclose($in);
            if ($size === false || $written !== $size) {
                fclose($out);
                @unlink($assembled);
                throw new RuntimeException('Chunk konnte nicht vollständig zusammengesetzt werden.');
            }
        }
        fclose($out);
        return ['dir' => $dir, 'meta' => $meta, 'path' => $assembled];
    };

    if ($route === 'media/chunk-init' && $method === 'POST') {
        $body = ld2_read_json_body(64 * 1024);
        $id = Security::sanitizeId((string)($body['id'] ?? ''));
        $role = ($body['role'] ?? 'photo') === 'receipt' ? 'receipt' : 'photo';
        $filename = (string)($body['filename'] ?? 'upload.bin');
        $totalChunks = (int)($body['totalChunks'] ?? 0);
        if ($id === null) {
            ld2_json(['error' => 'Ungültige Medien-ID.'], 400);
        }
        $created = $initChunkSession(['kind' => 'media', 'id' => $id, 'role' => $role, 'filename' => $filename, 'totalChunks' => $totalChunks]);
        ld2_json(['ok' => true, 'uploadId' => $created['uploadId']]);
    }

    if ($route === 'media/chunk-part' && $method === 'POST') {
        $saveChunkPart();
    }

    if ($route === 'media/chunk-cancel' && $method === 'POST') {
        $cancelChunkSession();
    }

    if ($route === 'media/chunk-commit' && $method === 'POST') {
        $asm = $assembleChunks((string)($_POST['uploadId'] ?? ''));
        $dataDir = Config::getDataDir();
        $meta = $asm['meta'];
        $assembled = $asm['path'];
        $tmpThumb = null;
        if (!empty($_FILES['thumb']['tmp_name']) && (int)($_FILES['thumb']['error'] ?? 1) === UPLOAD_ERR_OK) {
            $tmpThumb = $dataDir . '/tmp/th_' . bin2hex(random_bytes(8));
            if (!move_uploaded_file($_FILES['thumb']['tmp_name'], $tmpThumb)) {
                @rename($_FILES['thumb']['tmp_name'], $tmpThumb);
            }
        }
        try {
            $entry = Storage::storeUploadedMedia(
                (string)$meta['id'],
                $assembled,
                (string)($meta['filename'] ?? 'upload.bin'),
                ($meta['role'] ?? 'photo') === 'receipt' ? 'receipt' : 'photo',
                $tmpThumb
            );
            Archive::removeDirectory($asm['dir']);
            ld2_json(['ok' => true, 'entry' => $entry]);
        } catch (Throwable $e) {
            @unlink($assembled);
            if ($tmpThumb) {
                @unlink($tmpThumb);
            }
            Archive::removeDirectory($asm['dir']);
            $code = str_contains($e->getMessage(), 'MEDIA_ID_CONFLICT') ? 409 : 400;
            ld2_json(['error' => $e->getMessage()], $code);
        }
    }

    if ($route === 'media/file' && $method === 'GET') {
        $id = (string)($_GET['id'] ?? '');
        $variant = (string)($_GET['variant'] ?? 'orig');
        if (!in_array($variant, ['orig', 'thumb'], true)) {
            $variant = 'orig';
        }
        $resolved = Storage::resolveMediaFile($id, $variant);
        if ($resolved === null) {
            ld2_json(['error' => 'Datei nicht gefunden.'], 404);
        }
        Storage::releaseWorkspaceLock($workspaceLock);

        $mime = $resolved['mime'];
        $isPdf = $mime === 'application/pdf';
        ld2_send_security_headers(false, $isPdf ? 'SAMEORIGIN' : 'DENY');
        if ($isPdf) {
            header("Content-Security-Policy: frame-ancestors 'self'");
        } else {
            header("Content-Security-Policy: default-src 'none'");
        }
        header('Content-Type: ' . $mime);
        header('Content-Length: ' . (string)filesize($resolved['path']));
        $disp = $isPdf && empty($_GET['download']) ? 'inline' : (empty($_GET['download']) ? 'inline' : 'attachment');
        $safeName = preg_replace('/[^a-zA-Z0-9._-]/', '_', $resolved['name']) ?: 'datei';
        header("Content-Disposition: {$disp}; filename=\"{$safeName}\"");
        readfile($resolved['path']);
        exit;
    }

    if ($route === 'media/file' && $method === 'DELETE') {
        $id = (string)($_GET['id'] ?? '');
        $cur = Storage::readState();
        $deleted = Storage::deleteMediaIfUnreferenced($id, $cur['state']);
        ld2_json(['ok' => true, 'deleted' => $deleted]);
    }

    // --- Resource-Efficient Server-Side Article & Batch Exports (LD201-006, LD201-007, LD201-011) ---
    if ($route === 'export/article-zip' && $method === 'POST') {
        $body = ld2_read_json_body(64 * 1024);
        $articleId = Security::sanitizeId((string)($body['articleId'] ?? ''));
        $photosOnly = !empty($body['photosOnly']);
        $expectedRev = isset($body['expectedRevision']) ? (int)$body['expectedRevision'] : 0;

        $cur = Storage::readState();
        if ($expectedRev !== (int)$cur['revision']) {
            ld2_json(['error' => 'REVISION_MISMATCH', 'message' => 'Serverstand weicht ab. Bitte zuerst synchronisieren.', 'serverRevision' => $cur['revision']], 409);
        }

        $article = null;
        foreach (($cur['state']['articles'] ?? []) as $a) {
            if (($a['id'] ?? '') === $articleId) {
                $article = $a;
                break;
            }
        }
        if ($article === null) {
            ld2_json(['error' => 'Artikel nicht gefunden.'], 404);
        }

        $sellerProfile = is_array($cur['state']['sellerProfile'] ?? null) ? $cur['state']['sellerProfile'] : [];
        $zipPath = Archive::exportArticleZip($article, $sellerProfile, $photosOnly);
        register_shutdown_function(static function () use ($zipPath): void {
            if (is_file($zipPath)) {
                @unlink($zipPath);
            }
        });
        Storage::releaseWorkspaceLock($workspaceLock);

        $slug = Archive::slugify((string)($article['fields']['title'] ?? ''), 'artikel');
        $fname = $slug . ($photosOnly ? '-ebay-fotos.zip' : '-chatgpt-paket.zip');
        ld2_send_security_headers(false);
        header('Content-Type: application/zip');
        header('Content-Length: ' . (string)filesize($zipPath));
        header("Content-Disposition: attachment; filename=\"{$fname}\"");
        readfile($zipPath);
        exit;
    }

    if (in_array($route, ['export/article-dossier', 'export/article-prompt'], true) && $method === 'GET') {
        $articleId = Security::sanitizeId((string)($_GET['id'] ?? ''));
        $expectedRev = isset($_GET['expectedRevision']) ? (int)$_GET['expectedRevision'] : 0;
        $cur = Storage::readState();
        if ($expectedRev !== (int)$cur['revision']) {
            ld2_json(['error' => 'REVISION_MISMATCH', 'message' => 'Serverstand weicht ab. Bitte zuerst synchronisieren.', 'serverRevision' => $cur['revision']], 409);
        }
        $article = null;
        foreach (($cur['state']['articles'] ?? []) as $a) {
            if (($a['id'] ?? '') === $articleId) {
                $article = $a;
                break;
            }
        }
        if ($article === null) {
            ld2_json(['error' => 'Artikel nicht gefunden.'], 404);
        }
        $sellerProfile = is_array($cur['state']['sellerProfile'] ?? null) ? $cur['state']['sellerProfile'] : [];
        if ($route === 'export/article-prompt') {
            ld2_json(['ok' => true, 'revision' => $cur['revision'], 'prompt' => Archive::buildVerifiedArticlePrompt($article, $sellerProfile)]);
        }
        $html = Archive::buildStandaloneDossierHtml($article, $sellerProfile);
        Storage::releaseWorkspaceLock($workspaceLock);

        $slug = Archive::slugify((string)($article['fields']['title'] ?? ''), 'artikel');
        ld2_send_security_headers(false);
        header('Content-Type: text/html; charset=utf-8');
        header("Content-Disposition: attachment; filename=\"{$slug}-dossier.html\"");
        echo $html;
        exit;
    }

    if ($route === 'export/batch-zip' && $method === 'POST') {
        $body = ld2_read_json_body(256 * 1024);
        $expectedRev = isset($body['expectedRevision']) ? (int)$body['expectedRevision'] : 0;
        $articleIds = is_array($body['articleIds'] ?? null) ? $body['articleIds'] : [];
        if (count($articleIds) === 0 && is_array($body['items'] ?? null)) {
            $articleIds = array_map(static fn ($x) => (string)($x['articleId'] ?? ''), $body['items']);
        }
        if (count($articleIds) === 0 || count($articleIds) > 100) {
            ld2_json(['error' => 'Bitte zwischen 1 und 100 Artikel für den Sammel-Export wählen.'], 400);
        }

        $cur = Storage::readState();
        if ($expectedRev !== (int)$cur['revision']) {
            ld2_json(['error' => 'REVISION_MISMATCH', 'message' => 'Serverstand weicht ab. Bitte zuerst synchronisieren.', 'serverRevision' => $cur['revision']], 409);
        }

        $artMap = [];
        foreach (($cur['state']['articles'] ?? []) as $a) {
            $artMap[(string)$a['id']] = $a;
        }
        $selectedArticles = [];
        foreach ($articleIds as $rawId) {
            $aid = Security::sanitizeId((string)$rawId);
            if ($aid === null || !isset($artMap[$aid])) {
                ld2_json(['error' => "Artikel {$rawId} nicht gefunden."], 404);
            }
            $selectedArticles[] = $artMap[$aid];
        }

        $sellerProfile = is_array($cur['state']['sellerProfile'] ?? null) ? $cur['state']['sellerProfile'] : [];
        $zipPath = Archive::exportBatchZip($selectedArticles, $sellerProfile);
        register_shutdown_function(static function () use ($zipPath): void {
            if (is_file($zipPath)) {
                @unlink($zipPath);
            }
        });
        Storage::releaseWorkspaceLock($workspaceLock);

        $fname = 'listing-desk-sammelpaket-' . gmdate('Y-m-d') . '.zip';
        ld2_send_security_headers(false);
        header('Content-Type: application/zip');
        header('Content-Length: ' . (string)filesize($zipPath));
        header("Content-Disposition: attachment; filename=\"{$fname}\"");
        readfile($zipPath);
        exit;
    }

    // --- Backup & Import ---
    if ($route === 'backup/preflight' && $method === 'GET') {
        $cur = Storage::readState();
        ld2_json(Archive::preflightExport($cur['state']));
    }

    if ($route === 'backup/export-json' && $method === 'GET') {
        $cur = Storage::readState();
        $payload = [
            'format' => 'listing-desk-v2',
            'version' => 2,
            'appVersion' => LD2_VERSION,
            'exportedAt' => gmdate('c'),
            'state' => $cur['state']
        ];
        $json = json_encode($payload, JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES) ?: '{}';
        Storage::releaseWorkspaceLock($workspaceLock);
        ld2_send_security_headers(false);
        header('Content-Type: application/json; charset=utf-8');
        header('Content-Disposition: attachment; filename="listing-desk-v2-metadaten-' . gmdate('Y-m-d') . '.json"');
        echo $json;
        exit;
    }

    if ($route === 'backup/export-pack' && $method === 'GET') {
        $cur = Storage::readState();
        $zipPath = Archive::exportWorkspaceZip($cur['state']);
        register_shutdown_function(static function () use ($zipPath): void {
            if (is_file($zipPath)) {
                @unlink($zipPath);
            }
        });
        Storage::releaseWorkspaceLock($workspaceLock);

        ld2_send_security_headers(false);
        header('Content-Type: application/zip');
        header('Content-Length: ' . (string)filesize($zipPath));
        header('Content-Disposition: attachment; filename="listing-desk-v2-komplett-' . gmdate('Y-m-d') . '.listingpack"');
        readfile($zipPath);
        exit;
    }

    if ($route === 'backup/stage' && $method === 'POST') {
        if (empty($_FILES['file']['tmp_name']) || (int)($_FILES['file']['error'] ?? 1) !== UPLOAD_ERR_OK) {
            ld2_json(['error' => 'Backup-Datei fehlt oder überschreitet Hosting-Limit.'], 400);
        }
        $dataDir = Config::getDataDir();
        $tmpFile = $dataDir . '/tmp/imp_' . bin2hex(random_bytes(8));
        if (!move_uploaded_file($_FILES['file']['tmp_name'], $tmpFile)) {
            if (!rename($_FILES['file']['tmp_name'], $tmpFile)) {
                ld2_json(['error' => 'Importdatei konnte nicht zwischengespeichert werden.'], 500);
            }
        }
        try {
            $summary = Archive::stageImport($tmpFile, (string)($_FILES['file']['name'] ?? 'backup.json'), Storage::readRestoreBaseline());
            @unlink($tmpFile);
            ld2_json(['ok' => true] + $summary);
        } catch (Throwable $e) {
            @unlink($tmpFile);
            ld2_json(['error' => $e->getMessage()], 400);
        }
    }

    if ($route === 'backup/chunk-init' && $method === 'POST') {
        $body = ld2_read_json_body(64 * 1024);
        $filename = (string)($body['filename'] ?? 'backup.listingpack');
        $totalChunks = (int)($body['totalChunks'] ?? 0);
        $created = $initChunkSession(['kind' => 'backup', 'filename' => $filename, 'totalChunks' => $totalChunks]);
        ld2_json(['ok' => true, 'uploadId' => $created['uploadId']]);
    }

    if ($route === 'backup/chunk-part' && $method === 'POST') {
        $saveChunkPart();
    }

    if ($route === 'backup/chunk-cancel' && $method === 'POST') {
        $cancelChunkSession();
    }

    if ($route === 'backup/chunk-stage' && $method === 'POST') {
        $body = ld2_read_json_body(32 * 1024);
        $asm = $assembleChunks((string)($body['uploadId'] ?? ''));
        try {
            $summary = Archive::stageImport($asm['path'], (string)($asm['meta']['filename'] ?? 'backup.listingpack'), Storage::readRestoreBaseline());
            @unlink($asm['path']);
            Archive::removeDirectory($asm['dir']);
            ld2_json(['ok' => true] + $summary);
        } catch (Throwable $e) {
            @unlink($asm['path']);
            Archive::removeDirectory($asm['dir']);
            ld2_json(['error' => $e->getMessage()], 400);
        }
    }

    if ($route === 'backup/commit' && $method === 'POST') {
        $body = ld2_read_json_body(32 * 1024);
        $stageId = (string)($body['stageId'] ?? '');
        $mode = (string)($body['mode'] ?? 'merge');
        $res = Archive::commitImport($stageId, $mode);
        ld2_json($res);
    }

    // --- Recovery & Checkpoints ---
    if ($route === 'recovery/list' && $method === 'GET') {
        ld2_json(['items' => Storage::listRecoveryPoints()]);
    }

    if ($route === 'recovery/restore' && $method === 'POST') {
        $body = ld2_read_json_body(16 * 1024);
        $revision = $body['expectedRevision'] ?? null;
        if (!is_int($revision) || $revision < 1) {
            throw new InvalidArgumentException('Gültige expectedRevision erforderlich.');
        }
        $res = Storage::restoreRecoveryPoint((string)($body['id'] ?? ''), $revision);
        ld2_json($res);
    }

    if ($route === 'checkpoints/list' && $method === 'GET') {
        ld2_json(['items' => Storage::listCheckpoints()]);
    }

    if ($route === 'checkpoints/create' && $method === 'POST') {
        $body = ld2_read_json_body(16 * 1024);
        $item = Storage::createCheckpoint((string)($body['label'] ?? ''));
        ld2_json(['ok' => true, 'item' => $item]);
    }

    if ($route === 'checkpoints/restore' && $method === 'POST') {
        $body = ld2_read_json_body(16 * 1024);
        $revision = $body['expectedRevision'] ?? null;
        if (!is_int($revision) || $revision < 1) {
            throw new InvalidArgumentException('Gültige expectedRevision erforderlich.');
        }
        $res = Storage::restoreCheckpoint((string)($body['id'] ?? ''), $revision);
        ld2_json($res);
    }

    if ($route === 'checkpoints/delete' && $method === 'DELETE') {
        Storage::deleteCheckpoint((string)($_GET['id'] ?? ''));
        ld2_json(['ok' => true]);
    }

    // --- Diagnostics ---
    if ($route === 'system/diagnostics' && $method === 'GET') {
        $dataDir = Config::getDataDir();
        $cur = Storage::readState();
        $compat = Compat::run($dataDir);
        $disk = Storage::diskStats();
        $integrity = Storage::verifyMediaIntegrity($cur['state'], true);
        $preflight = Archive::preflightExport($cur['state']);
        ld2_json([
            'ok' => true,
            'version' => LD2_VERSION,
            'schemaVersion' => LD2_SCHEMA_VERSION,
            'phpVersion' => PHP_VERSION,
            'phpSapi' => PHP_SAPI,
            'serverSoftware' => (string)($_SERVER['SERVER_SOFTWARE'] ?? 'unknown'),
            'setupLocked' => is_file(Config::configPath()),
            'https' => ld2_is_https(),
            'dataDir' => $dataDir,
            'compat' => $compat,
            'disk' => $disk,
            'mediaIntegrity' => [
                'ok' => $integrity['ok'],
                'verifiedCount' => $integrity['verifiedCount'],
                'totalReferenced' => $integrity['totalReferenced'],
                'missingCount' => count($integrity['missing'] ?? []),
                'hashMismatchCount' => count($integrity['hashMismatch'] ?? []),
                'roleMismatchCount' => count($integrity['roleMismatch'] ?? [])
            ],
            'preflight' => [
                'ok' => $preflight['ok'],
                'articleCount' => $preflight['articleCount'],
                'mediaCount' => $preflight['mediaCount'],
                'estimatedBytes' => $preflight['estimatedBytes'],
                'freeDiskBytes' => $preflight['freeDiskBytes'],
                'blockingReasons' => $preflight['blockingReasons']
            ]
        ]);
    }

    ld2_json(['error' => 'NOT_FOUND', 'message' => 'Unbekannte API-Route.'], 404);
} catch (StateCorruptedException $e) {
    ld2_json(['error' => 'STATE_CORRUPTED', 'message' => $e->getMessage()], 500);
} catch (RangeException $e) {
    ld2_json(['error' => 'REVISION_MISMATCH', 'message' => $e->getMessage()], 409);
} catch (InvalidArgumentException $e) {
    ld2_json(['error' => 'VALIDATION_ERROR', 'message' => $e->getMessage()], 400);
} catch (DomainException $e) {
    ld2_json(['error' => 'INTEGRITY_BLOCKED', 'message' => $e->getMessage()], 422);
} catch (Throwable $e) {
    ld2_json(['error' => 'SERVER_ERROR', 'message' => $e->getMessage()], 500);
}
