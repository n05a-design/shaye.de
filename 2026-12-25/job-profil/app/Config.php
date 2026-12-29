<?php
declare(strict_types=1);

if (!defined('CS8_APP')) {
    http_response_code(403);
    exit('Forbidden');
}

final class Config
{
    public static function configPath(): string
    {
        return CS8_ROOT . '/config.local.php';
    }

    public static function installTokenPath(): string
    {
        return __DIR__ . '/install-token.php';
    }

    public static function getRuntimeConfig(): ?array
    {
        $path = self::configPath();
        if (!is_file($path)) {
            return null;
        }
        $cfg = require $path;
        if (!is_array($cfg) || empty($cfg['installed']) || empty($cfg['dataDir'])) {
            return null;
        }
        return $cfg;
    }

    public static function isInstalled(): bool
    {
        $cfg = self::getRuntimeConfig();
        return $cfg !== null;
    }

    public static function getDataDir(): string
    {
        $cfg = self::getRuntimeConfig();
        if ($cfg === null) {
            throw new RuntimeException('Anwendung ist noch nicht eingerichtet.');
        }
        return (string)$cfg['dataDir'];
    }

    public static function writeLocalConfig(array $config): void
    {
        $path = self::configPath();
        $export = "<?php\ndeclare(strict_types=1);\nreturn " . var_export($config, true) . ";\n";
        $tmp = $path . '.' . getmypid() . '.' . bin2hex(random_bytes(4)) . '.tmp';
        if (file_put_contents($tmp, $export, LOCK_EX) === false) {
            throw new RuntimeException('Konfigurationsdatei config.local.php konnte nicht geschrieben werden.');
        }
        @chmod($tmp, 0600);
        if (!rename($tmp, $path)) {
            @unlink($tmp);
            throw new RuntimeException('Konfigurationsdatei konnte nicht aktiviert werden.');
        }
    }
}
