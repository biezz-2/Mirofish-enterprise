# Validation Report — Mirofish Enterprise i18n Audit (p01) — run 2026-12-02 08:28 WIB
- Reviewer context: independent cron session (fresh context; no code written in this run). Code under audit written by Jules session 3767768341149407718.
- Jules `3767768341149407718`: status **`stable`**, lastActivity `sessionCompleted` @ `2026-10-28T09:40:19.353380Z`, lastAgentMessage @ `2026-10-15T11:04:39.788410Z` (agen meminta izin re-attempt; tidak ada kerja baru → **35 hari idle**).
- PR #48: `OPEN`, 1 commit, `updatedAt 2026-10-28T09:40:40Z`, mergeable `UNKNOWN` — tidak bergerak.
- Repo `/home/biezz/Mirofish-enterprise`: HEAD `24662d4` (audit commit 2026-12-01 11:01). `git fetch` → `HEAD..origin/main` = **0 behind / 0 ahead**. `git diff 24662d4 HEAD -- frontend/src locales frontend/locales` = **kosong**; commit terakhir yang menyentuh source: `88cb87f` (2026-11-30 08:07).
- Delta run ini: **tidak ada perubahan source, locale, maupun lock** sejak run 06:44/07:54 WIB. Audit = re-verifikasi (parity, reachability, hardcoded, dependency drift) + kebersihan storage.
- Build: **tidak dijalankan ulang** — tree identik dan `node_modules` terverifikasi lock-faithful (`vue 3.5.46`, `vue-i18n 11.4.24`, `vue-router 5.5.3`, `vite 8.4.0`, `@vitejs/plugin-vue 6.0.11`; semuanya = nilai `package-lock.json`). Bukti build terakhir tetap valid: exit 0, 186 modul, `index-*.js` 632.29 kB / 190.78 kB gzip.
- Storage: `frontend/dist/` sisa run 03:33 (352 KB) **dihapus**; 0 artefak build tersisa.

## Checklist

### V1 — Spec completeness
- Parity root `locales/{en,zh,id}.json`: **MET** — 913/913/913 leaf key, set identik.
- Parity `frontend/locales/{en,zh,id}.json`: **MET** — 908/908/908, set identik.
- JSON valid: **MET** (semua file ter-load oleh `i18n_verify.py`).
- Build lulus: **MET** (bukti run 06:44; tree tak berubah, versi terpasang = lock).
- Hasil kerja PR: **NOT MET** — PR #48 beku 35 hari, tidak menambah cakupan terkirim.

### V2 — Logic correctness
- Tidak ada perubahan logika; `legacy:false` + `useI18n()` di `LanguageSwitcher.vue`, dropdown difilter 3 locale yang punya file.
- Tidak ada test suite di `frontend/` → parity tidak dikunci test (terbuka).
- V2: **CONDITIONAL**.

### V3 — Security
- Nol kode baru; 5 sink `v-html` tetap ter-escape; locale dari `localStorage` divalidasi terhadap daftar pesan; `npm audit --omit=dev` = 0 vuln (run terakhir).
- V3: **PASS** (none).

### V4 — Standards (registry npm dicek run ini via `npm_latest.py`)
- `vue` 3.5.46 = latest 3.5.46 — current.
- `vue-i18n` 11.4.24 = latest 11.4.24 — current; eager glob masih anti-pola v11 (F-013). Ref: https://vue-i18n.intlify.dev/guide/advanced/lazy
- `vite` 8.4.0 = latest 8.4.0 — current. `__dirname` di `vite.config.js:10` masih diperingatkan; wajib `import.meta.dirname`. Ref: https://vite.dev/guide/migration
- `@vitejs/plugin-vue` 6.0.11 vs latest **6.1.0** → drift baru (minor), biarkan dependabot (F-039).
- `vue-router` 5.5.3 vs latest **5.6.0** → drift lama (F-039).
- V4: **CONDITIONAL** — 2 paket di belakang, keduanya patch/minor.

### V5 — Performance
- Chunk utama 632.29 kB / 190.78 kB gzip (>500 kB) — akar: `import.meta.glob(..., {eager:true})` memuat 3 kamus saat startup (F-013). Tidak berubah.
- `INEFFECTIVE_DYNAMIC_IMPORT` `store/pendingUpload.js` (F-034).
- V5: **FAIL** (stabil, tidak memburuk).

### V6 — Regression
- Pembanding run 07:54: parity 913/913/913 & 908/908/908, reachable 25/30, hardcoded 343 di 23 file, CJK 0 — **identik**.
- Nol commit baru → tidak ada regresi; F-042 (build lock-faithful) tetap tertutup, `node_modules` = lock.
- V6: **PASS**.

### V7 — Code quality
- 5 komponen dead code tetap: `views/Process.vue`, `components/{PlatformChooser,HealthCards,Step0DeepResearch,JobRecoveryTable}.vue` (F-029, escalated 3/3).
- 343 string user-facing hardcoded di 23 komponen reachable (F-030) — 0 CJK, seluruhnya Inggris; teratas: `Panel4WebhookManager.vue` 40, `Panel1CalibrationMatrix.vue` 37, `Panel6AuditSecurity.vue` 37, `Panel2GraphExplorer.vue` 34.
- `frontend/locales/` dead tree (908 key duplikat, nol importer) — F-036.
- `DocsView.vue` masih Options API; `languages.json` 8 bahasa vs 3 file (F-012); 464/913 key tak ter-referensi regex statis (F-043).
- V7: **FAIL**.

### V8 — Handoff & docs
- Laporan run 07:54 diarsipkan ke `p01-audit-2026-12-02-0754.md`; laporan ini di `p01-audit.md`.
- Board `audit-board-mirofish-i18n-cron` diperbarui (card 19, 02, 22) di kedua tree (`.state/board/` 22 kartu, `.state/boards/` 25 kartu).
- `.state/session-log.md` di-append; commit + push dengan `[skip ci]`.
- V8: **CONDITIONAL** — menunggu keputusan owner atas F-029/F-030/PR #48.

## Findings
- **[F-029] (MAJOR, OPEN — escalated 3/3)** 5 komponen dead code; perlu keputusan owner: hapus atau sambungkan.
- **[F-030] (MAJOR, OPEN)** 343 string hardcoded di 23 komponen reachable; perlu penetapan scope dari owner.
- **[F-031] (MINOR, OPEN)** Refactor `platforms.*` hanya di commit lokal, tidak di PR #48.
- **[F-035] (MINOR, OPEN)** `__dirname` di `vite.config.js:10`.
- **[F-036] (MINOR, OPEN)** `frontend/locales/` dead tree.
- **[F-013] (MINOR, OPEN)** Eager locale glob → 632 kB chunk.
- **[F-034] (MINOR, OPEN)** `INEFFECTIVE_DYNAMIC_IMPORT` `store/pendingUpload.js`.
- **[F-043] (MINOR, stabil)** 464/913 key tak ter-referensi regex statis.
- **[F-039] (MINOR, OPEN — drift naik)** `vue-router 5.5.3→5.6.0`, `@vitejs/plugin-vue 6.0.11→6.1.0`. Serahkan dependabot.

## Decision
**FAIL** (tidak berubah dari run 06:44). Tidak ada commit source sejak 2026-11-30; Jules idle 35 hari; PR #48 beku. Perubahan run ini: drift paket (`@vitejs/plugin-vue` 6.1.0) dan pembersihan `dist/` sisa 352 KB.

Syarat PASS tetap butuh keputusan owner:
1. F-029 — hapus 5 komponen dead code.
2. F-030 — tetapkan scope 23 komponen, ekstrak bertahap.
3. F-036 — hapus `frontend/locales/`.
4. F-031 — tutup PR #48, kerjakan di branch baru.
5. F-035/F-039 — `import.meta.dirname`; biarkan dependabot.

**Kepatuhan server lokal & storage:** audit/test/build lokal di `/home/biezz`, tanpa GitHub Actions; commit `[skip ci]`; artefak build dihapus (`dist/` tidak tersisa).

## Artifacts
- Script pinned: `.state/tools/{i18n_verify.py,i18n_strings.py,i18n_keyusage.py,i18n_shipped.py,npm_latest.py}`.
- Aturan hitung hardcoded (pinned): hanya blok `<template>`, BFS dari `src/main.js`, teks ≥2 huruf setelah `{{ }}`/`$t()` dibuang, atribut `placeholder|title|label|alt|aria-label`, komentar/`<style>` dikecualikan.
