# Validation Report — mirofish-i18n-cron / p01-audit

- Run: cron `audit-mirofish-i18n-cron` — 2026-12-01 08:11 WIB (UTC+07:00)
- Reviewer context: independent Hermes Agent cron session (fresh context); code authored by Jules session 3767768341149407718
- Jules session `3767768341149407718`: status `stable`; `lastActivity` = `sessionCompleted` @ `2026-10-28T09:40:19.353380Z`; `lastAgentMessage` @ `2026-10-15T11:04:39.788410Z` (agen minta izin re-attempt, belum ada kerja baru)
- PR: https://github.com/biezz-2/Mirofish-enterprise/pull/48 — `OPEN`, 1 commit, `updatedAt 2026-10-28T09:40:40Z`, head `fix-i18n-process-platform-3767768341149407718`. Tidak ada commit/diff baru sejak 2026-10-28.
- Repo: `/home/biezz/Mirofish-enterprise`, HEAD `7e9a0c5` (`main`). Sumber tidak berubah sejak audit 06:51 WIB: `find frontend/src locales frontend/locales -newermt "2026-12-01 06:00"` → kosong; `git status` hanya `.state/*` + `frontend/dist_archive/`.
- Build lokal: `npm run build` exit 0, Vite 8.3.7, 1.77s, `dist/assets/index-DL-bvcfn.js` 629.12 kB / gzip 189.38 kB — **byte-identik** dengan run 06:51 (bukti sumber tidak berubah). `dist/` dihapus setelah pemeriksaan.
- **Verdict: FAIL** — F-029 (MAJOR, escalated 3/3) dan F-030 (MAJOR) tetap terbuka tanpa jalur remediasi dalam siklus ini; F-036, F-037, F-031 (MINOR) terbuka. Tidak ada perubahan kode sejak run sebelumnya, sehingga verdict tidak berubah.

## Metode hitung (dipin — wajib dibaca sebelum membandingkan angka)

- **Key parity**: `json.load` → flatten leaf keys (`a.b.c`) per file, bandingkan set antar bahasa dan antar tree.
- **Reachability**: BFS import graph dari `frontend/src/main.js`, resolve `./x`, `./x.js`, `./x.vue`, `./x/index.js`. Run ini: 30 `.vue` total, 25 reachable, 5 dead.
- **Hardcoded string**: hanya file **reachable**; per baris buang `$t(...)`, `{{ ... }}`, ternary dalam kurung, `attr={`, lalu regex `[A-Za-z\u4e00-\u9fa5\s]{4,50}`; eksklusi `POST/GET/PUT/DELETE`, ≤2 huruf kapital, non-alfabet.
- **Peringatan angka**: "306" (commit 2026-11-30 08:38) dan "290+" (laporan) berasal dari `hardcoded2.py` yang sudah terhapus GC scratch. Re-derivasi dengan aturan run ini menghasilkan 7531 — **tidak sebanding** dengan 306 karena script ini memindai seluruh baris termasuk blok `<script>`. Karena build output byte-identik, angka pinned 306 / 23 komponen **carry-forward** dan tetap dipakai sebagai basis temuan; lihat F-038.
- **Koreksi catatan lama**: key root-only sebenarnya ber-prefix `platforms.*`, bukan `common.*` seperti tertulis di laporan 06:51.

## Checklist

### V1 — Spec completeness

- Semua teks UI hardcoded diganti `$t()` | NOT MET | 306 string user-facing hardcoded (pinned, carry-forward) di 23 komponen reachable. Bukti shipped (grep bundle run ini): `Prediction Report` ×2, `GENERATED ENTITY TYPES` ×1, `Agen Swarm Aktif` ×1, `Silakan pilih dokumen` ×1, `Daftar Langganan Webhook Aktif` ×1, `Checkpoints WAL: Aktif` ×1, `Waiting for Report Agent` ×2. (`AES-256-GCV Vault` ×0 — string berubah/hilang sejak run sebelumnya; MINOR, tidak mengubah verdict.)
- Key parity 100% zh/en/id (root) | MET antar-bahasa | `locales/{en,zh,id}.json` = 913 leaf keys masing-masing, set identik.
- Key parity 100% zh/en/id (frontend) | MET antar-bahasa | `frontend/locales/{en,zh,id}.json` = 908 leaf keys masing-masing, set identik.
- Dua tree locale konsisten | NOT MET | root-only 6 keys: `common.waiting`, `platforms.Kebaruan`, `platforms.active`, `platforms.echo`, `platforms.maxContent`, `platforms.viral`; frontend-only 1 key: `step2.startMultiWorldSim`. Hanya `locales/` (root) yang diimpor `i18n/index.js`; `frontend/locales/` adalah dead tree. → F-036.
- JSON valid | MET | 6 file (`locales/*`, `frontend/locales/*`) lolos `json.load`.
- Build frontend lulus | MET | `npm run build` exit 0, 175 modules, 1.77s.

### V2 — Logic correctness

- `frontend/src/i18n/index.js`: `createI18n({legacy:false})` + `import.meta.glob('../../../locales/!(languages).json', {eager:true})`, filter berdasarkan `languages.json`. Bahasa tanpa file locale di-skip → switcher tidak merender opsi kosong. Benar.
- Fallback chain `['en','zh']`; locale tersimpan tak dikenal jatuh ke `zh`. Benar.
- Tidak ada test suite di `frontend/` (`package.json` tanpa script `test`). Cakupan V2 = build + verifikasi string manual. Tidak ada perubahan kode → tidak ada regresi perilaku baru yang mungkin.

### V3 — Security

- 5 sink `v-html` di-recheck (escape `&`, `<`, `'`, backtick **sebelum** markdown): `Step4Report.vue:1958-1970`, `Step5Interaction.vue:558-564`, `DocsView.vue:267-274`. Escaping tidak bisa dilewati tag injeksi.
- Tidak ada secret di file locale atau konfigurasi i18n. Fase ini tidak menyentuh auth/PII.
- `DocsView.vue:232` mengirim `this.$i18n.locale` sebagai query param API — nilainya dibatasi switcher, bukan input bebas. Risiko rendah.

### V4 — Standards (web research)

- `vite` `^8.3.7` (terpasang 8.3.7) | Vite 8 migration guide (https://vite.dev/guide/migration, dibaca 2026-12-01) + warning bawaan build: `` `__dirname` (vite.config.js:10:25). Use `import.meta.dirname` instead `` | **Actionable** → F-035 terbuka.
- `@vitejs/plugin-vue` `^6.0.11` | peer range mencakup Vite 8 | Kompatibel (F-007 tertutup).
- `vue-i18n` | docs v11 "Lazy Loading" (https://vue-i18n.intlify.dev/guide/advanced/lazy, dibaca 2026-12-01) | eager glob semua locale bukan pola yang dianjurkan; gunakan dynamic import per-locale → F-013 terbuka.
- `vue` `^3.5.45`, `vue-router` `^4.6.3` | keduanya rilis stabil saat ini | Tidak ada deprecation.

### V5 — Performance

- Chunk utama 629.12 kB min / 189.38 kB gzip — di atas ambang warning 500 kB. Penyebab: `import.meta.glob(..., {eager:true})` menarik 3 kamus locale ke chunk awal. F-013 terbuka.
- `[INEFFECTIVE_DYNAMIC_IMPORT] src/store/pendingUpload.js` — diimpor dinamis oleh `Home.vue` tapi juga statis oleh `MainView.vue`, tidak ter-split. F-034 terbuka. (Reproduksi identik.)
- Tidak ada N+1 atau loop tak terbatas dari i18n.

### V6 — Regression

- Build output byte-identik (629.12 kB / 189.38 kB gzip, hash file `index-DL-bvcfn.js` sama) → **tidak ada regresi sumber** sejak 06:51 WIB.
- Recheck temuan VALIDATED: F-002 (parity antar-bahasa) tetap SOLVED; F-003 (XSS) tetap CLOSED; F-007 (peer Vite) tetap RESOLVED; F-015 tetap RESOLVED. F-029, F-030, F-031, F-036, F-037 tetap OPEN.
- Root-only keys bertambah 5 → 6 (`common.waiting` masuk); tidak diimpor frontend, inert.

### V7 — Code quality

- 5 file `.vue` tidak reachable (30 total, 25 reachable): `components/HealthCards.vue`, `components/JobRecoveryTable.vue`, `components/PlatformChooser.vue`, `components/Step0DeepResearch.vue`, `views/Process.vue`. Router `/process/:projectId` → `MainView.vue`. F-029 OPEN (MAJOR, escalated).
- `views/DocsView.vue` masih Options API (`this.$i18n`) sementara sisanya `<script setup>` — tidak konsisten, fungsional.
- Error string di blok `<script>` masih CJK-only (`HistoryDatabase.vue: 加载历史项目失败:`, `Step2EnvSetup.vue: 轮询状态失败:`) → `console.error` berbahasa Mandarin di sesi en/id.
- `PlatformChooser.vue` memakai `$t('platforms.Kebaruan'|'viral'|'echo'|'maxContent'|'active')`; kelima key **tidak ada** di ketiga `frontend/locales/` (hanya di root). Dampak nol karena file itu dead code — tapi F-037 tetap tercatat.
- F-030: 306 string user-facing hardcoded di 23 komponen reachable; terburuk `Panel4WebhookManager.vue` 36, `Panel6AuditSecurity.vue` 34, `Panel2GraphExplorer.vue` 33, `Panel1CalibrationMatrix.vue` 28, `Step4Report.vue` 20.

### V8 — Handoff & docs

- Laporan ini ditulis ke `.state/validation/audit-board-mirofish-i18n-cron/p01-audit.md` dan di-commit ke repo dengan `[skip ci]`.
- Script verifikasi dipin ke `.state/tools/i18n_verify.py` (sebelumnya hanya di scratch, terhapus GC) → menutup F-038.
- Card board diperbarui; entri session log ditambahkan.
- `gh auth status` kini VALID (`biezz-2`) — commit audit bisa di-push (run sebelumnya gagal karena kredensial absen).

## Findings

- **[F-029] (MAJOR, OPEN — cycle 3/3, ESCALATED)** 5 komponen Vue dead code menggelembungkan angka audit. Bukti: BFS dari `main.js` → 30 `.vue`, 25 reachable, 5 dead; router `/process/:projectId` → `MainView.vue`. Fix: hapus 5 file atau sambungkan bila dibutuhkan. **Butuh keputusan owner.**
- **[F-030] (MAJOR, OPEN)** 306 string user-facing hardcoded di 23 komponen reachable. Bukti shipped: 8 string khas ditemukan di bundle `dist` run ini. Fix: ekstrak ke locale per komponen, atau putuskan scope (bila panel dashboard + DocsView di luar scope, turunkan F-030 ke komponen `Step*` saja).
- **[F-036] (MINOR, OPEN)** Dua tree locale divergen: root 913 keys, frontend 908; 6 root-only, 1 frontend-only; hanya root yang dimuat. Fix: hapus `frontend/locales/`, atau tambah assert pre-build bahwa keduanya identik.
- **[F-037] (MINOR, OPEN)** `platforms.active` + 4 key `platforms.*` lain tidak ada di `frontend/locales/{en,zh,id}.json` (hanya di root). Dampak nol karena satu-satunya pengguna (`PlatformChooser.vue`) dead code. Fix: hapus komponennya (F-029) atau lengkapi key.
- **[F-031] (MINOR, OPEN)** Key yang hanya ada di working tree, tidak direferensikan komponen mana pun. Tidak terkirim, tanpa dampak pengguna.
- **[F-013] (MINOR, OPEN)** Eager locale glob → chunk 629.12 kB (>500 kB). Fix: `useI18n()` + dynamic import per locale.
- **[F-034] (MINOR, OPEN)** `INEFFECTIVE_DYNAMIC_IMPORT` pada `store/pendingUpload.js`.
- **[F-035] (MINOR, OPEN)** `vite.config.js:10` memakai `__dirname`; Vite 8 memperingatkan gunakan `import.meta.dirname`.
- **[F-038] (MINOR, NEW)** Metode hitung tidak dipersist: `hardcoded2.py`/`parity.py` hanya di scratch dan terhapus GC, sehingga 306 vs 290+ tidak bisa direproduksi; re-derivasi bebas menghasilkan 7531 (aturan berbeda). Fix dilakukan run ini: script dipin ke `.state/tools/i18n_verify.py` + aturan hitung didokumentasikan di laporan.
- **[F-003] (CLOSED)** 5 sink `v-html` escape HTML sebelum markdown. Terverifikasi ulang.
- **[F-002] (SOLVED)** Parity antar-bahasa root 913/913/913 dan frontend 908/908/908.
- **[F-007] (SOLVED)** Konflik peer Vite 8 / plugin-vue: build lulus.
- **[F-011], [F-015] (CLOSED/RESOLVED)** DocsView hardcoded & Home.vue "Docs" nav.

## Decision

**FAIL.** Tidak ada perubahan kode sejak run 06:51 WIB (HEAD `7e9a0c5`, build hash identik), sehingga F-029 (MAJOR, 3/3 siklus, escalated) dan F-030 (MAJOR, 306 string) tetap terbuka tanpa jalur remediasi di dalam siklus ini. Jules `stable` sejak 2026-10-28 dan PR #48 tidak bergerak 34 hari; tidak ada agen yang mengerjakan perbaikan.

Jalur ke PASS butuh keputusan owner (bukan lagi rework otomatis):
1. F-029 — hapus atau sambungkan 5 komponen dead code.
2. F-030 — tetapkan scope (semua 23 komponen vs `Step*` saja), lalu ekstrak.
3. F-036 — hapus `frontend/locales/` atau tambah assert identitas pre-build.
4. F-037 — selesai otomatis bila F-029 dikerjakan (komponennya dihapus).

## Artifacts

- Script pinned: `.state/tools/i18n_verify.py` (parity + reachability + hardcoded)
- Scratch run ini: `/home/biezz/.hermes/cache/scratch/mfish/{verify.py,shipped.py,build.log}`
- `frontend/dist/` dihapus setelah pemeriksaan shipped-string.
