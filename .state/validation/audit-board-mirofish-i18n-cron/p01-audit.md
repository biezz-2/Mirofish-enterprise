# Validation Report — mirofish-i18n-cron / p01-audit

- Run: cron `audit-mirofish-i18n-cron` — 2026-11-30 08:03 WIB (UTC+07:00)
- Reviewer context: independent subagent — partial (fresh cron session, not the code author; Jules authored the code)
- Jules session: `3767768341149407718` — status `stable`, lastActivity `sessionCompleted` @ `2026-10-28T09:40:19Z`
- PR: https://github.com/biezz-2/Mirofish-enterprise/pull/48 (OPEN since 2026-10-28)
- Repo HEAD: `496d79f` (branch `main`), working tree dirty (4 locale keys + state files uncommitted)
- **Verdict: CONDITIONAL**

## Counting rules (pinned — do not compare with earlier runs without this rule)

Earlier reports in this board cited 905 / 908 / 910 / 911 / 937 / 939 keys and 37 hardcoded strings. Those numbers drifted because the method changed between runs, not because the repo changed. This run pins both methods:

1. **Key parity**: `json.load` on `locales/{en,zh,id}.json`, recursive walk collecting every non-dict leaf as a dot-path, arrays expanded as `[i]`. Count = size of that set.
2. **Hardcoded strings**: import-graph reachability from `frontend/src/main.js` first (a `.vue` file not reachable is excluded entirely); then for reachable files only — template text nodes plus unbound `placeholder|title|label|alt|aria-label` attributes, excluding `$t(`, `{{ }}`, `POST/GET/PUT/DELETE` API paths, ≤2 uppercase letters, ternary fragments, punctuation-only; plus `<script>` string literals containing CJK.
3. **Shipped check**: grep the minified bundle for a sampled string to confirm it actually reaches the user.

## Checklist

### V1 — Spec completeness

| Acceptance criterion | Status | Evidence |
|---|---|---|
| All hardcoded UI text replaced with `$t()` | **NOT MET** | 290 hardcoded strings in 23 reachable components (rule above) |
| Key parity 100% across zh/en/id | **MET** | `locales/*.json` = 912/912/912 leaves, zero set difference |
| JSON validity of 3 locale files | **MET** | `json.load` succeeded on all three |
| Frontend build passes | **MET** | `npm run build` exit 0 |
| PR opened | **MET** | PR #48 |

### V2 — Logic correctness

- `frontend/src/i18n/index.js`: `createI18n({legacy:false})`, `import.meta.glob('../../../locales/!(languages).json', {eager:true})` — loads **repo-root** `locales/`, filtered by keys present in `languages.json`. Unsupported languages are skipped, so the switcher never renders an empty option. Correct.
- Locale fallback chain `['en','zh']`; unknown saved locale falls back to `zh`. Correct.
- `npm run build` exit 0, 175 modules, 11.48s. No test suite exists in `frontend/` (no `test` script in `package.json`) — V2 behavioral coverage is limited to build + manual string verification.
- Edge cases not covered by any automated test: missing-key fallback at runtime, locale switch persistence. No regression detected in build output size (629.12 kB, identical to previous run → source unchanged).

### V3 — Security

- All 5 `v-html` sinks re-checked this run; each escapes raw HTML **before** markdown formatting, so the escaping is not bypassable by injected tags:
  - `components/Step4Report.vue:1958-1970` — `&`,`<`,`>`,`"`,`'` escaped first, then markdown rules applied.
  - `components/Step5Interaction.vue:558-564` — same pattern.
  - `views/DocsView.vue:267-274` — same pattern.
- No secrets in locale files or i18n config. No auth/PII surface touched by this phase.
- `views/DocsView.vue:232` reads `this.$i18n.locale` into an API query param — value is constrained by the locale switcher, not user free text. Low risk.
- **F-003 remains CLOSED.**

### V4 — Standards (web research)

| Dependency | Declared | Doc checked | Verdict |
|---|---|---|---|
| `vite` | `^8.3.7` (built 8.3.7) | Vite 8 migration guide — `configLoader:'native'` becomes default in a future major; `__dirname` unsupported under it | **Actionable** → F-035 |
| `@vitejs/plugin-vue` | `^6.0.11` | peer range covers Vite 8 | **Compatible** (F-007 closed) |
| `vue-i18n` | `^11.3.0` | v11 docs — `legacy:false` + Composition API is the current recommended mode; `useI18n()` preferred over a global singleton | **Current**, but eager glob of all 3 locales is not the recommended lazy pattern → F-013 |
| `vue` | `^3.5.45` | Vue 3.5 current stable | **Current** |
| `vue-router` | `^4.6.3` | Vue Router 4 current | **Current** |

Links: https://vite.dev/guide/migration · https://vue-i18n.intlify.dev/guide/advanced/composition · https://vuejs.org/guide/

### V5 — Performance

- Bundle 629.12 kB minified / 189.38 kB gzip — over Vite's 500 kB warning threshold. Cause: `import.meta.glob(..., {eager:true})` pulls all 3 locale dictionaries into the initial chunk. F-013 open.
- `[INEFFECTIVE_DYNAMIC_IMPORT] src/store/pendingUpload.js` — dynamically imported by `Home.vue` but statically imported by `MainView.vue`, so the dynamic import does not split. F-034 open.
- No N+1 or unbounded loops introduced by i18n.

### V6 — Regression

- Build output byte-identical to the 2026-11-30 06:51 run (629.12 kB / 189.38 kB gzip) → no source regression since last audit.
- Previously VALIDATED findings re-checked: F-002 (parity) still solved; F-003 (XSS) still closed; F-007 (Vite peer) still resolved; F-032 (`${platforms.*}` literal) exists only in `PlatformChooser.vue`, which is dead code, so not shipped either way.
- **New regression risk found**: `frontend/locales/` (907 keys ×3) is a **dead copy** — `i18n/index.js` globs `../../../locales`, i.e. the repo root. Two divergent locale trees exist; an edit to `frontend/locales/` silently does nothing. → F-036.

### V7 — Code quality

- 5 unreachable `.vue` files (30 total, 25 reachable): `components/HealthCards.vue`, `components/JobRecoveryTable.vue`, `components/PlatformChooser.vue`, `components/Step0DeepResearch.vue`, `views/Process.vue`. F-029 open.
- `views/DocsView.vue` is still an Options-API component (`this.$i18n`) while the rest of the app is `<script setup>` — inconsistent but functional.
- Error strings in `<script>` blocks remain CJK-only (e.g. `HistoryDatabase.vue: 加载历史项目失败:`, `Step2EnvSetup.vue: 轮询状态失败:`), so a `console.error` in an English or Indonesian session shows Chinese.

### V8 — Handoff & docs

- This report written to `.state/validation/audit-board-mirofish-i18n-cron/p01-audit.md` (live) and archived timestamped in the repo.
- Board card `c-mirofish-cron-19` updated to `IN_VALIDATION` with the new findings.
- **Uncommitted work from prior runs**: `locales/{en,zh,id}.json` carry 4 new keys (`common.waiting`, `step2.multiPlatformConfig`, `step2.multiPlatformConfigDesc`, `step2.startMultiWorldSim`) that exist only in the working tree. GitHub credentials are absent, so they cannot be pushed. They are also **not referenced by any component**, so they are inert.

## Findings

- **[F-029] (MAJOR, OPEN — cycle 3/3)** 5 dead Vue components inflate every prior audit's numbers. Evidence: import-graph walk from `frontend/src/main.js` → 30 `.vue` files, 25 reachable, 5 unreachable; router `/process/:projectId` resolves to `MainView.vue`. Fix: delete the 5 files, or wire them in if genuinely needed.
- **[F-030] (MAJOR, OPEN — cycle 3/3, scope expanded)** 290 hardcoded user-facing strings in 23 reachable components, 31 of them CJK. Prior reports said "37" because the scan covered only `Step*` and `Panel1/3/7`; the full reachability-pinned scan adds all 8 dashboard panels, `DocsView.vue` (18, incl. `Silakan pilih dokumen dari menu sebelah kiri.`), and `DashboardView.vue` (11). Worst offenders: `Panel4WebhookManager.vue` 36, `Panel6AuditSecurity.vue` 34, `Panel2GraphExplorer.vue` 33, `Panel1CalibrationMatrix.vue` 28, `Step4Report.vue` 20. Shipped check: `Prediction Report` ×2, `Waiting for agent actions` ×1, `GENERATED ENTITY TYPES` ×1, `AES-256-GCM Vault` ×1, `Agen Swarm Aktif` ×1, `Waiting for Report Agent` ×2 — all present in `dist/assets/index-DL-bvcfn.js`.
- **[F-036] (MINOR, NEW)** Duplicate divergent locale trees. `frontend/locales/` = 907 keys ×3, root `locales/` = 912 keys ×3; only root is imported. Fix: delete `frontend/locales/`, or add a pre-build assert that the two are identical.
- **[F-031] (MINOR, OPEN)** 4 keys exist only in the uncommitted working tree and are referenced by no component. Not shipped, no user impact yet.
- **[F-008] (MINOR, OPEN, downgraded)** `languages.json` lists 8 languages, 3 have dictionaries. Harmless to the UI (`i18n/index.js` filters by file presence, so no empty option appears) but `llmInstruction` is defined for 5 languages with no UI strings.
- **[F-013] (MINOR, OPEN)** Eager locale glob → 629.12 kB chunk (>500 kB warning). Fix: `useI18n()` + dynamic per-locale import.
- **[F-034] (MINOR, OPEN)** `INEFFECTIVE_DYNAMIC_IMPORT` on `store/pendingUpload.js`.
- **[F-035] (MINOR, NEW)** `vite.config.js:10` uses `__dirname`; Vite warns it is unsupported under `configLoader:'native'`, planned default. Fix: `import.meta.dirname`.
- **[F-003] (CLOSED)** All 5 `v-html` sinks escape HTML before markdown rendering. Verified `Step4Report.vue:1964-1970`, `Step5Interaction.vue:563`, `DocsView.vue:273`.

## Decision

**CONDITIONAL — escalated.** F-029 and F-030 have now been carried through 3 rework cycles with no remediation; per the skill's unbounded-rework rule this is the cap, so both are escalated to the owner rather than ticketed a fourth time. Escalation note appended to `.state/memory/decisions.md`.

Blocking question for the owner: **the 5 dead components and the dashboard panels are not part of the original PR #48 scope.** Decide whether i18n coverage of the 8 dashboard panels + `DocsView` is in scope. If it is, F-030 needs a new Jules session — the current one is `stable` and its last message says it gave up after repeated syntax-breaking attempts. If it is not, scope F-030 down to the `Step*` components, delete the 5 dead files (F-029), and the phase can reach PASS on the next run.

Passing on the next run requires: F-029 resolved (delete or wire), F-030 scope decided and remediated, F-036 resolved (delete `frontend/locales/`).

## Artifacts

- Scripts: `/home/biezz/.hermes/cache/scratch/mfish/{audit.py,parity.py,hardcoded2.py}`
- Raw data: `/home/biezz/.hermes/cache/scratch/mfish/{reach.json,hardcoded2.json,build.log}`
- `frontend/dist/` removed after the shipped-string check.
