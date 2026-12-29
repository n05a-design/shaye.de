<?php
declare(strict_types=1);

if (!defined('CS8_APP')) {
    http_response_code(403);
    exit('Forbidden');
}

final class Checkpoints
{
    public const MAX_AUTO_CHECKPOINTS = 50;

    private static function dir(): string
    {
        $d = Config::getDataDir() . '/checkpoints';
        if (!is_dir($d)) {
            mkdir($d, 0750, true);
        }
        return $d;
    }

    private static function indexPath(): string
    {
        return self::dir() . '/index.json';
    }

    private static function readIndex(): array
    {
        $p = self::indexPath();
        if (!is_file($p)) {
            return [];
        }
        $raw = file_get_contents($p);
        $parsed = is_string($raw) ? json_decode($raw, true) : null;
        return is_array($parsed) ? $parsed : [];
    }

    private static function writeIndex(array $items): void
    {
        $p = self::indexPath();
        $tmp = $p . '.tmp_' . bin2hex(random_bytes(4));
        file_put_contents($tmp, json_encode(array_values($items), JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES), LOCK_EX);
        @chmod($tmp, 0640);
        rename($tmp, $p);
    }

    public static function list(): array
    {
        $items = self::readIndex();
        usort($items, static fn($a, $b) => strcmp((string)($b['createdAt'] ?? ''), (string)($a['createdAt'] ?? '')));
        return $items;
    }

    public static function create(array $state, int $baseRevision, array $spec): array
    {
        $kind = ($spec['kind'] ?? 'auto') === 'milestone' ? 'milestone' : 'auto';
        $scopeType = (string)($spec['scopeType'] ?? 'sequence');
        $scopeId = (string)($spec['scopeId'] ?? '');
        $area = (string)($spec['area'] ?? $scopeType);
        $spec['includeMedia'] = false;

        $extracted = PartialArchive::extractScope($state, $baseRevision, $spec);
        $partial = $extracted['partial'];
        $manifest = $extracted['manifest'];

        $payloadJson = json_encode($partial, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES) ?: '{}';
        $sha = hash('sha256', $payloadJson);
        $items = self::readIndex();

        // Deduplicate identical automatic checkpoints for the same scope
        if ($kind === 'auto') {
            foreach ($items as $existing) {
                if (($existing['kind'] ?? '') === 'auto'
                    && ($existing['scopeType'] ?? '') === $scopeType
                    && ($existing['scopeId'] ?? '') === $scopeId
                    && ($existing['sha256'] ?? '') === $sha) {
                    return ['created' => false, 'deduplicated' => true, 'checkpoint' => $existing];
                }
            }
        }

        $id = ($kind === 'milestone' ? 'mls_' : 'chkpt_') . gmdate('Ymd_His') . '_' . bin2hex(random_bytes(3));
        $title = trim((string)($spec['title'] ?? ''));
        if ($title === '') {
            $title = $manifest['backupScope']['label'] ?: "{$scopeType} {$scopeId}";
        }

        $meta = [
            'id' => $id,
            'createdAt' => gmdate('c'),
            'kind' => $kind,
            'title' => $title,
            'area' => $area,
            'scopeType' => $scopeType,
            'scopeId' => $scopeId,
            'affectedRecords' => $manifest['affectedRecords'],
            'stableIds' => $manifest['stableIds'],
            'references' => $manifest['references'],
            'releaseStatus' => $manifest['releaseStatus'],
            'baseRevision' => $baseRevision,
            'schemaVersion' => CS8_SCHEMA_VERSION,
            'sha256' => $sha,
            'resumePosition' => $partial['resumePosition'] ?? null
        ];

        $full = ['meta' => $meta, 'manifest' => $manifest, 'partial' => $partial];
        $filePath = self::dir() . "/{$id}.json";
        $tmp = $filePath . '.tmp_' . bin2hex(random_bytes(4));
        file_put_contents($tmp, json_encode($full, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES), LOCK_EX);
        @chmod($tmp, 0640);
        rename($tmp, $filePath);

        $items[] = $meta;

        // Retention: prune only oldest 'auto' checkpoints beyond MAX_AUTO_CHECKPOINTS; NEVER auto-delete milestones!
        $autos = array_values(array_filter($items, static fn($x) => ($x['kind'] ?? 'auto') === 'auto'));
        if (count($autos) > self::MAX_AUTO_CHECKPOINTS) {
            usort($autos, static fn($a, $b) => strcmp((string)($b['createdAt'] ?? ''), (string)($a['createdAt'] ?? '')));
            $keepIds = array_flip(array_column(array_slice($autos, 0, self::MAX_AUTO_CHECKPOINTS), 'id'));
            $kept = [];
            foreach ($items as $it) {
                if (($it['kind'] ?? 'auto') === 'milestone' || isset($keepIds[$it['id'] ?? ''])) {
                    $kept[] = $it;
                } else {
                    @unlink(self::dir() . '/' . basename((string)($it['id'] ?? '')) . '.json');
                }
            }
            $items = $kept;
        }

        self::writeIndex($items);
        return ['created' => true, 'deduplicated' => false, 'checkpoint' => $meta];
    }

    public static function load(string $id): array
    {
        if (!preg_match('/^(?:chkpt|mls)_[A-Za-z0-9_]{6,64}$/', $id)) {
            throw new InvalidArgumentException('Ungültige Checkpoint-ID.');
        }
        $path = self::dir() . "/{$id}.json";
        if (!is_file($path)) {
            throw new RuntimeException('Checkpoint nicht gefunden.');
        }
        $decoded = json_decode((string)file_get_contents($path), true);
        if (!is_array($decoded) || !isset($decoded['partial'], $decoded['manifest'])) {
            throw new RuntimeException('Checkpoint-Daten beschädigt.');
        }
        return $decoded;
    }

    public static function delete(string $id): void
    {
        if (!preg_match('/^(?:chkpt|mls)_[A-Za-z0-9_]{6,64}$/', $id)) {
            throw new InvalidArgumentException('Ungültige Checkpoint-ID.');
        }
        $items = array_values(array_filter(self::readIndex(), static fn($x) => ($x['id'] ?? '') !== $id));
        self::writeIndex($items);
        $path = self::dir() . "/{$id}.json";
        if (is_file($path)) {
            @unlink($path);
        }
    }
}
