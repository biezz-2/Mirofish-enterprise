## 2026-10-27 — Mirofish i18n: Hardcoded strings persist despite Jules session "stable"
- Jules session 3767768341149407718 reported "stable" but last agent message (2026-10-15) admitted refactoring difficulties and asked for permission to re-attempt
- Phase-gate validation caught 60+ hardcoded strings that Jules missed or couldn't fix
- V1 (spec completeness) is the critical gate for i18n — dictionary parity alone is insufficient; template/script audit must be automated
- Automated grep/regex audit found strings across 15+ Vue files in both templates and scripts
- Root cause: Jules attempted bulk refactoring with regex/scripts that broke syntax; manual file-by-file with compile-check per file would be safer
- Action: Add automated hardcoded-string detection to V1 checklist for future i18n audits

## 2026-10-28 — Mirofish i18n: Verdict escalated to FAIL after 3 audits with zero progress
- 3 consecutive daily audits (00:24, 08:15, 12:00 WIB) show identical state: Jules stalled 13+ days, 105+ hardcoded strings unchanged, 0 i18n commits
- Per phase-gate protocol: open MAJOR findings = FAIL (not CONDITIONAL)
- Rework cycle 2/3 — next audit (cycle 3) triggers mandatory escalation to owner
- Critical learning: "stable" Jules status ≠ task completion; agent explicitly requested guidance and received none
- Action for owner: Must respond to Jules session OR re-assign to Claude Code/Codex/oh-my-pi immediately
- Automated audit tooling proved effective: regex-based template/script scan caught strings that Jules' approach missed

## 2026-10-28 — Mirofish i18n cron audit #2: New hardcoded string categories discovered
- Previous audit focused on Process.vue (95 CJK lines) and PlatformChooser.vue; current audit reveals hardcoded strings across 8 ADDITIONAL components: Step1GraphBuild, Step2EnvSetup, Step3Simulation, HealthCards, DashboardView, Step4Report, Step5Interaction, MainView/InteractionView
- PLATFORMS_META object in Step3Simulation.vue contains ~60 hardcoded platform metadata strings (names, subnames, actions) — entirely outside locale system
- DashboardView.vue has 15 hardcoded panel/footer strings including product branding and technical specs
- HealthCards.vue has 10 hardcoded service descriptions with port numbers and tech stack names
- Regression confirmed: 303 hardcoded lines (2026-10-27) → ~60 strings (2026-10-28) in core components, BUT new categories (PLATFORMS_META, Dashboard, HealthCards) were previously uncounted
- I18n loader uses root /locales (905 keys) but frontend/locales has 908 keys — 3 keys not loaded in production (step2.multiPlatformConfig*)
- languages.json lists 8 languages but only 3 have locale files (5 unused: es, fr, pt, ru, de) — inflates language switcher
- Vue I18n legacy eager-loading creates 760KB bundle chunk (Vite warns >500KB) — should migrate to lazy-loading via useI18n() composable
- Action: Expand V1 automated scan to cover ALL Vue files, not just views/Process.vue. Add checks for: locale loader source mismatch, unused languages.json entries, bundle size threshold.