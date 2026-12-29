<?php
declare(strict_types=1);

if (!defined('CS8_APP')) {
    http_response_code(403);
    exit('Forbidden');
}

final class SelectiveRestore
{
    private const RIGHTS_STRICTNESS = [
        'Öffentlich freigegeben' => 1,
        'Vertraulich im Gespräch' => 2,
        'Vertraulich' => 2,
        'Ungeklärt' => 3,
        'Intern / Privat' => 3,
        'Gesperrt' => 4,
        'Intern' => 4,
        'Nicht weitergeben' => 4
    ];

    private static function normHash(mixed $val): string
    {
        return hash('sha256', json_encode($val, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES) ?: '');
    }

    private static function nextFreeId(string $prefix, int $pad, array $existingIds): string
    {
        $set = array_flip($existingIds);
        $n = 1;
        do {
            $cand = $prefix . '-' . str_pad((string)$n, $pad, '0', STR_PAD_LEFT);
            $n++;
        } while (isset($set[$cand]));
        return $cand;
    }

    private static function isProtectedStricterRights(string $currentRights, string $incomingRights): bool
    {
        $c = self::RIGHTS_STRICTNESS[$currentRights] ?? 3;
        $i = self::RIGHTS_STRICTNESS[$incomingRights] ?? 3;
        return $c > $i;
    }

    /**
     * Analyzes partial payload items against current server state by stable ID (never timestamp-only!).
     */
    public static function analyze(array $currentState, int $currentRevision, array $partial, array $manifest, array $stagedMedia = []): array
    {
        $currentState = json_decode(json_encode($currentState, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES) ?: '{}', true) ?: [];
        $partial = json_decode(json_encode($partial, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES) ?: '{}', true) ?: [];
        $items = [];
        $counts = ['new' => 0, 'unchanged' => 0, 'changed' => 0];
        $missingDependencies = is_array($manifest['missingDependencies'] ?? null) ? $manifest['missingDependencies'] : [];

        // Verify outgoing references against union of current state + partial
        $knownIds = [];
        foreach (array_keys((array)($currentState['answers'] ?? [])) as $k) {
            $knownIds[(string)$k] = true;
        }
        foreach (($currentState['records'] ?? []) as $rows) {
            if (is_array($rows)) {
                foreach ($rows as $r) {
                    if (!empty($r['id'])) {
                        $knownIds[(string)$r['id']] = true;
                    }
                }
            }
        }
        foreach (($currentState['v7']['mediaAssets'] ?? []) as $a) {
            if (!empty($a['id'])) {
                $knownIds[(string)$a['id']] = true;
            }
        }
        foreach (array_keys($stagedMedia) as $mid) {
            $knownIds[(string)$mid] = true;
        }
        foreach (array_keys((array)($partial['answers'] ?? [])) as $k) {
            $knownIds[(string)$k] = true;
        }

        // Re-evaluate missing dependencies accurately against live workspace
        $liveMissing = [];
        foreach ($missingDependencies as $dep) {
            $did = (string)($dep['id'] ?? '');
            if ($did === '') {
                continue;
            }
            if (!isset($knownIds[$did]) || (str_starts_with($did, 'MED-') && !isset($stagedMedia[$did]) && !isset($knownIds[$did]))) {
                $liveMissing[] = $dep;
            } elseif (str_starts_with($did, 'MED-') && !isset($stagedMedia[$did])) {
                // Present on current server already; note if binary missing in stage only
                $serverMedia = Storage::readMediaIndex();
                if (!isset($serverMedia[$did])) {
                    $liveMissing[] = $dep;
                }
            }
        }

        $pushItem = static function (string $itemKey, string $kind, string $id, string $label, mixed $curVal, mixed $incVal, string $curRights = '', string $incRights = '') use (&$items, &$counts): void {
            if ($curVal === null) {
                $status = 'new';
            } elseif (self::normHash($curVal) === self::normHash($incVal)) {
                $status = 'unchanged';
            } else {
                $status = 'changed';
            }
            $counts[$status]++;
            $items[] = [
                'itemKey' => $itemKey,
                'kind' => $kind,
                'id' => $id,
                'label' => $label,
                'status' => $status,
                'before' => $curVal,
                'after' => $incVal,
                'beforeRights' => $curRights,
                'afterRights' => $incRights,
                'supportsCopy' => in_array($kind, ['project', 'job', 'portfolio', 'claim', 'excerpt'], true)
            ];
        };

        // 1. Answers
        foreach (($partial['answers'] ?? []) as $key => $incAns) {
            $curAns = $currentState['answers'][$key] ?? null;
            $pushItem(
                "answer:{$key}",
                'answer',
                (string)$key,
                "Antwort {$key}",
                $curAns,
                $incAns,
                (string)($curAns['visibility'] ?? ''),
                (string)($incAns['visibility'] ?? '')
            );
        }

        // 2. Projects & Records
        foreach (($partial['records'] ?? []) as $regName => $rows) {
            if (!is_array($rows)) {
                continue;
            }
            $curById = [];
            foreach (($currentState['records'][$regName] ?? []) as $cr) {
                if (!empty($cr['id'])) {
                    $curById[(string)$cr['id']] = $cr;
                }
            }
            $isProject = in_array($regName, ['Berufliche Projekte', 'Unabhängige Projekte'], true);
            foreach ($rows as $row) {
                $id = (string)($row['id'] ?? '');
                if ($id === '') {
                    continue;
                }
                $curRow = $curById[$id] ?? null;
                $incMeta = $partial['projectMeta'][$id] ?? null;
                $curMeta = $curRow ? ($currentState['v7']['projectMeta'][$id] ?? null) : null;
                $curPayload = $curRow ? ($isProject ? ['record' => $curRow, 'meta' => $curMeta] : $curRow) : null;
                $incPayload = $isProject ? ['record' => $row, 'meta' => $incMeta] : $row;
                $title = (string)($row['data']['Projektname'] ?? ($row['data']['Unternehmen'] ?? $id));
                $curR = (string)($curRow['data']['Freigabestatus'] ?? ($curRow['data']['Status'] ?? ''));
                $incR = (string)($row['data']['Freigabestatus'] ?? ($row['data']['Status'] ?? ''));
                $pushItem(
                    ($isProject ? 'project' : 'record') . ":{$regName}:{$id}",
                    $isProject ? 'project' : 'record',
                    $id,
                    "{$regName} · {$title}",
                    $curPayload,
                    $incPayload,
                    $curR,
                    $incR
                );
            }
        }

        // 3. Media Assets
        $curMediaById = [];
        foreach (($currentState['v7']['mediaAssets'] ?? []) as $m) {
            if (!empty($m['id'])) {
                $curMediaById[(string)$m['id']] = $m;
            }
        }
        foreach (($partial['mediaAssets'] ?? []) as $m) {
            $id = (string)($m['id'] ?? '');
            if ($id === '') {
                continue;
            }
            $curM = $curMediaById[$id] ?? null;
            $pushItem(
                "media:{$id}",
                'media',
                $id,
                'Medium · ' . (string)($m['title'] ?? $m['filename'] ?? $id),
                $curM,
                $m,
                (string)($curM['rights'] ?? ''),
                (string)($m['rights'] ?? '')
            );
        }

        // 4. Values & Interests
        if (is_array($partial['values'] ?? null)) {
            $pushItem('values', 'values', 'V6-VALUES', 'Werte-Ranking', $currentState['v6']['values'] ?? null, $partial['values']);
        }
        if (($partial['valueNotes'] ?? null) !== null && $partial['valueNotes'] !== '') {
            $pushItem('valueNotes', 'valueNotes', 'V6-VALUES-NOTE', 'Werte-Zielkonflikte', $currentState['v6']['valueNotes'] ?? '', $partial['valueNotes']);
        }
        $curIntById = [];
        foreach (($currentState['v6']['interests'] ?? []) as $it) {
            if (!empty($it['id'])) {
                $curIntById[(string)$it['id']] = $it;
            }
        }
        foreach (($partial['interests'] ?? []) as $it) {
            $id = (string)($it['id'] ?? '');
            if ($id === '') {
                continue;
            }
            $curI = $curIntById[$id] ?? null;
            $pushItem("interest:{$id}", 'interest', $id, 'Interesse · ' . (string)($it['title'] ?? $id), $curI, $it);
        }

        // 5. Skills meta
        foreach (($partial['skills'] ?? []) as $k => $v) {
            $curS = $currentState['v6']['skills'][$k] ?? null;
            $pushItem("skillMeta:{$k}", 'skillMeta', (string)$k, "Kompetenz-Präferenz {$k}", $curS, $v);
        }

        // 6. Portfolio collections, Jobs, Claims, Excerpts, Analyses
        $listScopes = [
            ['port', 'portfolio', $partial['portfolioCollections'] ?? [], $currentState['v7']['portfolioCollections'] ?? [], 'Portfolio · ', 'title'],
            ['job', 'job', $partial['jobs'] ?? [], $currentState['v5']['jobs'] ?? [], 'Stelle · ', 'title'],
            ['claim', 'claim', $partial['claims'] ?? [], $currentState['v5']['claims'] ?? [], 'Aussage · ', 'category'],
            ['excerpt', 'excerpt', $partial['excerpts'] ?? [], $currentState['v5']['excerpts'] ?? [], 'Auszug · ', 'label'],
            ['analysis', 'analysis', $partial['analyses'] ?? [], $currentState['v6']['analyses'] ?? [], 'KI-Analyse · ', 'title']
        ];
        foreach ($listScopes as [$prefix, $kind, $incArr, $curArr, $lblPre, $lblKey]) {
            $curMap = [];
            foreach ($curArr as $row) {
                if (!empty($row['id'])) {
                    $curMap[(string)$row['id']] = $row;
                }
            }
            foreach ($incArr as $row) {
                $id = (string)($row['id'] ?? '');
                if ($id === '') {
                    continue;
                }
                $curRow = $curMap[$id] ?? null;
                $pushItem("{$prefix}:{$id}", $kind, $id, $lblPre . (string)($row[$lblKey] ?? $id), $curRow, $row);
            }
        }

        // 7. Documents & Identity (if included in document/area scope)
        if (!empty($partial['documents'])) {
            $pushItem('documents', 'documents', 'V7-DOCUMENTS', 'Dokumentenentwürfe', $currentState['v7']['documents'] ?? [], $partial['documents']);
        }
        if (is_array($partial['identity'] ?? null)) {
            $pushItem('identity', 'identity', 'V8-IDENTITY', 'Profil-Identität', $currentState['identity'] ?? [], $partial['identity']);
        }

        $baseRevision = (int)($manifest['baseRevision'] ?? 0);
        return [
            'currentRevision' => $currentRevision,
            'sourceBaseRevision' => $baseRevision,
            'serverNewerThanBase' => $baseRevision > 0 && $currentRevision > $baseRevision,
            'containsUnsavedChanges' => !empty($manifest['backupScope']['containsUnsavedChanges']),
            'counts' => $counts,
            'hasConflicts' => $counts['changed'] > 0,
            'items' => $items,
            'missingDependencies' => $liveMissing,
            'resumePosition' => $partial['resumePosition'] ?? null
        ];
    }

    /**
     * Applies selective merge decisions without overwriting uninvolved workspace data.
     */
    public static function apply(
        array $currentState,
        int $currentRevision,
        array $partial,
        array $manifest,
        array $decisions,
        array $stagedMedia = [],
        bool $preserveExistingRights = true,
        bool $applyResumePosition = false
    ): array {
        $currentState = json_decode(json_encode($currentState, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES) ?: '{}', true) ?: [];
        $partial = json_decode(json_encode($partial, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES) ?: '{}', true) ?: [];
        $analysis = self::analyze($currentState, $currentRevision, $partial, $manifest, $stagedMedia);
        $next = json_decode(json_encode($currentState, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES) ?: '{}', true) ?: $currentState;

        $mediaIdsToMerge = [];
        $applied = 0;
        $skipped = 0;
        $copied = 0;

        foreach ($analysis['items'] as $item) {
            $key = $item['itemKey'];
            $status = $item['status'];
            $action = $decisions[$key] ?? ($status === 'new' ? 'apply' : ($status === 'unchanged' ? 'skip' : ''));

            if ($status === 'changed' && !in_array($action, ['apply', 'skip', 'merge', 'copy'], true)) {
                throw new InvalidArgumentException("Konflikt für „{$item['label']}“ ({$item['id']}) erfordert ausdrückliche Entscheidung (apply/skip/merge/copy).");
            }
            if ($action === '' || $action === 'skip') {
                $skipped++;
                continue;
            }

            $kind = $item['kind'];
            $id = $item['id'];

            if ($kind === 'answer') {
                $inc = $item['after'];
                $cur = $next['answers'][$id] ?? null;
                if ($action === 'merge' && is_array($cur)) {
                    $merged = array_replace($cur, array_filter($inc, static fn($v) => $v !== '' && $v !== null));
                    if ($preserveExistingRights && self::isProtectedStricterRights((string)($cur['visibility'] ?? ''), (string)($inc['visibility'] ?? ''))) {
                        $merged['visibility'] = $cur['visibility'];
                    }
                    $next['answers'][$id] = $merged;
                } else {
                    if ($preserveExistingRights && is_array($cur) && self::isProtectedStricterRights((string)($cur['visibility'] ?? ''), (string)($inc['visibility'] ?? ''))) {
                        $inc['visibility'] = $cur['visibility'];
                    }
                    $next['answers'][$id] = $inc;
                }
                $applied++;
            } elseif ($kind === 'project') {
                [, $regName] = explode(':', $key, 3);
                $incRec = $item['after']['record'];
                $incMeta = $item['after']['meta'] ?? null;
                $existingRows = $next['records'][$regName] ?? [];
                $existingIds = array_map(static fn($r) => (string)($r['id'] ?? ''), $existingRows);

                if ($action === 'copy') {
                    $prefix = $regName === 'Unabhängige Projekte' ? 'IND' : 'PRJ';
                    $newId = self::nextFreeId($prefix, 3, $existingIds);
                    $copyRec = $incRec;
                    $copyRec['id'] = $newId;
                    if (!empty($copyRec['data']['Projektname'])) {
                        $copyRec['data']['Projektname'] .= ' (Wiederhergestellt)';
                    }
                    $next['records'][$regName][] = $copyRec;
                    if (is_array($incMeta)) {
                        $next['v7']['projectMeta'][$newId] = $incMeta;
                    }
                    $copied++;
                } else {
                    $idx = array_search($id, $existingIds, true);
                    if ($idx === false) {
                        $next['records'][$regName][] = $incRec;
                    } else {
                        $curRec = $existingRows[$idx];
                        if ($action === 'merge') {
                            $curData = is_array($curRec['data'] ?? null) ? $curRec['data'] : [];
                            $incData = is_array($incRec['data'] ?? null) ? $incRec['data'] : [];
                            $mergedData = array_replace($curData, array_filter($incData, static fn($v) => $v !== '' && $v !== null));
                            if ($preserveExistingRights && self::isProtectedStricterRights((string)($curData['Freigabestatus'] ?? ''), (string)($incData['Freigabestatus'] ?? ''))) {
                                $mergedData['Freigabestatus'] = $curData['Freigabestatus'];
                            }
                            $next['records'][$regName][$idx]['data'] = $mergedData;
                        } else {
                            if ($preserveExistingRights && self::isProtectedStricterRights((string)($curRec['data']['Freigabestatus'] ?? ''), (string)($incRec['data']['Freigabestatus'] ?? ''))) {
                                $incRec['data']['Freigabestatus'] = $curRec['data']['Freigabestatus'];
                            }
                            $next['records'][$regName][$idx] = $incRec;
                        }
                    }
                    if (is_array($incMeta)) {
                        $next['v7']['projectMeta'][$id] = $incMeta;
                    }
                    $applied++;
                }
            } elseif ($kind === 'record') {
                [, $regName] = explode(':', $key, 3);
                $rows = $next['records'][$regName] ?? [];
                $idx = null;
                foreach ($rows as $i => $r) {
                    if (($r['id'] ?? '') === $id) {
                        $idx = $i;
                        break;
                    }
                }
                if ($idx === null) {
                    $next['records'][$regName][] = $item['after'];
                } else {
                    $next['records'][$regName][$idx] = $item['after'];
                }
                $applied++;
            } elseif ($kind === 'media') {
                $incAsset = $item['after'];
                $assets = $next['v7']['mediaAssets'] ?? [];
                $idx = null;
                foreach ($assets as $i => $a) {
                    if (($a['id'] ?? '') === $id) {
                        $idx = $i;
                        break;
                    }
                }
                if ($idx === null) {
                    $next['v7']['mediaAssets'][] = $incAsset;
                } else {
                    $curRights = (string)($assets[$idx]['rights'] ?? 'Ungeklärt');
                    $incRights = (string)($incAsset['rights'] ?? 'Ungeklärt');
                    if ($preserveExistingRights && self::isProtectedStricterRights($curRights, $incRights)) {
                        $incAsset['rights'] = $curRights;
                    }
                    $next['v7']['mediaAssets'][$idx] = $incAsset;
                }
                if (isset($stagedMedia[$id])) {
                    $mediaIdsToMerge[] = $id;
                }
                $applied++;
            } elseif ($kind === 'values') {
                $next['v6']['values'] = $item['after'];
                $applied++;
            } elseif ($kind === 'valueNotes') {
                $next['v6']['valueNotes'] = $item['after'];
                $applied++;
            } elseif ($kind === 'skillMeta') {
                $next['v6']['skills'][$id] = $item['after'];
                $applied++;
            } elseif ($kind === 'interest') {
                $list = $next['v6']['interests'] ?? [];
                $idx = null;
                foreach ($list as $i => $x) {
                    if (($x['id'] ?? '') === $id) {
                        $idx = $i;
                        break;
                    }
                }
                $inc = $item['after'];
                if ($idx === null) {
                    $next['v6']['interests'][] = $inc;
                } else {
                    if ($preserveExistingRights && empty($list[$idx]['publicApproved']) && !empty($inc['publicApproved'])) {
                        $inc['publicApproved'] = false;
                    }
                    $next['v6']['interests'][$idx] = $inc;
                }
                $applied++;
            } elseif (in_array($kind, ['portfolio', 'job', 'claim', 'excerpt', 'analysis'], true)) {
                $loc = match ($kind) {
                    'portfolio' => ['v7', 'portfolioCollections', 'PRT', 4, 'title'],
                    'job' => ['v5', 'jobs', 'JOB', 4, 'title'],
                    'claim' => ['v5', 'claims', 'CLM', 4, 'category'],
                    'excerpt' => ['v5', 'excerpts', 'EXT', 4, 'label'],
                    'analysis' => ['v6', 'analyses', 'ANA', 6, 'title']
                };
                [$ns, $arrKey, $prefix, $pad, $nameField] = $loc;
                $arr = $next[$ns][$arrKey] ?? [];
                $ids = array_map(static fn($r) => (string)($r['id'] ?? ''), $arr);
                $inc = $item['after'];
                if ($action === 'copy') {
                    $newId = self::nextFreeId($prefix, $pad, $ids);
                    $inc['id'] = $newId;
                    if (!empty($inc[$nameField])) {
                        $inc[$nameField] .= ' (Kopie)';
                    }
                    $next[$ns][$arrKey][] = $inc;
                    $copied++;
                } else {
                    $idx = array_search($id, $ids, true);
                    if ($idx === false) {
                        $next[$ns][$arrKey][] = $inc;
                    } else {
                        $next[$ns][$arrKey][$idx] = $inc;
                    }
                    $applied++;
                }
            } elseif ($kind === 'documents') {
                $curDocs = $next['v7']['documents'] ?? [];
                $incDocs = $item['after'];
                $next['v7']['documents'] = $action === 'merge' ? array_replace($curDocs, $incDocs) : $incDocs;
                $applied++;
            } elseif ($kind === 'identity') {
                $curId = $next['identity'] ?? [];
                $incId = $item['after'];
                $next['identity'] = $action === 'merge' ? array_replace($curId, array_filter($incId, static fn($v) => $v !== '')) : $incId;
                $applied++;
            }
        }

        if ($applyResumePosition && is_array($partial['resumePosition'] ?? null)) {
            $rp = $partial['resumePosition'];
            if (!empty($rp['lastMissionKey'])) {
                $next['v6']['lastMissionKey'] = (string)$rp['lastMissionKey'];
            }
            if (!empty($rp['mode'])) {
                $next['v6']['mode'] = (string)$rp['mode'];
            }
            if (is_array($rp['resumeState'] ?? null)) {
                $next['v7']['resumeState'] = array_replace($next['v7']['resumeState'] ?? [], $rp['resumeState']);
            }
        }

        return [
            'nextState' => $next,
            'mediaIdsToMerge' => array_values(array_unique($mediaIdsToMerge)),
            'stats' => ['applied' => $applied, 'copied' => $copied, 'skipped' => $skipped]
        ];
    }
}
