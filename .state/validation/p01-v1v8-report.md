# Validation Report — mirofish-enterprise / i18n audit p01 (V1–V8)

- Project: mirofish-enterprise
- Phase: p01 (i18n audit & validation)
- Board: phase-board-mirofish-i18n-cron-p01 (`.state/boards/phase-board-mirofish-i18n-cron-p01.json`), card `c-phase-board-mirofish-i18n-cron-p01-01`, status REWORK, severity MAJOR
- Reviewer context: independent fresh session (no code written by reviewer in this session) — yes
- Verdict: **FAIL**
- Date: 2026-12-17 (WIB)
- Constraint honored: all checks local (no web/GitHub Actions; V4 based on pinned local versions + observed build output)

## Checklist results

- **V1 Spec completeness — PARTIAL**
  - Key parity MET: 925/925/925 leaf keys zh/en/id; root == frontend byte-identical; `languages.json` 3 locales valid. Evidence: `python3 compare_locales.py` (ran clean).
  - Zero-hardcoded-user-visible criterion NOT MET: 217 hardcoded lines across 12 Vue files. Evidence: `python3 scan_hardcoded.py`. User-visible template strings in `views/Process.vue` (stat labels/buttons incl. `退出全屏`, `图谱可视化...`). Wrong-language value `zh.json:96` `generatedRelationTypes` = `"Jenis Relasi yang Dihasilkan"` (Indonesian) rendered in zh build via `frontend/src/components/Step1GraphBuild.vue:92` (`{{ $t('step1.generatedRelationTypes') }}`).
- **V2 Logic correctness — MET**
  - All 6 locale files parse as valid JSON (loaded by compare_locales.py). Frontend build `npm run build` exit 0 (2.28s; run locally by this session). Complete parity ⇒ no missing-key runtime gaps in scope.
- **V3 Security — PARTIAL**
  - No secrets, authn/authz, injection, SSRF, unsafe deserialization, or permission changes in i18n scope.
  - Residual risk: 5 `v-html` sinks with home-rolled regex escaping (`renderMarkdown`, `Step4Report.vue:1958`) instead of a maintained sanitizer (e.g. DOMPurify): `Step4Report.vue:51`, `Step5Interaction.vue:51/273/403`, `DocsView.vue:176`.
- **V4 Standards — PARTIAL** (local check only; live web research waived per "all checks local")
  - Pinned per `frontend/package.json`: vue ^3.5.47, vue-i18n ^11.4.27, vue-router ^5.6.1, vite ^8.4.2, @vitejs/plugin-vue ^6.1.1. Build ran vite v8.4.2.
  - Build warning: `__dirname` `vite.config.js:10:25` unsupported by future `configLoader: 'native'`; use `import.meta.dirname`. No official-doc re-verification performed (owner constraint).
- **V5 Performance — PARTIAL**
  - Build OK. Chunk `dist/assets/index-BobdG3ji.js` 774.69 kB > 500 kB warning. `INEFFECTIVE_DYNAMIC_IMPORT`: `src/store/pendingUpload.js` dynamically imported by `Home.vue` and statically by `MainView.vue`.
- **V6 Regression — NOT MET**
  - No previously VALIDATED i18n implementation diff/PR to regress against (PR #48 open, conflicting/dirty; Jules idle ~49 days). Nothing merged ⇒ nothing regressed; baseline only.
- **V7 Code quality — PARTIAL**
  - Dead code: 5 unreachable components (zero source imports): `views/Process.vue`, `PlatformChooser.vue`, `HealthCards.vue`, `Step0DeepResearch.vue`, `JobRecoveryTable.vue` (the `Process` router route actually loads `MainView.vue`). `scan_hardcoded.py` signal includes comments/console (noise). `__dirname` ESM incompat in `vite.config.js`.
- **V8 Handoff & docs — PARTIAL**
  - Report/registry/board persisted under `.state/`; board ACTIVE, card REWORK. No verifiable PR/diff handoff; no CI guard (parity / hardcoded-string assert); commits carry `[skip ci]`.

## Findings

| ID | Severity | Description | Evidence / file_ref | Suggested fix |
|----|----------|-------------|---------------------|---------------|
| F-029 | MAJOR | 5 dead/unreachable components carry unaudited i18n strings and bloat bundle | zero source imports; board card c-...-01 notes | Owner decision: delete or audit+localize; max 3 rework cycles reached → escalate |
| F-030 | MAJOR | Hardcoded user-visible strings not localized; zh.json:96 Indonesian value shipped in Mandarin locale | scan_hardcoded.py (217 lines/12 files); `zh.json:96`; `Step1GraphBuild.vue:92` | Replace with `$t()`; correct `zh.json:96`; add pre-build parity/hardcoded-string assert |
| F-013 | MINOR | Bundle chunk 774.69 kB > 500 kB | local `npm run build` output | Code-split or raise `build.chunkSizeWarningLimit`; non-blocker for i18n |
| F-031 | MINOR | 4 working-tree key divergence (carried) | board notes | Reconcile root/frontend keys |
| F-033 | MINOR | `__dirname` in `vite.config.js:10` incompatible with Vite native config loader | build warning `vite.config.js:10:25` | Use `import.meta.dirname` |
| F-034 | MINOR | 5 `v-html` sinks use home-rolled regex sanitizer, not DOMPurify | `renderMarkdown` `Step4Report.vue:1958`; v-html ×5 | Adopt DOMPurify or lock content to trusted source |

## Decision

**FAIL** — open MAJOR findings F-029 and F-030 prevent PASS/CONDITIONAL (§5.3: PASS requires no open BLOCKER/MAJOR; CONDITIONAL allows only MINOR).

- Phase p01 card stays `REWORK`; do **not** transition to `VALIDATED`; do **not** start dependent phases.
- Max rework cycles (3/3) reached for F-029/F-030 → escalate to owner per §5.4/§7.5 with options: (a) delete the 5 dead components, (b) scope F-030 to Step* components + fix `zh.json:96`, (c) remove duplicate `frontend/locales/` or add pre-build identity assert, (d) add `platforms.active` to locales.
- Re-run V1–V8 after owner decision before any `VALIDATED` transition.
