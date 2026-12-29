<?php
declare(strict_types=1);

if (!defined('LD2_APP')) {
    http_response_code(403);
    exit('Forbidden');
}

final class Security
{
    public const ALLOWED_PHOTO_MIMES = [
        'image/jpeg' => 'jpg',
        'image/png' => 'png',
        'image/webp' => 'webp',
        'image/gif' => 'gif'
    ];

    public const ALLOWED_DOC_MIMES = [
        'image/jpeg' => 'jpg',
        'image/png' => 'png',
        'image/webp' => 'webp',
        'image/gif' => 'gif',
        'application/pdf' => 'pdf'
    ];

    public const MIME_COMPATIBLE_EXTS = [
        'image/jpeg' => ['jpg', 'jpeg', 'jpe'],
        'image/png' => ['png'],
        'image/webp' => ['webp'],
        'image/gif' => ['gif'],
        'application/pdf' => ['pdf']
    ];

    public static function hashPassword(string $password): string
    {
        if (strlen($password) < 12) {
            throw new InvalidArgumentException('Das Passwort muss mindestens 12 Zeichen lang sein.');
        }
        $algo = defined('PASSWORD_ARGON2ID') ? PASSWORD_ARGON2ID : PASSWORD_BCRYPT;
        $hash = password_hash($password, $algo);
        if (!is_string($hash)) {
            throw new RuntimeException('Passwort-Hashing fehlgeschlagen.');
        }
        return $hash;
    }

    public static function verifyPassword(string $password, string $hash): bool
    {
        return password_verify($password, $hash);
    }

    public static function verifyCsrf(): void
    {
        $sessionToken = (string)($_SESSION['csrf'] ?? '');
        $headerToken = (string)($_SERVER['HTTP_X_CSRF_TOKEN'] ?? ($_POST['csrf'] ?? ''));
        if ($sessionToken === '' || $headerToken === '' || !hash_equals($sessionToken, $headerToken)) {
            ld2_json(['error' => 'Ungültiges oder fehlendes CSRF-Token. Bitte Seite neu laden.'], 403);
        }
    }

    public static function safeKeys(mixed $data, int $depth = 0): bool
    {
        if ($depth > 60) {
            return false;
        }
        if (!is_array($data)) {
            return true;
        }
        foreach ($data as $k => $v) {
            if (is_string($k) && in_array($k, ['__proto__', 'constructor', 'prototype'], true)) {
                return false;
            }
            if (!self::safeKeys($v, $depth + 1)) {
                return false;
            }
        }
        return true;
    }

    public static function sanitizeId(string $raw): ?string
    {
        $clean = trim($raw);
        if (!preg_match('/^[A-Za-z0-9_@-]{1,120}$/', $clean)) {
            return null;
        }
        return $clean;
    }

    public static function isSafeArchivePath(string $name): bool
    {
        if ($name === '' || str_contains($name, "\0") || str_starts_with($name, '/') || str_starts_with($name, '\\')) {
            return false;
        }
        if (preg_match('/^[A-Za-z]:/', $name)) {
            return false;
        }
        $parts = preg_split('/[\/\\\\]/', $name) ?: [];
        foreach ($parts as $part) {
            if ($part === '..') {
                return false;
            }
        }
        return true;
    }

    public static function checkRateLimit(string $bucketFile, string $actorKey, int $maxAttempts = 5): array
    {
        $dir = dirname($bucketFile);
        if (!is_dir($dir)) {
            @mkdir($dir, 0750, true);
        }
        $fp = fopen($bucketFile, 'c+');
        if ($fp === false) {
            return ['allowed' => false, 'retryAfter' => 60];
        }
        try {
            if (!flock($fp, LOCK_SH)) return ['allowed' => false, 'retryAfter' => 60];
            $raw = stream_get_contents($fp);
            $data = $raw === '' ? [] : (is_string($raw) ? json_decode($raw, true) : null);
            if (!is_array($data)) return ['allowed' => false, 'retryAfter' => 60];
            $entry = $data[$actorKey] ?? ['fails' => 0, 'until' => 0];
            $now = time();
            if (($entry['until'] ?? 0) > $now) {
                return ['allowed' => false, 'retryAfter' => (int)$entry['until'] - $now];
            }
            return ['allowed' => true, 'retryAfter' => 0];
        } finally {
            flock($fp, LOCK_UN);
            fclose($fp);
        }
    }

    public static function recordRateFailure(string $bucketFile, string $actorKey, int $maxAttempts = 5): void
    {
        $dir = dirname($bucketFile);
        if (!is_dir($dir)) {
            @mkdir($dir, 0750, true);
        }
        $fp = fopen($bucketFile, 'c+');
        if ($fp === false) {
            throw new RuntimeException('Anmelde-Schutz nicht verfügbar.');
        }
        try {
            if (!flock($fp, LOCK_EX)) throw new RuntimeException('Anmelde-Schutz nicht verfügbar.');
            $raw = stream_get_contents($fp);
            $data = $raw === '' ? [] : (is_string($raw) ? json_decode($raw, true) : null);
            if (!is_array($data)) throw new RuntimeException('Anmelde-Schutz beschädigt.');
            $now = time();
            $data = array_filter($data, static fn($v) => is_array($v) && max((int)($v['last'] ?? 0) + 1800, (int)($v['until'] ?? 0)) > $now);
            $entry = $data[$actorKey] ?? ['fails' => 0, 'until' => 0, 'last' => $now];
            if (($entry['last'] ?? 0) < $now - 1800) {
                $entry['fails'] = 0;
            }
            $entry['fails'] = (int)$entry['fails'] + 1;
            $entry['last'] = $now;
            if ($entry['fails'] >= $maxAttempts) {
                $mult = min(3, $entry['fails'] - $maxAttempts + 1);
                $entry['until'] = $now + ($mult === 1 ? 60 : ($mult === 2 ? 300 : 900));
            }
            $data[$actorKey] = $entry;
            ftruncate($fp, 0);
            rewind($fp);
            fwrite($fp, json_encode($data));
            fflush($fp);
        } finally {
            flock($fp, LOCK_UN);
            fclose($fp);
        }
    }

    public static function clearRateLimit(string $bucketFile, string $actorKey): void
    {
        if (!is_file($bucketFile)) {
            return;
        }
        $fp = fopen($bucketFile, 'c+');
        if ($fp === false) {
            throw new RuntimeException('Anmelde-Schutz nicht verfügbar.');
        }
        try {
            if (!flock($fp, LOCK_EX)) throw new RuntimeException('Anmelde-Schutz nicht verfügbar.');
            $raw = stream_get_contents($fp);
            $data = is_string($raw) && $raw !== '' ? (json_decode($raw, true) ?: []) : [];
            unset($data[$actorKey]);
            ftruncate($fp, 0);
            rewind($fp);
            fwrite($fp, json_encode($data));
            fflush($fp);
        } finally {
            flock($fp, LOCK_UN);
            fclose($fp);
        }
    }

    public static function actorFingerprint(): string
    {
        $ip = (string)($_SERVER['REMOTE_ADDR'] ?? 'unknown');
        return hash('sha256', $ip . '|' . LD2_ROOT);
    }

    public static function validateMediaFile(string $filePath, string $originalFilename, string $role = 'photo'): array
    {
        if (!is_file($filePath)) {
            throw new RuntimeException('Temporäre Upload-Datei fehlt.');
        }
        $size = filesize($filePath);
        if ($size === false || $size <= 0) {
            throw new RuntimeException('Leere Datei abgelehnt.');
        }
        if ($size > 32 * 1024 * 1024) {
            throw new RuntimeException('Datei überschreitet das maximale Limit von 32 MB.');
        }

        $ext = strtolower(pathinfo($originalFilename, PATHINFO_EXTENSION));
        if (in_array($ext, ['php', 'phtml', 'php5', 'php8', 'phar', 'html', 'htm', 'xhtml', 'svg', 'js', 'mjs', 'sh', 'cgi', 'pl', 'py', 'exe'], true)) {
            throw new RuntimeException('Ausführbare oder aktive Dateitypen (inkl. PHP, HTML, SVG, JS) sind nicht zulässig.');
        }

        $head = file_get_contents($filePath, false, null, 0, 8192) ?: '';
        if (preg_match('/<\?(php|=)|<script[\s>]|<!doctype\s+html|<html[\s>]|<svg[\s>]/i', $head)) {
            throw new RuntimeException('Aktive Skript-, HTML- oder SVG-Inhalte in hochgeladener Datei abgelehnt.');
        }

        $finfo = new finfo(FILEINFO_MIME_TYPE);
        $detectedMime = (string)$finfo->file($filePath);

        $allowed = $role === 'receipt' ? self::ALLOWED_DOC_MIMES : self::ALLOWED_PHOTO_MIMES;
        if (!isset($allowed[$detectedMime])) {
            $hint = $role === 'receipt'
                ? 'Erlaubt für Belege: JPG, PNG, WebP, GIF, PDF.'
                : 'Erlaubt für Produktfotos: JPG, PNG, WebP, GIF.';
            throw new RuntimeException("Nicht unterstützter Dateityp ({$detectedMime}). {$hint}");
        }

        // Enforce consistency between extension (when provided) and actual finfo MIME type
        if ($ext !== '') {
            $expectedExts = self::MIME_COMPATIBLE_EXTS[$detectedMime] ?? [];
            if (!in_array($ext, $expectedExts, true)) {
                throw new RuntimeException("Dateiendung (.{$ext}) passt nicht zum tatsächlichen Dateiformat ({$detectedMime}).");
            }
        }

        if ($detectedMime === 'application/pdf' && !str_starts_with(ltrim($head), '%PDF-')) {
            throw new RuntimeException('Ungültige PDF-Signatur.');
        }

        return [
            'mime' => $detectedMime,
            'kind' => $detectedMime === 'application/pdf' ? 'pdf' : 'image',
            'ext' => $allowed[$detectedMime],
            'size' => (int)$size
        ];
    }
}
