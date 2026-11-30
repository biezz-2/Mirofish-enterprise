# Validation Report — mirofish-i18n-cron / p01-audit

- Run: cron `audit-mirofish-i18n-cron` — 2026-11-30 08:38 WIB (UTC+07:00)
- Reviewer context: independent subagent — partial (fresh cron session; Jules authored the code, not this reviewer)
- Jules session: `3767768341149407718` — status `stable`, lastActivity `sessionCompleted` @ `2026-10-28T09:40:19Z`
- PR: https://github.com/biezz-2/Mirofish-enterprise/pull/48 — OPEN since 2026-10-28 (1 commit)
- Repo HEAD: `88cb87f` (branch `main`), working tree clean
- **Verdict: FAIL** (2 open MAJOR: F-029, F-030) — rework cycles exhausted (3/3) → escalated to owner

## Counting rules (pinned — canonical script: `~/.hermes/cache/scratch/mirofish_i18n_verify.py`)

1. **Key parity** — `json.load` on root `locales/{en,zh,id}.json`; recursive walk, every non-dict leaf as dot-path, arrays as `[i]`. Count = set size; difference = pairwise symmetric difference of the three sets.
2. **Hardcoded strings** — import-graph reachability from `frontend/src/main.js` first (unreachable `.vue` excluded entirely); then template text nodes + unbound `placeholder|title|label|alt|aria-label` (excluding `$t(`, `{{ }}`, API paths, ≤2 chars, punctuation-only); plus `<script>` literals containing CJK.
3. **Shipped check** — grep the minified bundle for sampled strings.

This run executes those rules from a single script so the numbers are reproducible. Earlier reports cited 905/908/910/911/912/937/939 keys and 37/290 hardcoded strings; those deltas came from the method changing between runs, not from the repo. Repo content is byte-identical to the 08:03 run (clean tree, same bundle hash), so today's 917 / 306 figures supersede both.

## Checklist

### V1 — Spec completeness

| Acceptance criterion | Status | Evidence |
|---|---|---|
| All hardcoded UI text replaced with `$t()` | **NOT MET** | 306 hardcoded strings in 23 reachable components (28 contain CJK) |
| 100% key parity zh/en/id | **MET** | `locales/*.json` = 917/917/917 leaves, symmetric difference 0 |
| JSON validity of 3 locale files | **MET** | `json.load` succeeded on all three |
| Frontend build passes | **MET** | `npm run build` exit 0, 2.39 s |
| PR opened | **MET** | PR #48, but stale (33 days) |

### V2 — Logic correctness

- `frontend/src/i18n/index.js`: `createI18n({legacy:false})`, `import.meta.glob('../../../locales/!(languages).json', {eager:true})` — loads **repo-root** `locales/`, filtered by keys in `languages.json`. Correct; unsupported locales never render an empty switcher option.
- Fallback chain `['en','zh']`; unknown saved locale → `zh`. Correct.
- `npm run build` exit 0, 175 modules. Bundle `dist/assets/index-DL-bvcfn.js` = 629.12 kB / gzip 189.38 kB — **hash identical to the 08:03 run**, confirming no source change.
- No test suite in `frontend/` (no `test` script). V2 behavioral coverage = build + manual string verification only. Runtime missing-key fallback and locale-switch persistence remain untested → F-038.

### V3 — Security

- 5 `v-html` sinks re-checked: each escapes `& < > " '` **before** markdown formatting, so escaping is not bypassable by injected tags (`Step4Report.vue:1958-1970`, `Step5Interaction.vue:558-564`, `DocsView.vue:267-274`). **F-003 stays CLOSED.**
- No secrets in locale files or i18n config. No auth/payment/PII surface in this phase.
- `DocsView.vue:232` passes `$i18n.locale` as an API query param — value constrained by the switcher, not free text. Low risk.

### V4 — Standards (registry + docs checked this run)

| Dependency | Declared | Installed (lock) | Latest (registry, 2026-11-30) | Verdict |
|---|---|---|---|---|
| `vite` | `^8.3.7` | 8.3.7 | **8.4.0** (published 2026-11-26) | Release is features-only (`addSafeModule`, `server.fs.strict:'extended'`, `dev.sourcemap.css`, CSS `url()` subpath imports) — no breaking change, no action beyond lock refresh → F-028 |
| `@vitejs/plugin-vue` | `^6.0.11` | 6.0.11 | 6.0.11 | Current; peer range covers Vite 8 |
| `vue-i18n` | `^11.3.0` | **11.4.18** | 11.4.24 | Current major, but eager glob of all locales is not the recommended lazy pattern → F-013; lock lag → F-028 |
| `vue` | `^3.5.45` | 3.5.45 | 3.5.46 | Current; patch lag → F-028 |
| `vite.config.js:10` | `__dirname` | — | — | Unsupported under Vite's native config loader (`configLoader:'native'` becomes default in a future major) → F-035 |

Sources: https://api.github.com/repos/vitejs/vite/releases/tags/v8.4.0 (published 2026-11-26) · https://registry.npmjs.org/{vite,vue-i18n,vue,@vitejs/plugin-vue} (checked 2026-11-30) · https://vite.dev/guide/migration · https://vue-i18n.intlify.dev/guide/advanced/composition

### V5 — Performance

- Eager import of all three locale dictionaries into the main bundle (F-013). Bundle 629.12 kB / gzip 189.38 kB; Vite emits the >500 kB chunk warning every build. Lazy-loading locales would remove roughly the locale payload from the initial chunk.
- No unbounded loops or N+1 patterns introduced by this phase; `Panel*` dashboard components poll on interval with fixed bounds.

### V6 — Regression

- Bundle hash unchanged vs 08:03 run → no source regression.
- Key parity symmetric difference 0; previously closed findings F-002 (parity), F-003 (v-html escape), F-007 (Vite 8 peer) remain closed.
- Dead-code inventory stable: 30 `.vue` total, 25 reachable, same 5 unreachable files.

### V7 — Code quality

- 5 unreachable `.vue` files (dead code, 0 importers from `main.js`): `components/HealthCards.vue`, `components/JobRecoveryTable.vue`, `components/PlatformChooser.vue`, `components/Step0DeepResearch.vue`, `views/Process.vue` → F-029.
- `frontend/locales/` is a dead copy: 912 leaves × 3 vs root 917, 1 key only in the copy, nothing imports it (`i18n/index.js` resolves `../../../locales`) → F-036.
- Hardcoded-string distribution (top offenders): `Panel4WebhookManager` 37, `Panel6AuditSecurity` 34, `Panel2GraphExplorer` 33, `Panel1CalibrationMatrix` 28, `Step4Report` 23 (13 CJK), `Panel3SwarmConsole` 19, `DocsView` 18, `Step2EnvSetup` 17 (6 CJK), `Panel8SimulationVisibility` 16, `Panel5McpSandbox` 16.
- Shipped check: `图谱` and `节点` present in `dist/assets/index-DL-bvcfn.js` → hardcoded CJK does reach users.

### V8 — Handoff & docs

- This report + archive copy, board cards, registry, and session log updated in the same run.
- Handoff for the owner: PR #48 cannot be advanced by cron (no GitHub credentials — push/auth still absent, see memory note `github-auto-remediation-401-failure`). Rework must be re-delegated or performed locally by an agent with repo write access.

## Findings

- [F-029] (MAJOR) 5 dead `.vue` components still in tree, 0 importers — evidence: reachability from `src/main.js`; router `/process` renders `MainView.vue`. Suggested fix: delete the 5 files (or wire them in deliberately).
- [F-030] (MAJOR) 306 hardcoded strings across 23 reachable components, 28 with CJK — evidence: pinned scan; 2 CJK samples found in shipped bundle. Suggested fix: extract to root `locales/*.json` namespace per panel, keeping parity.
- [F-035] (MINOR) `vite.config.js:10` uses `__dirname` under the native config loader — fix: `import.meta.dirname`.
- [F-036] (MINOR) `frontend/locales/` dead copy (912×3, 1 orphan key) — fix: delete directory.
- [F-028] (MINOR) Lock lag: declared `vite ^8.3.7` / `vue ^3.5.45` / `vue-i18n ^11.3.0` vs installed 8.3.7 / 3.5.45 / 11.4.18 and latest 8.4.0 / 3.5.46 / 11.4.24 — fix: refresh lockfile deliberately.
- [F-013] (MINOR) Eager locale glob inflates the main chunk — fix: `import.meta.glob` without `eager`, load active locale on demand.
- [F-037] (MINOR, process) Prior runs labelled the verdict CONDITIONAL while MAJOR findings were open, contradicting the gate rule (CONDITIONAL = MINOR only). Corrected here to FAIL; the gate is meaningless if the label is softened.
- [F-038] (MINOR) No frontend test suite: runtime missing-key fallback and locale persistence unverified — fix: 1 small vitest file, no framework sprawl.
- Carried MINOR, still open: F-008, F-011, F-012, F-015, F-026, F-027, F-031, F-034.

## Decision

FAIL. Two MAJOR findings (F-029, F-030) remain open after 3 rework cycles on the same finding class; per protocol this is escalated to the owner instead of a 4th cycle. Nothing in this run can move the card to VALIDATED. Card `audit-board-mirofish-i18n-cron` stays `IN_VALIDATION` with the escalation recorded; next action requires the owner: either re-delegate the string extraction to an agent with repo write access (Jules session is `stable`/completed since 2026-10-28, PR #48 stale) or accept the i18n scope as-is and close F-029/F-030 as WONTFIX.
