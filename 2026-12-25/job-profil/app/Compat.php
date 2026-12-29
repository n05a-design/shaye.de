<?php
declare(strict_types=1);

if (!defined('CS8_APP')) {
    http_response_code(403);
    exit('Forbidden');
}

final class Compat
{
    public static function parseIniBytes(string $val): int
    {
        $val = trim($val);
        if ($val === '' || $val === '-1') {
            return 0;
        }
        $unit = strtolower(substr($val, -1));
        $num = (float)$val;
        return match ($unit) {
            'g' => (int)($num * 1024 * 1024 * 1024),
            'm' => (int)($num * 1024 * 1024),
            'k' => (int)($num * 1024),
            default => (int)$num
        };
    }

    public static function getLimits(): array
    {
        $uploadMax = self::parseIniBytes((string)ini_get('upload_max_filesize'));
        $postMax = self::parseIniBytes((string)ini_get('post_max_size'));
        $memLimit = self::parseIniBytes((string)ini_get('memory_limit'));
        $effectiveSingle = $uploadMax > 0 && $postMax > 0
            ? min($uploadMax, $postMax)
            : ($uploadMax ?: ($postMax ?: 8 * 1024 * 1024));

        // Leave safe overhead for multipart headers & metadata JSON
        $safeChunk = max(256 * 1024, min(2 * 1024 * 1024, (int)floor($effectiveSingle * 0.65)));

        return [
            'uploadMaxBytes' => $uploadMax,
            'postMaxBytes' => $postMax,
            'effectiveSingleUploadBytes' => $effectiveSingle,
            'recommendedChunkBytes' => $safeChunk,
            'maxAppMediaFileBytes' => 64 * 1024 * 1024,
            'maxArchiveEntries' => 2000,
            'maxSingleArchiveBytes' => 500 * 1024 * 1024,
            'recommendedSegmentBytes' => 200 * 1024 * 1024,
            'maxBrowserEncryptBytes' => 96 * 1024 * 1024,
            'maxUploadChunks' => 2048,
            'memoryLimitBytes' => $memLimit,
            'maxExecutionTime' => (int)ini_get('max_execution_time')
        ];
    }

    public static function probeWritableDir(string $dir): array
    {
        $created = false;
        $target = rtrim($dir, '/\\');
        if (!@is_dir($target)) {
            $parent = dirname($target);
            if (!@is_dir($parent) || !@is_writable($parent)) {
                return ['ok' => false, 'reason' => 'Übergeordnetes Verzeichnis nicht beschreibbar (oder durch open_basedir eingeschränkt).'];
            }
            if (!@mkdir($target, 0750, true)) {
                return ['ok' => false, 'reason' => 'Verzeichnis konnte nicht angelegt werden.'];
            }
            $created = true;
        }
        if (!@is_writable($target)) {
            return ['ok' => false, 'reason' => 'Verzeichnis ist nicht beschreibbar.'];
        }
        $probeA = $target . '/.__cs8_probe_' . bin2hex(random_bytes(4));
        $probeB = $probeA . '_renamed';
        $fp = @fopen($probeA, 'wb');
        if ($fp === false) {
            return ['ok' => false, 'reason' => 'Testdatei konnte nicht angelegt werden.'];
        }
        $flockOk = @flock($fp, LOCK_EX);
        $writeOk = @fwrite($fp, 'cs8-probe') === 9 && @fflush($fp);
        $fsyncOk = !function_exists('fsync') || @fsync($fp);
        if ($flockOk) {
            @flock($fp, LOCK_UN);
        }
        @fclose($fp);
        $renameOk = $writeOk && @rename($probeA, $probeB);
        if (is_file($probeB)) {
            @unlink($probeB);
        } elseif (is_file($probeA)) {
            @unlink($probeA);
        }
        if ($created) {
            @rmdir($target);
        }
        if (!$writeOk) {
            return ['ok' => false, 'reason' => 'Schreiben oder Flush (fflush) im Verzeichnis fehlgeschlagen.'];
        }
        if (!$flockOk) {
            return ['ok' => false, 'reason' => 'Dateisperre (flock) auf diesem Speicher nicht unterstützt.'];
        }
        if (!$fsyncOk) {
            return ['ok' => false, 'reason' => 'Synchrones Speichern (fsync) auf diesem Dateisystem fehlgeschlagen.'];
        }
        if (!$renameOk) {
            return ['ok' => false, 'reason' => 'Atomares Umbenennen (rename) im Verzeichnis fehlgeschlagen.'];
        }
        return [
            'ok' => true,
            'flock' => true,
            'fsync' => true,
            'atomicRename' => true,
            'reason' => 'Beschreibbar (flock, fsync & atomares rename verifiziert)'
        ];
    }

    public static function outsideDocumentRoot(string $dir): bool
    {
        $doc = realpath((string)($_SERVER['DOCUMENT_ROOT'] ?? ''));
        $root = realpath(CS8_ROOT);
        $parent = realpath(dirname($dir));
        if (!$doc || !$root || !$parent || !str_starts_with($dir, '/') || is_link($dir)) {
            return false;
        }
        $candidate = is_dir($dir) ? realpath($dir) : $parent . '/' . basename($dir);
        if (!$candidate) return false;
        $publicRoots = [$doc, $root];
        $parts = explode('/', trim($doc, '/'));
        $html = array_search('html', $parts, true);
        if ($html !== false) $publicRoots[] = '/' . implode('/', array_slice($parts, 0, $html + 1));
        foreach ($publicRoots as $public) {
            if ($candidate === $public || str_starts_with($candidate . '/', $public . '/') || str_starts_with($public . '/', $candidate . '/')) return false;
        }
        return true;
    }

    public static function candidateStoragePaths(): array
    {
        $doc = realpath((string)($_SERVER['DOCUMENT_ROOT'] ?? ''));
        if (!$doc) return [];
        // If a subdomain is nested below /html, prefer above /html, not its public sibling.
        $base = dirname($doc);
        $parts = explode('/', trim($doc, '/'));
        $html = array_search('html', $parts, true);
        if ($html !== false) $base = '/' . implode('/', array_slice($parts, 0, $html));
        $suffix = substr(hash('sha256', realpath(CS8_ROOT) ?: CS8_ROOT), 0, 12);
        $paths = array_unique([$base . '/studio-data-' . $suffix, $base . '/files/studio-data-' . $suffix]);
        $candidates = [];
        foreach ($paths as $i => $path) {
            $safe = self::outsideDocumentRoot($path);
            $probe = $safe ? self::probeWritableDir($path) : ['ok' => false, 'reason' => 'Pfad nicht sicher außerhalb des DocumentRoot oder Elternordner fehlt.'];
            $candidates[] = ['id' => 'outside-' . $i, 'label' => 'Privater Speicher außerhalb des Webroots', 'path' => $path, 'mode' => 'outside-webroot', 'writable' => $probe['ok'], 'reason' => $probe['reason']];
        }
        return $candidates;
    }

    public static function run(?string $activeDataDir = null): array
    {
        $checks = [];
        $criticalPassed = true;
        $warnings = [];

        $phpOk = version_compare(PHP_VERSION, '8.2.0', '>=');
        $checks[] = [
            'name' => 'PHP-Version',
            'status' => $phpOk ? 'ok' : 'error',
            'detail' => 'Installiert: PHP ' . PHP_VERSION . ' (erforderlich: >= 8.2, empfohlen: 8.4)'
        ];
        if (!$phpOk) {
            $criticalPassed = false;
        }

        $isHttps = cs8_is_https();
        $isLocal = cs8_is_local_loopback();
        $allowLocalHttp = $isLocal;
        $httpsOk = $isHttps || $allowLocalHttp;
        $checks[] = [
            'name' => 'HTTPS-Transportverschlüsselung',
            'status' => $isHttps ? 'ok' : ($allowLocalHttp ? 'warn' : 'error'),
            'detail' => $isHttps
                ? 'HTTPS aktiv'
                : ($allowLocalHttp ? 'Kein HTTPS (nur lokal auf Loopback für Tests toleriert)' : 'Kein HTTPS erkannt – produktive Anmeldung über unverschlüsseltes HTTP blockiert.')
        ];
        if (!$httpsOk) {
            $criticalPassed = false;
        }
        if (!$isHttps && $allowLocalHttp) {
            $warnings[] = 'Kein HTTPS aktiv (auf Produktiv-Subdomain zwingend HTTPS aktivieren).';
        }

        $requiredExt = ['json', 'session', 'fileinfo', 'openssl', 'zip', 'dom', 'libxml'];
        foreach ($requiredExt as $ext) {
            $loaded = extension_loaded($ext);
            $checks[] = [
                'name' => "PHP-Erweiterung: {$ext}",
                'status' => $loaded ? 'ok' : 'error',
                'detail' => $loaded ? 'Aktiv' : 'Fehlt (muss im Hosting aktiviert werden)'
            ];
            if (!$loaded) {
                $criticalPassed = false;
            }
        }

        foreach (['mbstring'] as $optExt) {
            $loaded = extension_loaded($optExt);
            $checks[] = [
                'name' => "Empfohlene Erweiterung: {$optExt}",
                'status' => $loaded ? 'ok' : 'warn',
                'detail' => $loaded ? 'Aktiv' : ($optExt === 'zip' ? 'Fehlt – reiner PHP-ZIP-Fallback aktiv' : 'Fehlt')
            ];
        }

        $cryptoOk = function_exists('random_bytes') && function_exists('password_hash') && function_exists('hash_hmac');
        $checks[] = [
            'name' => 'Kryptografische Funktionen',
            'status' => $cryptoOk ? 'ok' : 'error',
            'detail' => $cryptoOk ? 'random_bytes, password_hash & hash_hmac verfügbar' : 'Fehlen'
        ];
        if (!$cryptoOk) {
            $criticalPassed = false;
        }

        $webrootWritable = is_writable(CS8_ROOT);
        $checks[] = [
            'name' => 'Schreibzugriff Installationsordner (für config.local.php)',
            'status' => $webrootWritable || is_file(Config::configPath()) ? 'ok' : 'error',
            'detail' => $webrootWritable ? 'Beschreibbar' : (is_file(Config::configPath()) ? 'config.local.php vorhanden' : 'Nicht beschreibbar')
        ];
        if (!$webrootWritable && !is_file(Config::configPath())) {
            $criticalPassed = false;
        }

        $limits = self::getLimits();
        $openBasedir = (string)ini_get('open_basedir');
        $checks[] = [
            'name' => 'open_basedir & Session-Isolation',
            'status' => 'ok',
            'detail' => ($openBasedir !== '' ? "open_basedir aktiv ({$openBasedir})" : 'Kein open_basedir-Limit') .
                ' · session.gc_maxlifetime=' . (string)ini_get('session.gc_maxlifetime') . 's'
        ];
        if ($activeDataDir !== null) {
            $storageProbe = self::probeWritableDir($activeDataDir);
            $checks[] = [
                'name' => 'Speicherintegrität (flock, fsync, atomares rename)',
                'status' => $storageProbe['ok'] ? 'ok' : 'error',
                'detail' => $storageProbe['reason']
            ];
            if (!$storageProbe['ok']) {
                $criticalPassed = false;
            }
            $sessPath = rtrim($activeDataDir, '/\\') . '/sessions';
            $sessOk = @is_dir($sessPath) && @is_writable($sessPath);
            $checks[] = [
                'name' => 'Isoliertes Session-Verzeichnis',
                'status' => $sessOk ? 'ok' : 'error',
                'detail' => $sessOk ? "Beschreibbar ({$sessPath})" : 'Privater Session-Ordner fehlt oder nicht beschreibbar'
            ];
            if (!$sessOk) {
                $criticalPassed = false;
            }
        }
        if ($limits['maxExecutionTime'] > 0 && $limits['maxExecutionTime'] < 30) {
            $warnings[] = "Niedrige max_execution_time ({$limits['maxExecutionTime']}s) – für große .career-Exporte im CloudPit ggf. erhöhen.";
        }
        $freeDisk = @disk_free_space($activeDataDir && @is_dir($activeDataDir) ? $activeDataDir : CS8_ROOT);

        return [
            'criticalPassed' => $criticalPassed,
            'warnings' => $warnings,
            'checks' => $checks,
            'limits' => $limits,
            'freeDiskBytes' => is_float($freeDisk) || is_int($freeDisk) ? (int)$freeDisk : null,
            'candidates' => $activeDataDir === null ? self::candidateStoragePaths() : [],
            'phpVersion' => PHP_VERSION,
            'https' => $isHttps,
            'installPath' => cs8_base_path() ?: '/'
        ];
    }
}
