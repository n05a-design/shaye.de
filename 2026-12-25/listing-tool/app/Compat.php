<?php
declare(strict_types=1);

if (!defined('LD2_APP')) {
    http_response_code(403);
    exit('Forbidden');
}

final class Compat
{
    private const PUBLIC_WEB_DIRS = ['html', 'public_html', 'httpdocs', 'htdocs', 'www', 'web', 'vhosts'];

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

        $safeChunk = max(256 * 1024, min(2 * 1024 * 1024, (int)floor($effectiveSingle * 0.65)));

        return [
            'uploadMaxBytes' => $uploadMax,
            'postMaxBytes' => $postMax,
            'effectiveSingleUploadBytes' => $effectiveSingle,
            'recommendedChunkBytes' => $safeChunk,
            'maxAppMediaFileBytes' => 32 * 1024 * 1024,
            'maxArchiveEntries' => 2000,
            'maxSingleArchiveBytes' => 500 * 1024 * 1024,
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
        $probeA = $target . '/.__ld2_probe_' . bin2hex(random_bytes(4));
        $probeB = $probeA . '_renamed';
        $fp = @fopen($probeA, 'wb');
        if ($fp === false) {
            return ['ok' => false, 'reason' => 'Testdatei konnte nicht angelegt werden.'];
        }
        $flockOk = @flock($fp, LOCK_EX);
        $writeOk = @fwrite($fp, 'ld2-probe') === 9 && @fflush($fp);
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
            return ['ok' => false, 'reason' => 'Synchrones Speichern (fsync) fehlgeschlagen.'];
        }
        if (!$renameOk) {
            return ['ok' => false, 'reason' => 'Atomares Umbenennen (rename) fehlgeschlagen.'];
        }
        return [
            'ok' => true,
            'flock' => true,
            'fsync' => true,
            'atomicRename' => true,
            'reason' => 'Beschreibbar (flock, fsync & atomares rename verifiziert)'
        ];
    }

    /**
     * Checks whether any path component below top-level OS aliases (/var, /tmp, ...) is a symlink.
     */
    private static function containsSymlink(string $path): bool
    {
        $norm = str_replace('\\', '/', rtrim($path, '/'));
        if ($norm === '' || !str_starts_with($norm, '/')) {
            return true;
        }
        $parts = array_values(array_filter(explode('/', $norm), static fn (string $s): bool => $s !== ''));
        $cur = '';
        foreach ($parts as $idx => $part) {
            $cur .= '/' . $part;
            // Top-level OS directory aliases (e.g. macOS /var -> /private/var, /tmp -> /private/tmp) are resolved via realpath().
            if ($idx === 0) {
                continue;
            }
            if (@is_link($cur)) {
                return true;
            }
        }
        return false;
    }

    /** Plesk/Alfahosting: /var/www/vhosts is a system container, not the tenant webroot. */
    private static function vhostAccountRoot(string $doc, string $root): ?string
    {
        if (!preg_match('~^/var/www/vhosts/([^/]+)/.+$~D', $doc, $m)) {
            return null;
        }
        $account = '/var/www/vhosts/' . $m[1];
        if (!str_starts_with($root . '/', $doc . '/') || !str_starts_with($root, $account . '/')) {
            return null;
        }
        return $account;
    }

    public static function outsideDocumentRoot(string $dir): bool
    {
        $raw = str_replace('\\', '/', rtrim($dir, '/'));
        if ($raw === '' || !str_starts_with($raw, '/') || str_contains($raw, '..') || str_contains($raw, "\0")) {
            return false;
        }
        if (self::containsSymlink($raw)) {
            return false;
        }

        $doc = realpath((string)($_SERVER['DOCUMENT_ROOT'] ?? ''));
        $root = realpath(LD2_ROOT);
        // Walk up to deepest existing ancestor so multi-segment new subdirectories validate cleanly too.
        $probe = $raw;
        $tail = [];
        while ($probe !== '/' && $probe !== '' && !@file_exists($probe)) {
            array_unshift($tail, basename($probe));
            $probe = dirname($probe);
        }
        $resolvedBase = @realpath($probe);
        if (!$doc || !$root || !$resolvedBase) {
            return false;
        }

        $candidate = @is_dir($raw) ? @realpath($raw) : (rtrim($resolvedBase, '/') . ($tail ? '/' . implode('/', $tail) : ''));
        if (!$candidate) {
            return false;
        }
        $doc = str_replace('\\', '/', $doc);
        $root = str_replace('\\', '/', $root);
        $candidate = str_replace('\\', '/', $candidate);

        // The global /var/www and /var/www/vhosts prefixes must not be interpreted
        // as a customer's public webroot. Restrict this exception to a single
        // canonical tenant and to the application's dedicated generated paths.
        $account = self::vhostAccountRoot($doc, $root);
        if (str_starts_with($doc, '/var/www/vhosts/')) {
            if ($account === null) {
                return false;
            }
            $suffix = substr(hash('sha256', $root), 0, 12);
            $allowed = [
                $account . '/listing-desk-data-' . $suffix,
                $account . '/files/listing-desk-data-' . $suffix
            ];
            if (!in_array($candidate, $allowed, true) || $raw !== $candidate) {
                return false;
            }
            // Neither candidate may contain or be contained by a known public root.
            foreach ([$doc, $root] as $basePath) {
                $publicRoots = [$basePath];
                $segs = explode('/', substr($basePath, strlen($account) + 1));
                foreach ($segs as $idx => $seg) {
                    if (in_array(strtolower($seg), [...self::PUBLIC_WEB_DIRS, 'webroot', 'wwwroot'], true)) {
                        $publicRoots[] = $account . '/' . implode('/', array_slice($segs, 0, $idx + 1));
                    }
                }
                foreach ($publicRoots as $public) {
                    if (str_starts_with($candidate . '/', $public . '/') || str_starts_with($public . '/', $candidate . '/')) {
                        return false;
                    }
                }
            }
            // Also forbid "files" when it is on the path to the live document root.
            if (str_starts_with($candidate, $account . '/files/') && str_starts_with($doc, $account . '/files/')) {
                return false;
            }
            return true;
        }

        $candidateSegs = array_map('strtolower', explode('/', trim($candidate, '/')));
        foreach (['html', 'public_html', 'httpdocs', 'htdocs', 'webroot', 'wwwroot'] as $forbiddenWebSeg) {
            if (in_array($forbiddenWebSeg, $candidateSegs, true)) {
                return false;
            }
        }

        $publicRoots = [$doc, $root];
        foreach ([$doc, $root] as $basePath) {
            $segs = explode('/', trim($basePath, '/'));
            foreach ($segs as $idx => $seg) {
                if (in_array(strtolower($seg), self::PUBLIC_WEB_DIRS, true)) {
                    $publicRoots[] = '/' . implode('/', array_slice($segs, 0, $idx + 1));
                }
            }
        }
        $publicRoots = array_unique($publicRoots);

        foreach ($publicRoots as $public) {
            if ($candidate === $public || str_starts_with($candidate . '/', $public . '/') || str_starts_with($public . '/', $candidate . '/')) {
                return false;
            }
        }
        return true;
    }

    public static function candidateStoragePaths(): array
    {
        $doc = realpath((string)($_SERVER['DOCUMENT_ROOT'] ?? ''));
        if (!$doc) {
            return [];
        }
        $base = dirname($doc);
        $parts = explode('/', trim(str_replace('\\', '/', $doc), '/'));
        foreach ($parts as $idx => $seg) {
            if (in_array(strtolower($seg), self::PUBLIC_WEB_DIRS, true)) {
                $base = '/' . implode('/', array_slice($parts, 0, $idx));
                break;
            }
        }
        $account = self::vhostAccountRoot($doc, realpath(LD2_ROOT) ?: LD2_ROOT);
        if ($account !== null) {
            $base = $account;
        } elseif (str_starts_with($doc, '/var/www/vhosts/')) {
            return [];
        }
        if ($base === '') {
            $base = '/';
        }
        $suffix = substr(hash('sha256', realpath(LD2_ROOT) ?: LD2_ROOT), 0, 12);
        $paths = array_unique([
            rtrim($base, '/') . '/listing-desk-data-' . $suffix,
            rtrim($base, '/') . '/files/listing-desk-data-' . $suffix
        ]);
        $candidates = [];
        foreach ($paths as $i => $path) {
            $safe = self::outsideDocumentRoot($path);
            $probe = $safe
                ? self::probeWritableDir($path)
                : ['ok' => false, 'reason' => 'Pfad nicht sicher außerhalb des DocumentRoot / Webspace-Webroots oder Symlink erkannt.'];
            $candidates[] = [
                'id' => 'outside-' . $i,
                'label' => 'Privater Speicher außerhalb des Webroots',
                'path' => $path,
                'mode' => 'outside-webroot',
                'writable' => $probe['ok'],
                'reason' => $probe['reason']
            ];
        }
        return $candidates;
    }

    /**
     * Checks all required extensions & functions (including mbstring, iconv, fileinfo, openssl, zip, session).
     */
    public static function checkRequirements(?array $overrideMissingExtensions = null): array
    {
        $checks = [];
        $criticalPassed = true;
        $requiredExtensions = ['json', 'session', 'fileinfo', 'openssl', 'zip', 'mbstring', 'iconv'];
        $missingSet = array_flip($overrideMissingExtensions ?? []);

        foreach ($requiredExtensions as $ext) {
            $loaded = !isset($missingSet[$ext]) && extension_loaded($ext);
            $checks[] = [
                'name' => "PHP-Pflichterweiterung: {$ext}",
                'status' => $loaded ? 'ok' : 'error',
                'detail' => $loaded ? 'Aktiv' : 'Fehlt (zwingend erforderlich — im CloudPit aktivieren)'
            ];
            if (!$loaded) {
                $criticalPassed = false;
            }
        }

        $requiredFunctions = [
            'mb_substr', 'iconv', 'random_bytes', 'fsync', 'rename', 'hash_file', 'stream_copy_to_stream', 'password_hash', 'password_verify',
            'hash_hmac', 'flock', 'session_start', 'session_regenerate_id', 'json_encode', 'json_decode'
        ];
        $missingFns = [];
        foreach ($requiredFunctions as $fn) {
            if (!function_exists($fn)) {
                $missingFns[] = $fn;
            }
        }
        if (isset($missingSet['mbstring'])) {
            $missingFns[] = 'mb_substr';
        }
        if (isset($missingSet['iconv'])) {
            $missingFns[] = 'iconv';
        }
        $missingFns = array_values(array_unique($missingFns));

        $classesOk = !isset($missingSet['fileinfo']) && class_exists('finfo')
            && !isset($missingSet['zip']) && class_exists('ZipArchive');
        $algoOk = defined('PASSWORD_ARGON2ID') && in_array('argon2id', password_algos(), true);
        $fnOk = count($missingFns) === 0 && $classesOk && $algoOk;

        $checks[] = [
            'name' => 'Pflichtfunktionen & Passwort-Hashing',
            'status' => $fnOk ? 'ok' : 'error',
            'detail' => $fnOk
                ? ('Alle Kernfunktionen + ' . (defined('PASSWORD_ARGON2ID') ? 'Argon2id' : 'Bcrypt') . ' + finfo + ZipArchive aktiv')
                : ('Fehlend: ' . implode(', ', array_filter([
                    ...$missingFns,
                    !$classesOk ? 'finfo/ZipArchive' : '',
                    !$algoOk ? 'Argon2id' : ''
                ])))
        ];
        if (!$fnOk) {
            $criticalPassed = false;
        }

        return ['criticalPassed' => $criticalPassed, 'checks' => $checks];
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

        $isHttps = ld2_is_https();
        $isLocal = ld2_is_local_loopback();
        $httpsOk = $isHttps || $isLocal;
        $checks[] = [
            'name' => 'HTTPS-Transportverschlüsselung',
            'status' => $isHttps ? 'ok' : ($isLocal ? 'warn' : 'error'),
            'detail' => $isHttps
                ? 'HTTPS aktiv'
                : ($isLocal ? 'Kein HTTPS (nur lokal auf Loopback für Tests toleriert)' : 'Kein HTTPS erkannt – produktive Anmeldung über unverschlüsseltes HTTP blockiert.')
        ];
        if (!$httpsOk) {
            $criticalPassed = false;
        }
        if (!$isHttps && $isLocal) {
            $warnings[] = 'Kein HTTPS aktiv (auf Produktiv-Subdomain zwingend HTTPS aktivieren).';
        }

        $reqRes = self::checkRequirements();
        foreach ($reqRes['checks'] as $chk) {
            $checks[] = $chk;
        }
        if (!$reqRes['criticalPassed']) {
            $criticalPassed = false;
        }

        $gdLoaded = extension_loaded('gd');
        $checks[] = [
            'name' => 'Optionale Erweiterung: gd',
            'status' => $gdLoaded ? 'ok' : 'warn',
            'detail' => $gdLoaded ? 'Aktiv' : 'Fehlt (optional, Browser übernimmt Bildverarbeitung)'
        ];

        $webrootWritable = is_writable(LD2_ROOT);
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
            $outsideOk = self::outsideDocumentRoot($activeDataDir);
            $checks[] = [
                'name' => 'Outside-Webroot-Isolation',
                'status' => $outsideOk ? 'ok' : 'error',
                'detail' => $outsideOk ? "Isoliert ({$activeDataDir})" : 'Pfad liegt innerhalb eines öffentlichen Webroots oder enthält Symlinks!'
            ];
            if (!$outsideOk) {
                $criticalPassed = false;
            }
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
            $warnings[] = "Niedrige max_execution_time ({$limits['maxExecutionTime']}s) – für große ZIP-Exporte im CloudPit ggf. erhöhen.";
        }
        $freeDisk = @disk_free_space($activeDataDir && @is_dir($activeDataDir) ? $activeDataDir : LD2_ROOT);

        return [
            'criticalPassed' => $criticalPassed,
            'warnings' => $warnings,
            'checks' => $checks,
            'limits' => $limits,
            'freeDiskBytes' => is_float($freeDisk) || is_int($freeDisk) ? (int)$freeDisk : null,
            'candidates' => $activeDataDir === null ? self::candidateStoragePaths() : [],
            'phpVersion' => PHP_VERSION,
            'https' => $isHttps,
            'installPath' => ld2_base_path() ?: '/'
        ];
    }
}
