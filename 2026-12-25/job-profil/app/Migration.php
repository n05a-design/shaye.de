<?php
declare(strict_types=1);

if (!defined('CS8_APP')) {
    http_response_code(403);
    exit('Forbidden');
}

final class Migration
{
    public const DEFAULT_COLLECTIONS = [
        'Branding', 'Editorial', 'Webdesign', 'Kampagnen', 'Fotografie', 'Produkte', 'Motion & 3D', 'Sonstiges'
    ];

    public static function createInitialState(): array
    {
        $now = gmdate('c');
        return [
            'version' => 1,
            'appVersion' => 8,
            'created' => $now,
            'updated' => '',
            'answers' => [],
            'questionEdits' => [],
            'customQuestions' => [],
            'customGroups' => [],
            'customFields' => [],
            'customOrgs' => [],
            'hiddenOrgs' => [],
            'orgRenames' => [],
            'catalog' => [],
            'customAssets' => [],
            'sourcePlans' => [],
            'customSources' => [],
            'records' => [],
            'coverage' => [],
            'outputStates' => [],
            'phaseStates' => [],
            'review' => ['approved' => true, 'notes' => ''],
            'counters' => [],
            'knowledgeNotes' => [],
            'profile' => ['job' => '', 'jobTitle' => '', 'criteria' => [], 'aboutDraft' => ''],
            'identity' => [
                'fullName' => '',
                'headline' => '',
                'location' => '',
                'email' => '',
                'website' => '',
                'linkedinUrl' => '',
                'summary' => '',
                'languages' => ''
            ],
            'game' => [
                'enabled' => true,
                'goal' => 5,
                'earned' => [],
                'mission' => null,
                'lastResult' => null
            ],
            'backupInfo' => ['lastExport' => '', 'lastMediaExport' => ''],
            'v5' => [
                'excerpts' => [],
                'claims' => [],
                'jobs' => [],
                'activeJob' => '',
                'jobMeta' => ['url' => '', 'date' => '', 'conditions' => '', 'decision' => 'Offen'],
                'seq' => 0
            ],
            'v6' => [
                'theme' => 'system',
                'mode' => 'Core Discovery (40)',
                'branches' => [],
                'values' => [],
                'valueNotes' => '',
                'interests' => [],
                'skills' => [],
                'follow' => [],
                'links' => [],
                'history' => [],
                'checkpoints' => [],
                'analyses' => [],
                'questAwards' => [],
                'visits' => [],
                'revisions' => [],
                'lastMissionKey' => '',
                'archivedHistoryCount' => 0,
                'seq' => 0
            ],
            'v7' => [
                'mediaAssets' => [],
                'collections' => self::DEFAULT_COLLECTIONS,
                'portfolioCollections' => [],
                'projectMeta' => [],
                'documents' => [
                    'cvTemplate' => 'visual',
                    'cvSelectedStations' => [],
                    'cvSelectedProjects' => [],
                    'cvSelectedSkills' => [],
                    'cvStationFilterActive' => false,
                    'cvProjectFilterActive' => false,
                    'cvSkillFilterActive' => false,
                    'cvIncludeConfidential' => false,
                    'caseIncludeConfidential' => false,
                    'publicValues' => [],
                    'designPhilosophyPublic' => false,
                    'publicIdentityHeadline' => false,
                    'publicIdentitySummary' => false,
                    'aboutShort' => '',
                    'aboutMedium' => '',
                    'designPhilosophy' => '',
                    'linkedinHeadline' => '',
                    'linkedinAbout' => '',
                    'linkedinExperience' => '',
                    'coverLetterTitle' => '',
                    'coverLetterJobId' => '',
                    'coverLetterRecipient' => '',
                    'coverLetterBody' => ''
                ],
                'gamification' => [
                    'awarded' => [],
                    'totalXp' => 0,
                    'activityDays' => []
                ],
                'resumeState' => [
                    'area' => 'dashboard',
                    'sub' => '',
                    'missionKey' => '',
                    'missionMode' => '',
                    'selectedProjectId' => '',
                    'wizardStep' => 1,
                    'selectedJobId' => '',
                    'updatedAt' => ''
                ],
                'seq' => 0
            ],
            'v8' => [
                'schemaVersion' => CS8_SCHEMA_VERSION,
                'quarantine' => [],
                'migratedFrom' => null
            ]
        ];
    }

    private static function mapLegacyMode(string $mode): string
    {
        return match ($mode) {
            'Quick Profile', '' => 'Core Discovery (40)',
            'Deep Discovery' => 'Guided Discovery',
            'Free Exploration' => 'Freie Auswahl',
            default => $mode
        };
    }

    public static function migrateToV8(array $raw, ?array $catalog = null): array
    {
        if (!Security::safeKeys($raw)) {
            throw new InvalidArgumentException('Unsichere Objektschlüssel (__proto__/constructor/prototype) abgelehnt.');
        }
        if (($raw['version'] ?? null) !== 1) {
            throw new InvalidArgumentException('Nicht unterstütztes Backup-Format (erwartet version: 1).');
        }
        $sourceVersion = (int)($raw['appVersion'] ?? 1);
        if ($sourceVersion > CS8_SCHEMA_VERSION) {
            throw new InvalidArgumentException("Backup stammt aus einer neueren Version ({$sourceVersion}).");
        }

        $base = self::createInitialState();
        $state = array_replace($base, $raw);
        $state['version'] = 1;
        $state['appVersion'] = 8;

        foreach (['review', 'profile', 'identity', 'game', 'backupInfo', 'v5', 'v6', 'v7', 'v8'] as $nestedKey) {
            $rawSub = is_array($raw[$nestedKey] ?? null) ? $raw[$nestedKey] : [];
            $state[$nestedKey] = array_replace($base[$nestedKey], $rawSub);
        }

        $state['v5']['jobMeta'] = array_replace(
            $base['v5']['jobMeta'],
            is_array($raw['v5']['jobMeta'] ?? null) ? $raw['v5']['jobMeta'] : []
        );
        $state['v6']['mode'] = self::mapLegacyMode((string)($state['v6']['mode'] ?? 'Core Discovery (40)'));

        $rawV7 = is_array($raw['v7'] ?? null) ? $raw['v7'] : [];
        $state['v7']['collections'] = (!empty($rawV7['collections']) && is_array($rawV7['collections']))
            ? array_values($rawV7['collections'])
            : self::DEFAULT_COLLECTIONS;
        $state['v7']['documents'] = array_replace(
            $base['v7']['documents'],
            is_array($rawV7['documents'] ?? null) ? $rawV7['documents'] : []
        );
        $rawGam = is_array($rawV7['gamification'] ?? null) ? $rawV7['gamification'] : [];
        $state['v7']['gamification'] = [
            'awarded' => is_array($rawGam['awarded'] ?? null) ? $rawGam['awarded'] : [],
            'totalXp' => (int)($rawGam['totalXp'] ?? 0),
            'activityDays' => is_array($rawGam['activityDays'] ?? null) ? array_values($rawGam['activityDays']) : []
        ];
        $state['v7']['resumeState'] = array_replace(
            $base['v7']['resumeState'],
            is_array($rawV7['resumeState'] ?? null) ? $rawV7['resumeState'] : []
        );

        if (!empty($state['profile']['aboutDraft']) && empty($state['v7']['documents']['aboutMedium'])) {
            $state['v7']['documents']['aboutMedium'] = (string)$state['profile']['aboutDraft'];
        }

        // Lossless V5/V6 gamification migration into unified ledger
        $awarded = $state['v7']['gamification']['awarded'];
        $days = array_flip($state['v7']['gamification']['activityDays']);
        foreach (($state['game']['earned'] ?? []) as $qKey => $entry) {
            if (!is_array($entry)) {
                continue;
            }
            $mKey = "answer:{$qKey}";
            if (!isset($awarded[$mKey])) {
                $awarded[$mKey] = [
                    'xp' => 10,
                    'at' => (string)($entry['at'] ?? gmdate('c')),
                    'label' => "Antwort {$qKey}"
                ];
            }
            if (!empty($entry['day'])) {
                $days[(string)$entry['day']] = true;
            }
        }
        foreach (($state['v6']['questAwards'] ?? []) as $qId => $at) {
            $mKey = "legacy-quest:{$qId}";
            if (!isset($awarded[$mKey])) {
                $awarded[$mKey] = [
                    'xp' => 50,
                    'at' => is_string($at) ? $at : gmdate('c'),
                    'label' => "V6 Challenge {$qId}"
                ];
            }
            if (is_string($at) && preg_match('/^\d{4}-\d{2}-\d{2}/', $at)) {
                $days[substr($at, 0, 10)] = true;
            }
        }
        $dayList = array_keys($days);
        sort($dayList);
        $totalXp = 0;
        foreach ($awarded as $item) {
            $totalXp += (int)($item['xp'] ?? 0);
        }
        $state['v7']['gamification']['awarded'] = $awarded;
        $state['v7']['gamification']['activityDays'] = $dayList;
        $state['v7']['gamification']['totalXp'] = $totalXp;

        // Normalize V6 visits mode keys
        if (is_array($state['v6']['visits'] ?? null)) {
            $nextVisits = [];
            foreach ($state['v6']['visits'] as $m => $v) {
                $mapped = self::mapLegacyMode((string)$m);
                if (!isset($nextVisits[$mapped])) {
                    $nextVisits[$mapped] = [];
                }
                if (is_array($v)) {
                    $nextVisits[$mapped] = array_replace($nextVisits[$mapped], $v);
                }
            }
            $state['v6']['visits'] = $nextVisits;
        }

        // Ensure projectMeta exists for every project record
        foreach (['Berufliche Projekte', 'Unabhängige Projekte'] as $regName) {
            foreach (($state['records'][$regName] ?? []) as $rec) {
                if (is_array($rec) && !empty($rec['id']) && !isset($state['v7']['projectMeta'][$rec['id']])) {
                    $state['v7']['projectMeta'][$rec['id']] = [
                        'assetIds' => [],
                        'coverAssetId' => '',
                        'beforeAfterPairs' => [],
                        'wizardStep' => 1
                    ];
                }
            }
        }

        // Ensure associative maps stay arrays/objects cleanly
        foreach (['answers', 'questionEdits', 'catalog', 'sourcePlans', 'records', 'coverage', 'outputStates', 'phaseStates', 'counters', 'knowledgeNotes', 'customFields', 'orgRenames'] as $objKey) {
            if (!is_array($state[$objKey] ?? null)) {
                $state[$objKey] = [];
            }
        }
        foreach (['customQuestions', 'customAssets', 'customSources', 'customGroups', 'customOrgs', 'hiddenOrgs'] as $listKey) {
            if (!is_array($state[$listKey] ?? null)) {
                $state[$listKey] = [];
            }
        }

        $state['v8']['schemaVersion'] = CS8_SCHEMA_VERSION;
        if ($sourceVersion < 8 && empty($state['v8']['migratedFrom'])) {
            $state['v8']['migratedFrom'] = "V{$sourceVersion}";
        }

        // Quarantine orphan check notice without deleting any user data
        if ($catalog !== null) {
            $check = self::validateV8($state, $catalog);
            if (!empty($check['errors'])) {
                throw new InvalidArgumentException(implode(' ', $check['errors']));
            }
        }

        return $state;
    }

    public static function validateV8(array $state, ?array $catalog = null): array
    {
        $errors = [];
        $warnings = [];

        if (!Security::safeKeys($state)) {
            return ['errors' => ['Unsichere Objektschlüssel erkannt.'], 'warnings' => []];
        }
        if (($state['version'] ?? null) !== 1) {
            return ['errors' => ['Ungültiges Basisschema (version !== 1).'], 'warnings' => []];
        }
        if ((int)($state['appVersion'] ?? 1) > CS8_SCHEMA_VERSION) {
            $errors[] = 'Backup stammt aus einer neueren Version.';
        }

        foreach (['answers', 'questionEdits', 'catalog', 'sourcePlans', 'records', 'coverage', 'outputStates', 'phaseStates', 'review', 'counters'] as $req) {
            if (!is_array($state[$req] ?? null)) {
                $errors[] = "Ungültiger Abschnitt: {$req}";
            }
        }
        if (!empty($errors)) {
            return ['errors' => $errors, 'warnings' => $warnings];
        }

        foreach (($state['answers'] ?? []) as $k => $v) {
            if (Security::sanitizeId((string)$k) === null || !is_array($v)) {
                $errors[] = "Ungültige Antwort-ID oder Struktur: {$k}";
                break;
            }
            foreach ($v as $val) {
                if (!is_string($val)) {
                    $errors[] = "Ungültiger Antwortwert bei {$k}";
                    break 2;
                }
            }
        }

        foreach (($state['counters'] ?? []) as $k => $cnt) {
            if (!is_int($cnt) || $cnt < 0) {
                $errors[] = "Ungültiger Registerzähler: {$k}";
                break;
            }
        }

        $seenRecIds = [];
        foreach (($state['records'] ?? []) as $regName => $rows) {
            if (!is_array($rows)) {
                $errors[] = "Ungültiges Register: {$regName}";
                break;
            }
            foreach ($rows as $row) {
                if (!is_array($row) || empty($row['id']) || Security::sanitizeId((string)$row['id']) === null || !is_array($row['data'] ?? null)) {
                    $errors[] = "Ungültiger Datensatz in {$regName}";
                    break 2;
                }
                if (isset($seenRecIds[$row['id']])) {
                    $errors[] = "Doppelte Datensatz-ID: {$row['id']}";
                    break 2;
                }
                $seenRecIds[$row['id']] = true;
            }
        }

        // Cycle check on V6 cross-references
        $links = is_array($state['v6']['links'] ?? null) ? $state['v6']['links'] : [];
        foreach ($links as $from => $to) {
            if ($from === $to) {
                $errors[] = "Selbstverweis nicht zulässig: {$from}";
                break;
            }
            $seen = [$from => true];
            $cur = $to;
            while (is_string($cur) && $cur !== '') {
                if (isset($seen[$cur])) {
                    $errors[] = "Zyklischer Querverweis bei {$from}";
                    break 2;
                }
                $seen[$cur] = true;
                $cur = $links[$cur] ?? null;
            }
        }

        // Validate ratings in interests ('' or 0..5)
        foreach (($state['v6']['interests'] ?? []) as $item) {
            if (!is_array($item) || Security::sanitizeId((string)($item['id'] ?? '')) === null) {
                $errors[] = 'Ungültiger Interessen-Eintrag.';
                break;
            }
            foreach (['motivation', 'experience', 'ambition'] as $f) {
                $val = (string)($item[$f] ?? '');
                if ($val !== '' && !in_array($val, ['0', '1', '2', '3', '4', '5'], true)) {
                    $errors[] = 'Ungültige Interessen-Bewertung (nur 0–5 oder leer).';
                    break 2;
                }
            }
        }

        // Media asset uniqueness
        $mediaSeen = [];
        foreach (($state['v7']['mediaAssets'] ?? []) as $asset) {
            $id = (string)($asset['id'] ?? '');
            if ($id === '' || isset($mediaSeen[$id])) {
                $errors[] = 'Doppelte oder fehlende Media-Asset-ID.';
                break;
            }
            $mediaSeen[$id] = true;
        }

        if ($catalog !== null) {
            $groups = array_merge($catalog['groups'] ?? [], $state['customGroups'] ?? []);
            $groupMap = [];
            foreach ($groups as $g) {
                if (isset($groupMap[$g['id']])) {
                    $errors[] = "Doppelte Themenbereichs-ID: {$g['id']}";
                    break;
                }
                $groupMap[$g['id']] = true;
            }

            $questions = array_merge($catalog['questions'] ?? [], $state['customQuestions'] ?? []);
            $orgs = array_merge($catalog['orgs'] ?? [], $state['customOrgs'] ?? []);
            $validKeys = [];
            $seenQ = [];
            foreach ($questions as $q) {
                if (isset($seenQ[$q['id']])) {
                    $errors[] = "Doppelte Fragen-ID: {$q['id']}";
                    break;
                }
                $seenQ[$q['id']] = true;
                if (!isset($groupMap[$q['group']])) {
                    $errors[] = "Frage {$q['id']} verweist auf unbekannten Themenbereich {$q['group']}";
                    break;
                }
                if ($q['group'] === 'C') {
                    foreach ($orgs as $idx => $_) {
                        $validKeys[$q['id'] . '@' . $idx] = true;
                    }
                } else {
                    $validKeys[$q['id']] = true;
                }
            }

            $orphans = 0;
            foreach (array_keys($state['answers'] ?? []) as $k) {
                if (!isset($validKeys[$k])) {
                    $orphans++;
                }
            }
            if ($orphans > 0) {
                $warnings[] = "{$orphans} Antwort(en) ohne aktuelle Katalogfrage (Altbestand) bleiben geschützt erhalten.";
            }
        }

        return ['errors' => $errors, 'warnings' => $warnings];
    }

    public static function summarize(array $state): array
    {
        $recCount = 0;
        foreach (($state['records'] ?? []) as $rows) {
            if (is_array($rows)) {
                $recCount += count($rows);
            }
        }
        return [
            'appVersion' => (int)($state['appVersion'] ?? 1),
            'updated' => (string)($state['updated'] ?? 'Unbekannt'),
            'answers' => count((array)($state['answers'] ?? [])),
            'records' => $recCount,
            'mediaAssets' => count($state['v7']['mediaAssets'] ?? []),
            'claims' => count($state['v5']['claims'] ?? []),
            'excerpts' => count($state['v5']['excerpts'] ?? []),
            'jobs' => count($state['v5']['jobs'] ?? []),
            'values' => count($state['v6']['values'] ?? []),
            'interests' => count($state['v6']['interests'] ?? []),
            'xp' => (int)($state['v7']['gamification']['totalXp'] ?? 0),
            'history' => count($state['v6']['history'] ?? []) + (int)($state['v6']['archivedHistoryCount'] ?? 0)
        ];
    }

    /**
     * Converts empty associative PHP arrays to stdClass objects so json_encode emits `{}` instead of `[]` for JS maps.
     */
    public static function forJson(array $state): array
    {
        $asObj = static fn (mixed $v): object => (is_array($v) && count($v) === 0) ? new stdClass() : (is_array($v) ? (object)$v : new stdClass());
        $mapIfEmpty = static fn (mixed $v): mixed => (is_array($v) && count($v) === 0) ? new stdClass() : $v;

        $topMaps = [
            'answers', 'questionEdits', 'customFields', 'orgRenames', 'catalog',
            'sourcePlans', 'records', 'coverage', 'outputStates', 'phaseStates',
            'counters', 'knowledgeNotes'
        ];
        foreach ($topMaps as $k) {
            if (array_key_exists($k, $state) && is_array($state[$k]) && count($state[$k]) === 0) {
                $state[$k] = new stdClass();
            }
        }
        if (isset($state['game']) && is_array($state['game'])) {
            $state['game']['earned'] = $mapIfEmpty($state['game']['earned'] ?? []);
        }
        if (isset($state['v6']) && is_array($state['v6'])) {
            foreach (['branches', 'skills', 'follow', 'links', 'questAwards', 'visits', 'revisions'] as $vk) {
                if (array_key_exists($vk, $state['v6'])) {
                    $state['v6'][$vk] = $mapIfEmpty($state['v6'][$vk]);
                }
            }
        }
        if (isset($state['v7']) && is_array($state['v7'])) {
            $state['v7']['projectMeta'] = $mapIfEmpty($state['v7']['projectMeta'] ?? []);
            if (isset($state['v7']['gamification']) && is_array($state['v7']['gamification'])) {
                $state['v7']['gamification']['awarded'] = $mapIfEmpty($state['v7']['gamification']['awarded'] ?? []);
            }
        }
        return $state;
    }

    public static function diffStates(array $current, array $incoming): array
    {
        $curA = (array)($current['answers'] ?? []);
        $incA = (array)($incoming['answers'] ?? []);
        $removed = array_values(array_diff(array_keys($curA), array_keys($incA)));
        $added = array_values(array_diff(array_keys($incA), array_keys($curA)));
        $changed = [];
        foreach ($curA as $k => $val) {
            if (array_key_exists($k, $incA) && json_encode($val) !== json_encode($incA[$k])) {
                $changed[] = $k;
            }
        }
        return [
            'current' => self::summarize($current),
            'incoming' => self::summarize($incoming),
            'removed' => $removed,
            'added' => $added,
            'changed' => $changed
        ];
    }
}
