<?php
declare(strict_types=1);

if (!defined('CS8_APP')) {
    http_response_code(403);
    exit('Forbidden');
}

final class Security
{
    public const ALLOWED_MEDIA_MIMES = [
        'image/jpeg' => 'jpg',
        'image/png' => 'png',
        'image/webp' => 'webp',
        'image/gif' => 'gif',
        'image/svg+xml' => 'svg',
        'application/pdf' => 'pdf',
        'video/mp4' => 'mp4',
        'video/webm' => 'webm',
        'video/quicktime' => 'mov'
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
            cs8_json(['error' => 'Ungültiges oder fehlendes CSRF-Token. Bitte Seite neu laden.'], 403);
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

    // File-locked rate limiter (prevents brute force against login and setup installer)
    public static function checkRateLimit(string $bucketFile, string $actorKey, int $maxAttempts = 5): array
    {
        $dir = dirname($bucketFile);
        if (!is_dir($dir)) {
            @mkdir($dir, 0750, true);
        }
        $fp = fopen($bucketFile, 'c+');
        if ($fp === false) {
            return ['allowed' => true, 'retryAfter' => 0];
        }
        try {
            flock($fp, LOCK_SH);
            $raw = stream_get_contents($fp);
            $data = is_string($raw) && $raw !== '' ? (json_decode($raw, true) ?: []) : [];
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
            return;
        }
        try {
            flock($fp, LOCK_EX);
            $raw = stream_get_contents($fp);
            $data = is_string($raw) && $raw !== '' ? (json_decode($raw, true) ?: []) : [];
            $now = time();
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
            return;
        }
        try {
            flock($fp, LOCK_EX);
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
        return hash('sha256', $ip . '|' . CS8_ROOT);
    }

    // Validates uploaded media content via finfo + header inspection + SVG sanitization
    public static function validateAndNormalizeMedia(string $filePath, string $originalFilename): array
    {
        if (!is_file($filePath)) {
            throw new RuntimeException('Temporäre Upload-Datei fehlt.');
        }
        $size = filesize($filePath);
        if ($size === false || $size <= 0) {
            throw new RuntimeException('Leere Datei abgelehnt.');
        }
        if ($size > 64 * 1024 * 1024) {
            throw new RuntimeException('Datei überschreitet das maximale Limit von 64 MB.');
        }

        $ext = strtolower(pathinfo($originalFilename, PATHINFO_EXTENSION));
        if (in_array($ext, ['php', 'phtml', 'php5', 'php8', 'phar', 'html', 'htm', 'xhtml', 'js', 'mjs', 'sh', 'cgi', 'pl', 'py', 'exe'], true)) {
            throw new RuntimeException('Ausführbare oder aktive Dateitypen sind nicht zulässig.');
        }

        $head = file_get_contents($filePath, false, null, 0, 8192) ?: '';
        if (preg_match('/<\?(php|=)|<script[\s>]|<!doctype\s+html|<html[\s>]/i', $head)) {
            if ($ext !== 'svg') {
                throw new RuntimeException('Aktive Skript- oder HTML-Inhalte in hochgeladener Datei abgelehnt.');
            }
        }

        $finfo = new finfo(FILEINFO_MIME_TYPE);
        $detectedMime = (string)$finfo->file($filePath);

        // Normalize finfo edge cases
        if ($detectedMime === 'image/svg' || ($ext === 'svg' && in_array($detectedMime, ['text/plain', 'text/xml', 'application/xml'], true))) {
            $detectedMime = 'image/svg+xml';
        }
        if ($detectedMime === 'video/x-m4v') {
            $detectedMime = 'video/mp4';
        }

        if (!isset(self::ALLOWED_MEDIA_MIMES[$detectedMime])) {
            throw new RuntimeException("Nicht unterstützter Dateityp ({$detectedMime}). Erlaubt: JPG, PNG, WebP, GIF, SVG, PDF, MP4, WebM, MOV.");
        }

        if ($detectedMime === 'application/pdf' && !str_starts_with(ltrim($head), '%PDF-')) {
            throw new RuntimeException('Ungültige PDF-Signatur.');
        }

        if ($detectedMime === 'image/svg+xml') {
            $rawSvg = file_get_contents($filePath);
            if ($rawSvg === false) {
                throw new RuntimeException('SVG konnte nicht gelesen werden.');
            }
            $cleanSvg = self::sanitizeSvg($rawSvg);
            file_put_contents($filePath, $cleanSvg, LOCK_EX);
        }

        $kind = $detectedMime === 'application/pdf'
            ? 'pdf'
            : (str_starts_with($detectedMime, 'video/') ? 'video' : 'image');

        return [
            'mime' => $detectedMime,
            'kind' => $kind,
            'ext' => self::ALLOWED_MEDIA_MIMES[$detectedMime],
            'size' => (int)filesize($filePath)
        ];
    }

    public static function sanitizeSvg(string $svg): string
    {
        if (!class_exists('DOMDocument')) throw new RuntimeException('SVG-Import erfordert PHP-DOM.');
        if (stripos($svg, '<!DOCTYPE') !== false) throw new RuntimeException('SVG mit DTD ist nicht zulässig.');
        $prev = libxml_use_internal_errors(true);
        $dom = new DOMDocument();
        $loaded = $dom->loadXML($svg, LIBXML_NONET | LIBXML_NOERROR | LIBXML_NOWARNING);
        libxml_clear_errors();
        libxml_use_internal_errors($prev);

        if (!$loaded || !$dom->documentElement || strtolower($dom->documentElement->nodeName) !== 'svg') {
            throw new RuntimeException('Ungültiges SVG-Dokument.');
        }

        $forbiddenTags = ['script', 'foreignobject', 'iframe', 'object', 'embed', 'audio', 'video'];
        $xpath = new DOMXPath($dom);
        foreach ($forbiddenTags as $tag) {
            $nodes = $dom->getElementsByTagName($tag);
            for ($i = $nodes->length - 1; $i >= 0; $i--) {
                $n = $nodes->item($i);
                $n?->parentNode?->removeChild($n);
            }
        }

        $all = $xpath->query('//*');
        if ($all) {
            foreach ($all as $el) {
                if (!$el instanceof DOMElement) {
                    continue;
                }
                if (in_array(strtolower($el->localName), $forbiddenTags, true)) {
                    $el->parentNode?->removeChild($el);
                    continue;
                }
                $removeAttrs = [];
                foreach ($el->attributes as $attr) {
                    $name = strtolower($attr->nodeName);
                    $val = strtolower(trim($attr->nodeValue));
                    if (str_starts_with($name, 'on')) {
                        $removeAttrs[] = $attr->nodeName;
                    } elseif (in_array($name, ['href', 'xlink:href', 'src'], true) && (str_starts_with($val, 'javascript:') || str_starts_with($val, 'data:text/html'))) {
                        $removeAttrs[] = $attr->nodeName;
                    }
                }
                foreach ($removeAttrs as $attrName) {
                    $el->removeAttribute($attrName);
                }
            }
        }

        return $dom->saveXML() ?: '';
    }
}
