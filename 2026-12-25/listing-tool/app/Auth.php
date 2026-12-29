<?php
declare(strict_types=1);

if (!defined('LD2_APP')) {
    http_response_code(403);
    exit('Forbidden');
}

final class Auth
{
    private const IDLE_TIMEOUT_SECONDS = 7200;
    private const ABSOLUTE_TIMEOUT_SECONDS = 43200;

    private static function authPath(): string
    {
        return Config::getDataDir() . '/auth.json';
    }

    private static function rateLimitPath(): string
    {
        return Config::getDataDir() . '/security/rate-limit.json';
    }

    public static function readAccount(): ?array
    {
        $path = self::authPath();
        if (!is_file($path)) {
            return null;
        }
        $raw = file_get_contents($path);
        $data = is_string($raw) ? json_decode($raw, true) : null;
        return is_array($data) ? $data : null;
    }

    public static function writeAccount(array $account): void
    {
        $path = self::authPath();
        $dir = dirname($path);
        if (!is_dir($dir)) {
            mkdir($dir, 0750, true);
        }
        $tmp = $path . '.' . getmypid() . '.' . bin2hex(random_bytes(4)) . '.tmp';
        if (file_put_contents($tmp, json_encode($account, JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE | JSON_THROW_ON_ERROR), LOCK_EX) === false) {
            throw new RuntimeException('Konto konnte nicht gespeichert werden.');
        }
        @chmod($tmp, 0600);
        if (!rename($tmp, $path)) {
            @unlink($tmp);
            throw new RuntimeException('Konto konnte nicht aktiviert werden.');
        }
    }

    public static function createInitialAccount(string $dataDir, string $username, string $password): array
    {
        $username = trim($username);
        if (!preg_match('/^[A-Za-z0-9._@-]{3,64}$/', $username)) {
            throw new InvalidArgumentException('Benutzername muss 3–64 Zeichen lang sein (Buchstaben, Zahlen, . _ @ -).');
        }
        $account = [
            'username' => $username,
            'passwordHash' => Security::hashPassword($password),
            'sessionGeneration' => 1,
            'recoveryKeyB64' => base64_encode(random_bytes(32)),
            'recoveryKeyVersion' => 1,
            'createdAt' => gmdate('c'),
            'updatedAt' => gmdate('c')
        ];
        $path = rtrim($dataDir, '/\\') . '/auth.json';
        $tmp = $path . '.' . getmypid() . '.tmp';
        if (file_put_contents($tmp, json_encode($account, JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE | JSON_THROW_ON_ERROR), LOCK_EX) === false) {
            throw new RuntimeException('Konto konnte nicht gespeichert werden.');
        }
        @chmod($tmp, 0600);
        if (!rename($tmp, $path)) {
            @unlink($tmp);
            throw new RuntimeException('Konto konnte nicht aktiviert werden.');
        }
        return $account;
    }

    public static function isAuthenticated(): bool
    {
        if (!Config::isInstalled()) {
            return false;
        }
        $user = $_SESSION['auth_user'] ?? null;
        $gen = (int)($_SESSION['auth_gen'] ?? 0);
        if (!is_string($user) || $user === '' || $gen <= 0) {
            return false;
        }
        $acc = self::readAccount();
        if ($acc === null || $acc['username'] !== $user || (int)$acc['sessionGeneration'] !== $gen) {
            return false;
        }
        $now = time();
        $started = (int)($_SESSION['auth_started_ts'] ?? $now);
        $last = (int)($_SESSION['auth_last_ts'] ?? $now);
        if (($now - $started) > self::ABSOLUTE_TIMEOUT_SECONDS || ($now - $last) > self::IDLE_TIMEOUT_SECONDS) {
            unset($_SESSION['auth_user'], $_SESSION['auth_gen'], $_SESSION['auth_started_ts'], $_SESSION['auth_last_ts']);
            return false;
        }
        if (($now - $last) >= 60) {
            $_SESSION['auth_last_ts'] = $now;
        }
        return true;
    }

    public static function requireAuth(): array
    {
        if (!self::isAuthenticated()) {
            ld2_json(['error' => 'SESSION_EXPIRED', 'message' => 'Anmeldung erforderlich oder Sitzung abgelaufen.'], 401);
        }
        return self::readAccount() ?? [];
    }

    public static function login(string $username, string $password): array
    {
        $fp = Security::actorFingerprint();
        $rlPath = self::rateLimitPath();
        $rl = Security::checkRateLimit($rlPath, 'login:' . $fp);
        if (!$rl['allowed']) {
            ld2_json([
                'error' => 'RATE_LIMITED',
                'message' => "Zu viele fehlgeschlagene Anmeldeversuche. Bitte in {$rl['retryAfter']} Sekunden erneut versuchen.",
                'retryAfter' => $rl['retryAfter']
            ], 429);
        }

        $acc = self::readAccount();
        $valid = $acc !== null
            && hash_equals($acc['username'], trim($username))
            && Security::verifyPassword($password, (string)$acc['passwordHash']);

        if (!$valid) {
            Security::recordRateFailure($rlPath, 'login:' . $fp);
            ld2_json(['error' => 'INVALID_CREDENTIALS', 'message' => 'Benutzername oder Passwort ungültig.'], 401);
        }

        Security::clearRateLimit($rlPath, 'login:' . $fp);
        session_regenerate_id(true);
        $_SESSION['auth_user'] = $acc['username'];
        $_SESSION['auth_gen'] = (int)$acc['sessionGeneration'];
        $_SESSION['auth_started_ts'] = time();
        $_SESSION['auth_last_ts'] = time();
        $_SESSION['csrf'] = bin2hex(random_bytes(32));
        $_SESSION['login_at'] = gmdate('c');

        return [
            'username' => $acc['username'],
            'csrfToken' => $_SESSION['csrf']
        ];
    }

    public static function logout(): void
    {
        $_SESSION = [];
        if (ini_get('session.use_cookies')) {
            $params = session_get_cookie_params();
            setcookie(
                session_name(),
                '',
                time() - 42000,
                $params['path'] ?? '/',
                $params['domain'] ?? '',
                (bool)($params['secure'] ?? false),
                true
            );
        }
        if (session_status() === PHP_SESSION_ACTIVE) {
            session_destroy();
        }
    }

    private static function withAccountLock(callable $operation): mixed
    {
        $lock = fopen(Config::getDataDir() . '/account.lock', 'c+');
        if ($lock === false) {
            throw new RuntimeException('Kontosperre nicht verfügbar.');
        }
        try {
            if (!flock($lock, LOCK_EX)) {
                throw new RuntimeException('Kontosperre nicht verfügbar.');
            }
            return $operation();
        } finally {
            fclose($lock);
        }
    }

    public static function ensureRecoveryKey(): array
    {
        return self::withAccountLock(static function (): array {
            $acc = self::requireAuth();
            $dirty = false;
            if (empty($acc['recoveryKeyB64']) || !is_string($acc['recoveryKeyB64'])) {
                $acc['recoveryKeyB64'] = base64_encode(random_bytes(32));
                $dirty = true;
            }
            if (empty($acc['recoveryKeyVersion'])) {
                $acc['recoveryKeyVersion'] = 1;
                $dirty = true;
            }
            if ($dirty) {
                self::writeAccount($acc);
            }
            return [
                'recoveryKey' => (string)$acc['recoveryKeyB64'],
                'recoveryKeyVersion' => (int)$acc['recoveryKeyVersion']
            ];
        });
    }

    public static function changePassword(string $currentPassword, string $newPassword): array
    {
        return self::withAccountLock(static function () use ($currentPassword, $newPassword): array {
            $acc = self::requireAuth();
            if (!Security::verifyPassword($currentPassword, (string)$acc['passwordHash'])) {
                ld2_json(['error' => 'INVALID_PASSWORD', 'message' => 'Aktuelles Passwort stimmt nicht.'], 403);
            }
            $acc['passwordHash'] = Security::hashPassword($newPassword);
            $acc['sessionGeneration'] = (int)$acc['sessionGeneration'] + 1;
            $acc['recoveryKeyB64'] = base64_encode(random_bytes(32));
            $acc['recoveryKeyVersion'] = (int)($acc['recoveryKeyVersion'] ?? 1) + 1;
            $acc['updatedAt'] = gmdate('c');
            self::writeAccount($acc);

            session_regenerate_id(true);
            $_SESSION['auth_gen'] = (int)$acc['sessionGeneration'];
            $_SESSION['csrf'] = bin2hex(random_bytes(32));

            return [
                'ok' => true,
                'csrfToken' => $_SESSION['csrf'],
                'recoveryKey' => $acc['recoveryKeyB64'],
                'recoveryKeyVersion' => (int)$acc['recoveryKeyVersion']
            ];
        });
    }

    public static function resetPasswordWithToken(string $token, string $newPassword): void
    {
        $dataDir = Config::getDataDir();
        $tokenFile = $dataDir . '/reset-password.token';
        if (!is_file($tokenFile)) {
            throw new RuntimeException('Kein Reset-Token auf dem Server hinterlegt.');
        }
        $fp = Security::actorFingerprint();
        $rlPath = self::rateLimitPath();
        $rl = Security::checkRateLimit($rlPath, 'reset:' . $fp);
        if (!$rl['allowed']) {
            throw new RuntimeException("Zu viele Fehlversuche. Bitte {$rl['retryAfter']} Sekunden warten.");
        }

        self::withAccountLock(static function () use ($tokenFile, $token, $newPassword, $rlPath, $fp): void {
            $raw = is_file($tokenFile) ? file_get_contents($tokenFile, false, null, 0, 2048) : false;
            $reset = is_string($raw) ? json_decode($raw, true) : null;
            $digest = is_array($reset) ? ($reset['sha256'] ?? null) : null;
            $expiresAt = is_array($reset) ? ($reset['expiresAt'] ?? null) : null;
            $acc = self::readAccount();
            $now = time();
            if ($acc === null || !is_string($digest) || !preg_match('/^[a-f0-9]{64}$/D', $digest)
                || !is_int($expiresAt) || $expiresAt <= $now || $expiresAt > $now + 3600
                || strlen(trim($token)) < 32 || !hash_equals($digest, hash('sha256', trim($token)))
                || hash_equals((string)($acc['usedResetDigest'] ?? ''), $digest)) {
                Security::recordRateFailure($rlPath, 'reset:' . $fp);
                throw new RuntimeException('Reset-Token ungültig, abgelaufen oder bereits verbraucht.');
            }

            $acc['passwordHash'] = Security::hashPassword($newPassword);
            $acc['sessionGeneration'] = (int)$acc['sessionGeneration'] + 1;
            $acc['recoveryKeyB64'] = base64_encode(random_bytes(32));
            $acc['recoveryKeyVersion'] = (int)($acc['recoveryKeyVersion'] ?? 1) + 1;
            $acc['updatedAt'] = gmdate('c');
            // Persist consumption and the password in the same atomic account write.
            $acc['usedResetDigest'] = $digest;
            self::writeAccount($acc);
            @unlink($tokenFile);
            Security::clearRateLimit($rlPath, 'reset:' . $fp);
        });
    }
}
