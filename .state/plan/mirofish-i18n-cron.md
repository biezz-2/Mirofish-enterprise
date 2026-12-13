# Mirofish Enterprise i18n Cron Audit Plan

## Objective
Validate the i18n localization completeness for Mirofish Enterprise (zh/en/id) per Jules session 3767768341149407718.

## Success Criteria
- 100% key parity across zh.json, en.json, id.json (root and frontend)
- Zero hardcoded strings in Vue templates/scripts that should be localized
- Frontend build passes without errors
- All 3 locale files valid JSON with complete translations

## Scope
- Audit locales/zh.json, locales/en.json, locales/id.json
- Audit frontend/src/locales/zh.json, frontend/src/locales/en.json, frontend/src/locales/id.json
- Scan all Vue files for hardcoded strings
- Verify frontend build passes
- Validate Jules session 3767768341149407718 deliverables

## Non-Scope
- Backend API localization
- Translation quality review (only completeness)
- New feature implementation

## Phases
### p01 - Audit & Validation
- **Goal**: Complete i18n audit and phase-gate validation
- **Deliverables**: Validation report with verdict (PASS/CONDITIONAL/FAIL)
- **Acceptance Criteria**: 
  - Key parity: 908/908 keys across all 3 languages (root + frontend)
  - Hardcoded strings: 0 in templates (only comments/console allowed)
  - Build: exit 0
- **Risk**: Jules session stalled 12 days ago, last message asks for re-attempt guidance
- **Dependencies**: None

## Validation Plan per Phase
- V1 Spec completeness: Check key parity, hardcoded scan, build
- V2 Logic correctness: Verify locale loading works, no missing key errors
- V3 Security: No secrets in locale files, no injection vectors
- V4 Standards: Current Vue I18n best practices, JSON validity
- V5 Performance: Locale file sizes reasonable, lazy loading works
- V6 Regression: Previous audit baseline (905/908 keys)
- V7 Code quality: Consistent naming, proper namespace structure
- V8 Handoff: Report delivered to Discord, board updated

## Board Plan
- PROJECT board: mirofish-i18n-cron
- PHASE board: phase-board-mirofish-i18n-cron-p01
- VALIDATION board: validation-board-mirofish-i18n-cron-p01 (spawned at validation)
- AUDIT board: audit-board-mirofish-i18n-cron (this cron job)

## Cron Plan
- audit:phase-regression: every 24h × 7 days after VALIDATED
- audit:project-daily: every 24h while project board active
- audit:standards-weekly: every 7 days
- audit:security-sweep: every 24h (locale files only)

## Risk Register
- R1: Jules session stalled, no PR produced → MANUAL REVIEW REQUIRED
- R2: 3-key divergence between root and frontend locales
- R3: 221 hardcoded lines across 12 Vue files (many are comments/console)
- R4: Process.vue has 95 hardcoded lines (CJK template strings)
- R5: PlatformChooser.vue has 5 hardcoded strings