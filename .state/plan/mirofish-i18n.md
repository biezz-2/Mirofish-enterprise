# Plan for Mirofish Enterprise i18n Audit (zh, en, id)

## Objective
Ensure Mirofish Enterprise UI fully supports Chinese (zh), English (en), and Indonesian (id) languages with 100% key parity, no hardcoded strings, valid JSON i18n files, and successful frontend build.

## Success Criteria
- All UI text (labels, buttons, tooltips, modals, notifications) is sourced from i18n JSON files, not hardcoded.
- `locales/zh.json`, `locales/en.json`, `locales/id.json` are syntactically valid JSON and contain 100% key parity.
- Frontend build (`npm run build` or `pnpm build`) completes without errors.
- No regression in existing functionality.
- Validation checklist V1-V8 passed with verdict PASS or CONDITIONAL (no BLOCKER/MAJOR findings).

## Scope
- **Included**: Frontend Vue components under `frontend/src/views/` and `frontend/src/components/`, i18n configuration (`frontend/src/i18n/`), build scripts, related CSS/text assets.
- **Excluded**: Backend services, database schema, non-Vue components, other language support beyond zh/en/id.

## Phases
1. **Audit & Inventory** – Scan all Vue templates for hardcoded strings; list missing keys.
2. **Refactor** – Replace hardcoded strings with `$t('namespace.key')` calls; ensure proper namespace usage.
3. **Key Parity Verification** – Confirm every key exists in all three language files; add missing translations.
4. **JSON Validation** – Verify JSON syntax and encoding (UTF-8) for all locale files.
5. **Build Verification** – Run frontend build; ensure no compile errors or broken imports.
6. **Validation** – Execute Phase-Gate Validation checklist V1-V8; produce report.

## Validation Plan
- **V1**: Checklist of acceptance criteria per phase (spec completeness).
- **V2**: Run existing test suite; add edge-case tests; ensure tests pass.
- **V3**: Security review (injection, auth, secrets, unsafe deserialization, LLM-specific OWASP Top 10).
- **V4**: Research each library/API version against current official docs; cite version/date.
- **V5**: Performance audit (N+1, loops, timeouts).
- **V6**: Regression check on previously validated phases.
- **V7**: Code quality review (readability, naming, logging, dead code).
- **V8**: Handoff & docs update; ensure next phase has all artifacts.

## Cron Plan
- **audit:project-daily** – every 24h: roll up board statuses, report open BLOCKER/MAJOR issues to owner chat.

## Risk Register
| ID | Risk | Likelihood | Impact | Mitigation |
|----|------|------------|--------|------------|
| R-001 | Missing translation keys causing UI text loss | Medium | High | Automated key parity script; manual review |
| R-002 | Build failure due to missing dependencies | Low | High | Run `npm install` before build; cache dependencies |
| R-003 | Inconsistent i18n JSON formatting | Medium | Medium | JSON linting step in CI (skip ci) |
| R-004 | Hardcoded strings overlooked during audit | High | High | Comprehensive regex + manual spot-checks |

*All commits must include `[skip ci]` to avoid triggering GitHub Actions.*

## Dependencies
- Node.js/npm (or pnpm) in `frontend/` directory.
- Access to `.state/registry/boards.json` for board registration.

*Generated on 2026-11-25.*