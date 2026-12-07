"""Cron audit recorder for Mirofish i18n run 2026-12-07 09:02 WIB (pinned evidence, no re-build)."""
import json, os, shutil, subprocess, datetime

REPO = '/home/biezz/Mirofish-enterprise'
BOARD = f'{REPO}/.state/board/audit-board-mirofish-i18n-cron.json'
REPORT = f'{REPO}/.state/validation/audit-board-mirofish-i18n-cron/p01-audit.md'
NOW = '2026-12-07T09:02:00+07:00'

section = """
## Run 2026-12-07 09:02 WIB (cron, delta i18n nol)

- Jules `3767768341149407718`: **stable**. `lastActivity` `sessionCompleted` @ `2026-10-28T09:40:19Z` (idle 40 hari); `lastAgentMessage` `2026-10-15T11:04:39Z` (permintaan izin ganti pendekatan tidak pernah dijawab). PR #48 `OPEN`/`isDraft:true`, head `51d6439`, `mergeable:CONFLICTING`, `mergeStateStatus:DIRTY`, `updatedAt 2026-10-28T09:40:40Z`.
- Repo: `git fetch` dijalankan. HEAD `4692fe3`; `origin/main` `68fb7f5` (Merge PR #92: bump filelock 4.2.9→4.3.0 di `/backend`). Satu-satunya perubahan upstream sejak run 08:27 = `backend/uv.lock` (+9/−7), **tidak menyentuh frontend**. `HEAD:frontend/src` = `origin/main:frontend/src` = `457f2b493b06d9daba3e619051349b02b089cf56` → sumber i18n tidak berubah.
- Worktree kotor tidak berubah: 4 vue + 3 `frontend/locales/*.json` (mtime 2026-12-06 18:16) + untracked `check_parity.js`.

## Checklist
- **V1: NOT MET** — kamus aktif root `locales/` 913/913/913 key, paritas 3 bahasa 100%; tetapi 3 key dipakai komponen live absen di root: `step1.generatedEntityTypes`, `step1.generatedRelationTypes`, `step4.deepInsight`. Counter pinned (`i18n_strings.py`, reachable-only): **334 / 23 file, CJK 0**.
- **V2: PARTIAL** — `npm run build` exit 0, 1.93 s, 186 modul, `dist/assets/index-DJY3ywff.js` 632.66 kB / 190.77 kB gzip (hash bundle identik run 08:27). Tidak ada test suite.
- **V3: PASS** — tidak ada kode baru di run ini; tree sumber identik. Tidak ada secret/authn/injection/SSRF baru.
- **V4: MET (carry-forward run 08:27, registry npm 2026-12-07)** — vue 3.5.47, vue-i18n 11.4.26, vue-router 5.6.1, vite 8.4.1, @vitejs/plugin-vue 6.1.1; lock-faithful (vue 3.5.46 / vue-i18n 11.4.24 / vite 8.4.0 / plugin-vue 6.0.11) sesuai caret. Docs: https://vue-i18n.intlify.dev/guide/advanced/lazy.html , https://vite.dev/guide/build.html.
- **V5: FAIL** — chunk tunggal 632.66 kB > 500 kB; `[INEFFECTIVE_DYNAMIC_IMPORT] src/store/pendingUpload.js`; eager `import.meta.glob` memuat 3 kamus saat startup (F-013).
- **V6: FAIL** — bundle memuat literal key mentah `step1.generatedEntityTypes` x1, `step1.generatedRelationTypes` x2, `step4.deepInsight` x1 → vue-i18n merender path key ke pengguna.
- **V7: findings** — F-051 duplikat blok `v-if="projectData?.ontology?.edge_types"` di `Step1GraphBuild.vue:91` & `:107` masih ada; 5 komponen dead (F-029) tidak berubah.
- **V8: needs work** — report/board/session-log dipersist; keputusan owner masih menggantung (PR #48, 5 komponen dead, worktree kotor).

## Findings (carry-forward, tanpa temuan baru)
- [F-050] (BLOCKER, open) 3 key dipakai komponen live absen di kamus aktif root `locales/`. Fix: tambah ke `locales/{en,zh,id}.json`.
- [F-051] (MAJOR, open) blok `edge_types` duplikat `Step1GraphBuild.vue:91/107`.
- [F-013] (MINOR, open) eager `import.meta.glob` → 632.66 kB.
- [F-029] (MAJOR, open, escalated 3/3) 5 komponen dead.
- [F-030] (MAJOR, open) 334 hardcoded string user-facing / 23 file reachable.
- [F-052] (MINOR, open) `zh.json` nilai berbahasa Indonesia; `id.json` "Cepat Cari" tidak baku.
- [F-012] (MINOR, open) `languages.json` 8 bahasa vs 3 file locale.
- [F-035] (MINOR, open) `__dirname` di `vite.config.js`.

## Decision
**FAIL** — delta i18n nol vs run 08:27 (tree `frontend/src` identik, bundle hash identik, PR #48 statis, Jules idle 40 hari). Satu-satunya perubahan upstream: merge dependabot `backend/uv.lock` (filelock 4.3.0), di luar scope i18n. F-050 BLOCKER + F-051 MAJOR + F-013/F-029/F-030 tetap terbuka. Card `c-mirofish-cron-02` tetap `REWORK`.

## Storage & Compliance
- Audit/build LOKAL di /home/biezz; tanpa GitHub Actions. `dist/` dipindah ke scratch (auto-prune 24 jam).
- Commit `.state` menyertakan `[skip ci]`. Perubahan frontend setengah jadi TIDAK di-commit.
"""

with open(REPORT, 'a', encoding='utf-8') as f:
    f.write(section)

board_doc = json.load(open(BOARD, encoding='utf-8'))
board = board_doc['board']
notes_02 = ("CRON 2026-12-07 09:02 WIB: V1-V8 rerun (fresh cron context). Delta i18n NOL vs 08:27: "
            "HEAD:frontend/src 457f2b49 = origin/main:frontend/src; bundle hash index-DJY3ywff.js identik. "
            "origin/main maju 1 commit (68fb7f5, merge PR #92 bump filelock di backend/uv.lock) — di luar scope. "
            "Jules stable sessionCompleted 2026-10-28T09:40:19Z (idle 40d). PR #48 OPEN draft head 51d6439 CONFLICTING/DIRTY. "
            "Counters pinned: root 913/913/913, frontend 916/916/916, hardcoded 334/23 (CJK 0), dead 5. "
            "Build exit 0, 1.93s, 632.66 kB; raw key leak x4 (F-050) + dup edge_types block :91/:107 (F-051) masih ada. "
            "Verdict: FAIL. Report: .state/validation/audit-board-mirofish-i18n-cron/p01-audit.md")
notes_19 = ("Monitoring 2026-12-07 09:02 WIB: Jules stable (sessionCompleted 2026-10-28T09:40:19Z, idle 40 hari), "
            "PR #48 OPEN draft head 51d6439 CONFLICTING/DIRTY tanpa pergerakan. origin/main 68fb7f5 (+1: dependabot filelock/backend), "
            "frontend/src tidak berubah. Delta audit NOL; verdict FAIL berlanjut; butuh keputusan owner.")
for c in board['cards']:
    if c['card_id'] == 'c-mirofish-cron-02':
        c['status'] = 'REWORK'; c['severity'] = 'FAIL'
        c['finding_ref'] = 'F-050, F-051, F-013, F-029, F-030'
        c['notes'] = notes_02; c['updated_at'] = NOW
    elif c['card_id'] == 'c-mirofish-cron-19':
        c['notes'] = notes_19; c['updated_at'] = NOW
board['updated_at'] = NOW
board_doc['updated_at'] = NOW
json.dump(board_doc, open(BOARD, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)

log = f"""
## 2026-12-07 09:02 WIB — i18n cron audit (p01) — VERDICT FAIL
- Jules 3767768341149407718: stable, sessionCompleted 2026-10-28T09:40:19Z (idle 40d); PR #48 draft head 51d6439 CONFLICTING/DIRTY.
- Repo: fetch OK; HEAD 4692fe3; origin/main 68fb7f5 (+1 = PR #92 bump filelock backend/uv.lock); frontend/src tree 457f2b49 identik.
- Counters pinned: root 913/913/913, frontend 916/916/916, hardcoded 334/23 (CJK 0), dead 5.
- Build: exit 0, 1.93s, 186 modul, index-DJY3ywff.js 632.66 kB / 190.77 kB gzip; raw key leak x4 (F-050), dup edge_types :91/:107 (F-051).
- Verdict FAIL (delta i18n nol, tanpa temuan baru). Report: .state/validation/audit-board-mirofish-i18n-cron/p01-audit.md
"""
for p in (f'{REPO}/.state/session-log.md', '/home/biezz/.state/session-log.md'):
    if os.path.exists(p):
        with open(p, 'a', encoding='utf-8') as f:
            f.write(log)

# mirror board+report to workspace state tree (union, no overwrite of other cards)
wb = '/home/biezz/.state/board/audit-board-mirofish-i18n-cron.json'
if os.path.exists(wb):
    try:
        other = json.load(open(wb, encoding='utf-8'))
        ids = {c['card_id'] for c in other.get('board', {}).get('cards', [])}
        for c in board['cards']:
            if c['card_id'] not in ids:
                other['board']['cards'].append(c)
        for c in other['board']['cards']:
            if c['card_id'] == 'c-mirofish-cron-02':
                c.update({'status': 'REWORK', 'severity': 'FAIL', 'notes': notes_02, 'updated_at': NOW})
            if c['card_id'] == 'c-mirofish-cron-19':
                c.update({'notes': notes_19, 'updated_at': NOW})
        other['player'] = None
        other['board']['updated_at'] = NOW
        other['updated_at'] = NOW
        other.pop('player', None)
        json.dump(other, open(wb, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    except Exception as e:
        print('workspace board mirror skipped:', e)

ws_rep = '/home/biezz/.state/validation/audit-board-mirofish-i18n-cron/p01-audit.md'
if os.path.exists(ws_rep):
    with open(ws_rep, 'a', encoding='utf-8') as f:
        f.write(section)

scratch = '/home/biezz/.hermes/cache/scratch'
dist = f'{REPO}/frontend/dist'
if os.path.isdir(dist):
    dst = f'{scratch}/mirofish-i18n-dist-20261207-0902'
    shutil.rmtree(dst, ignore_errors=True)
    shutil.move(dist, dst)
    print('dist ->', dst)
print('recorded OK')
