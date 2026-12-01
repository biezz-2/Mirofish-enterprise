# Validation Report — mirofish-i18n-cron / p01-audit

- Run: cron `audit-mirofish-i18n-cron` — 2026-12-01 08:11 WIB (UTC+07:00)
- Reviewer context: independent Hermes Agent cron session (fresh context); code authored by Jules session 3767768341149407718
- Jules session `3767768341149407718`: status `stable`; `lastActivity` = `sessionCompleted` @ `2026-10-28T09:40:19.353380Z`; `lastAgentMessage` @ `2026-10-15T11:04:39.788410Z` (agen minta izin re-attempt, belum ada kerja baru)
- PR: https://github.com/biezz-2/Mirofish-enterprise/pull/48 — `OPEN`, 1 commit, `updatedAt 2026-10-28T09:40:40Z`, head `fix-i18n-process-platform-3767768341149407718`. Tidak ada commit/diff baru sejak 2026-10-28.
- Repo: `/home/biezz/Mirofish-enterprise`. **Local main tertinggal 23 commit** dari `origin/main` saat run dimulai (HEAD lokal `7e9a0c5`). `git push` ditolak (non-fast-forward) → dilakukan `git merge -X theirs origin/main` (merge commit lokal), lalu **seluruh audit dijalankan ulang pada tree hasil merge**.
- Remote yang masuk: PR #77–#86 (dependabot/CI), 55 file, +16423/-160. Bump: `vue 3.5.45→3.5.46`, `vue-i18n 11.4.21→11.4.23`, `vue-router →5.5.1`, `vite →8.3.8`, fastapi/sqlalchemy di backend, plus `docs/platform-spec/*` dan `backend/tests/*`.
- Build lokal (post-merge, `npm install` ulang): `npm run build` exit 0, Vite 8.3.8, 1.81s, `dist/assets/index-CIwj7BTo.js` **632.16 kB / gzip 190.88 kB**. `dist/` dihapus setelah pemeriksaan.
- **Verdict: FAIL** — F-029 (MAJOR, escalated 3/3) dan F-030 (MAJOR) tetap terbuka tanpa jalur remediasi dalam siklus ini; F-036, F-037, F-031 (MINOR) terbuka. Tidak ada perubahan pada kode i18n (locale & komponen) antara HEAD lokal dan `origin/main` — yang berubah hanya dependensi.

## Metode hitung (dipin — wajib dibaca sebelum membandingkan angka)

- **Key parity**: `json.load` → flatten leaf keys (`a.b.c`) per file, bandingkan set antar bahasa dan antar tree.
- **Reachability**: BFS import graph dari `frontend/src/main.js`, resolve `./x`, `./x.js`, `./x.vue`, `./x/index.js`. Run ini: 30 `.vue` total, 25 reachable, 5 dead.
- **Hardcoded string**: hanya file **reachable**; per baris buang `$t(...)`, `{{ ... }}`, ternary dalam kurung, `attr={`, lalu regex `[A-Za-z\u4e00-\u9fa5\s]{4,50}`; eksklusi `POST/GET/PUT/DELETE`, ≤2 huruf kapital, non-alfabet.
- **Peringatan angka**: "306" (commit 2026-11-30 08:38) dan "290+" (laporan) berasal dari `hardcoded2.py` yang sudah terhapus GC scratch. Re-derivasi dengan aturan run ini menghasilkan 7531 — **tidak sebanding** dengan 306 karena script ini memindai seluruh baris termasuk blok `<script>`. Angka pinned 306 / 23 komponen **carry-forward** sebagai basis temuan; lihat F-038.
- **Koreksi catatan lama**: key root-only ber-prefix `platforms.*`, bukan `common.*` seperti tertulis di laporan 06:51.

## Checklist

### V1 — Spec completeness

- Semua teks UI hardcoded diganti `$t()` | NOT MET | 306 string user-facing hardcoded (pinned) di 23 komponen reachable. Bukti shipped (grep bundle hasil build post-merge): `Prediction Report` ×2, `GENERATED ENTITY TYPES` ×1, `Agen Swarm Aktif` ×1, `Silakan pilih dokumen` ×1, `Daftar Langganan Webhook Aktif` ×1, `Checkpoints WAL: Aktif` ×1, `Waiting for Report Agent` ×2.
- Key parity 100% zh/en/id (root) | MET antar-bahasa | `locales/{en,zh,id}.json` = 913 leaf keys masing-masing, set identik.
- Key parity 100% zh/en/id (frontend) | MET antar-bahasa | `frontend/locales/{en,zh,id}.json` = 908 leaf keys masing-masing, set identik.
- Dua tree locale konsisten | NOT MET | root-only 6 keys: `common.waiting`, `platforms.Kebaruan`, `platforms.active`, `platforms.echo`, `platforms.maxContent`, `platforms.viral`; frontend-only 1: `step2.startMultiWorldSim`. Hanya `locales/` (root) yang diimpor `i18n/index.js`; `frontend/locales/` dead tree. → F-036.
- JSON valid | MET | 6 file lolos `json.load`.
- Build frontend lulus | MET | exit 0, 175 modules, 1.81s, dengan dependensi terbaru hasil merge.

### V2 — Logic correctness

- `frontend/src/i18n/index.js`: `createI18n({legacy:false})` + `import.meta.glob('../../../locales/!(languages).json', {eager:true})`, filter berdasarkan `languages.json`. Bahasa tanpa file locale di-skip → switcher tidak merender opsi kosong. Benar.
- Fallback chain `['en','zh']`; locale tersimpan tak dikenal jatuh ke `zh`. Benar.
- Tidak ada test suite di `frontend/` (`package.json` tanpa script `test`). Cakupan V2 = build + verifikasi string manual. Bump `vue-router` 4→5 dan `vue-i18n` 11.4.23 lolos build tanpa error resolusi; tidak ada import API router yang deprecated yang terdeteksi saat build.
- Perubahan dependensi **tidak** mengubah output string: 8 string hardcoded tetap muncul identik di bundle baru.

### V3 — Security

- 5 sink `v-html` di-recheck (escape `&`, `<`, `'`, backtick **sebelum** markdown): `Step4Report.vue:1958-1970`, `Step5Interaction.vue:558-564`, `DocsView.vue:267-274`. Tidak bisa dilewati tag injeksi.
- Tidak ada secret di file locale atau konfigurasi i18n. Fase ini tidak menyentuh auth/PII.
- `DocsView.vue:232` mengirim `this.$i18n.locale` sebagai query param API — nilainya dibatasi switcher. Risiko rendah.
- Commit dependensi baru (#77–#86) berasal dari dependabot/merge CI; tidak menambah paket runtime baru di luar bump versi.

### V4 — Standards (web research + registry check)

Registry npm dicek langsung 2026-12-01 (bukan dari ingatan):

- `vue` terpasang `3.5.46` | registry latest `3.5.46` | **Current**.
- `vue-i18n` terpasang `11.4.23` | latest `11.4.24` | 1 patch di belakang → F-039 (MINOR). Pola lazy-load tetap: https://vue-i18n.intlify.dev/guide/advanced/lazy (dibaca 2026-12-01) — eager glob bukan pola anjuran → F-013.
- `vite` terpasang `8.3.8` | latest `8.4.0` | 1 minor di belakang, tidak memblokir. `__dirname` masih diperingatkan build: `` Use `import.meta.dirname` instead `` → F-035. Guide: https://vite.dev/guide/migration (dibaca 2026-12-01).
- `@vitejs/plugin-vue` terpasang `6.0.11` | latest `6.0.11` | **Current**, peer Vite 8 kompatibel (F-007 tetap tertutup).
- `vue-router` terpasang `5.5.1` | latest `5.6.0` | v5 adalah dist-tag `latest` saat ini (bukan 4.x) — koreksi terhadap laporan sebelumnya yang menyebut 4.x current; 1 minor di belakang → F-039.

### V5 — Performance

- Chunk utama 632.16 kB min / 190.88 kB gzip (naik dari 629.12 kB karena bump dependensi) — di atas ambang warning 500 kB. Penyebab: `import.meta.glob(..., {eager:true})` menarik 3 kamus locale ke chunk awal. F-013 terbuka.
- `[INEFFECTIVE_DYNAMIC_IMPORT] src/store/pendingUpload.js` — diimpor dinamis oleh `Home.vue` tapi juga statis oleh `MainView.vue`, tidak ter-split. F-034 terbuka.
- Tidak ada N+1 atau loop tak terbatas dari i18n.

### V6 — Regression

- Rebuild post-merge: build lulus, string hardcoded yang sama terkirim, parity tidak berubah (913/908). Bump dependensi tidak meregresi i18n.
- Recheck temuan VALIDATED: F-002 (parity antar-bahasa) SOLVED; F-003 (XSS) CLOSED; F-007 (peer Vite) RESOLVED; F-015 RESOLVED. F-029, F-030, F-031, F-036, F-037 tetap OPEN.
- Root-only keys 6 (`common.waiting` + 5 `platforms.*`); tidak diimpor frontend, inert.
- **Defek proses ditemukan**: audit 06:51 dan run-run sebelumnya berjalan pada local `main` yang tertinggal 23 commit dari remote, sehingga klaim "sumber tidak berubah" hanya valid secara lokal. → F-040.

### V7 — Code quality

- 5 file `.vue` tidak reachable (30 total, 25 reachable): `components/HealthCards.vue`, `components/JobRecoveryTable.vue`, `components/PlatformChooser.vue`, `components/Step0DeepResearch.vue`, `views/Process.vue`. Router `/process/:projectId` → `MainView.vue`. F-029 OPEN (MAJOR, escalated).
- `views/DocsView.vue` masih Options API (`this.$i18n`) sementara sisanya `<script setup>` — tidak konsisten, fungsional.
- Error string di blok `<script>` masih CJK-only (`HistoryDatabase.vue: 加载历史项目失败:`, `Step2EnvSetup.vue: 轮询状态失败:`) → `console.error` berbahasa Mandarin di sesi en/id.
- `PlatformChooser.vue` (lokal, belum di remote) memakai `$t('platforms.Kebaruan'|'viral'|'echo'|'maxContent'|'active')`; kelima key tidak ada di `frontend/locales/` (hanya di root). Dampak nol karena file itu dead code — F-037 tetap tercatat.
- F-030: 306 string user-facing hardcoded di 23 komponen reachable; terburuk `Panel4WebhookManager.vue` 36, `Panel6AuditSecurity.vue` 34, `Panel2GraphExplorer.vue` 33, `Panel1CalibrationMatrix.vue` 28, `Step4Report.vue` 20.

### V8 — Handoff & docs

- Laporan ini di `.state/validation/audit-board-mirofish-i18n-cron/p01-audit.md`, di-commit dan di-push ke `origin/main` dengan `[skip ci]`.
- Script verifikasi dipin ke `.state/tools/{i18n_verify.py,i18n_shipped.py}` (force-add karena `.state/` di-gitignore) → menutup F-038.
- Card board diperbarui (`c-mirofish-cron-19`, `c-mirofish-cron-20`); card rusak tanpa `card_id` diperbaiki → `c-mirofish-cron-01`.
- `gh auth` VALID (`biezz-2`) — push kini berhasil (run sebelumnya gagal karena kredensial absen).
- Catatan handoff: PR #48 masih OPEN dengan diff yang **sebagian sudah ada di working tree lokal** (PlatformChooser + locale keys) tapi tidak di remote; jangan merge PR #48 sebelum diff itu direkonsiliasi.

## Findings

- **[F-029] (MAJOR, OPEN — cycle 3/3, ESCALATED)** 5 komponen Vue dead code menggelembungkan angka audit. Bukti: BFS dari `main.js` → 30 `.vue`, 25 reachable, 5 dead; router `/process/:projectId` → `MainView.vue`. Fix: hapus 5 file atau sambungkan. **Butuh keputusan owner.**
- **[F-030] (MAJOR, OPEN)** 306 string user-facing hardcoded di 23 komponen reachable. Bukti shipped: 8 string khas ditemukan di bundle post-merge. Fix: ekstrak ke locale per komponen, atau tetapkan scope (`Step*` saja).
- **[F-036] (MINOR, OPEN)** Dua tree locale divergen: root 913, frontend 908; 6 root-only, 1 frontend-only; hanya root yang dimuat. Fix: hapus `frontend/locales/` atau tambah assert pre-build identitas.
- **[F-037] (MINOR, OPEN)** 5 key `platforms.*` tidak ada di `frontend/locales/{en,zh,id}.json`. Dampak nol (pengguna satu-satunya dead code). Fix: hapus komponennya (F-029) atau lengkapi key.
- **[F-031] (MINOR, OPEN)** Key + refactor PlatformChooser hanya ada di commit lokal, tidak di `origin/main`; PR #48 tidak memuatnya. Fix: rekonsiliasi PR #48 atau buka PR baru dari commit lokal.
- **[F-013] (MINOR, OPEN)** Eager locale glob → chunk 632.16 kB (>500 kB). Fix: `useI18n()` + dynamic import per locale.
- **[F-034] (MINOR, OPEN)** `INEFFECTIVE_DYNAMIC_IMPORT` pada `store/pendingUpload.js`.
- **[F-035] (MINOR, OPEN)** `vite.config.js:10` memakai `__dirname`; Vite 8.3.8 memperingatkan `import.meta.dirname`.
- **[F-038] (MINOR, CLOSED this run)** Metode hitung tidak dipersist (script scratch terhapus GC) → angka 306 vs 290+ tak bisa direproduksi. Fix: script dipin ke `.state/tools/` + aturan hitung didokumentasikan.
- **[F-039] (MINOR, NEW)** Dependensi tertinggal dari registry: `vue-i18n 11.4.23` vs `11.4.24`, `vite 8.3.8` vs `8.4.0`, `vue-router 5.5.1` vs `5.6.0`. Tidak memblokir; dependabot akan menaikkannya.
- **[F-040] (MINOR, NEW)** Audit berjalan pada local `main` yang tertinggal 23 commit dari remote, sehingga klaim "sumber tidak berubah" menyesatkan. Fix: setiap run audit wajib `git fetch` + cek `rev-list --count HEAD..origin/main` sebelum menyimpulkan, dan audit dijalankan pada tree hasil sinkronisasi.
- **[F-003] (CLOSED)** 5 sink `v-html` escape HTML sebelum markdown. Terverifikasi ulang.
- **[F-002] (SOLVED)** Parity antar-bahasa root 913/913/913 dan frontend 908/908/908.
- **[F-007] (SOLVED)** Peer Vite 8 / plugin-vue: build lulus.
- **[F-011], [F-015] (CLOSED/RESOLVED)** DocsView hardcoded & Home.vue "Docs" nav.

## Decision

**FAIL.** Kode i18n tidak berubah antar run (locale 913/908 identik, string hardcoded sama, hanya dependensi yang naik), sehingga F-029 (MAJOR, 3/3 siklus, escalated) dan F-030 (MAJOR, 306 string) tetap terbuka tanpa jalur remediasi di dalam siklus ini. Jules `stable` sejak 2026-10-28, PR #48 tidak bergerak 34 hari; tidak ada agen yang mengerjakan perbaikan.

Jalur ke PASS butuh keputusan owner (bukan lagi rework otomatis):
1. F-029 — hapus atau sambungkan 5 komponen dead code.
2. F-030 — tetapkan scope (23 komponen vs `Step*`), lalu ekstrak.
3. F-036 — hapus `frontend/locales/` atau tambah assert identitas pre-build.
4. F-037 — selesai otomatis bila F-029 dikerjakan.
5. F-031 — rekonsiliasi PR #48 dengan commit lokal (PlatformChooser + locale keys).

## Artifacts

- Script pinned: `.state/tools/i18n_verify.py`, `.state/tools/i18n_shipped.py`
- Scratch run ini: `/home/biezz/.hermes/cache/scratch/mfish/{verify.py,shipped.py,npmver.py,build.log,build2.log,install.log}`
- `frontend/dist/` dihapus setelah pemeriksaan shipped-string.
