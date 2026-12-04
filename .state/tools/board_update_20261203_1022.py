import json, shutil, pathlib

REPO = pathlib.Path("/home/biezz/Mirofish-enterprise")
SRC = REPO / ".state/board/audit-board-mirofish-i18n-cron.json"
NOW = "2026-12-03T10:22:00+07:00"

raw = SRC.read_text()
d = json.loads(raw)
b = d["board"]
cards = {c["card_id"]: c for c in b["cards"]}

cards["c-mirofish-cron-19"]["notes"] = (
    "VALIDATED 2026-12-03 10:22 WIB. Delta: git fetch 0/0 (HEAD d4fefc7 = commit audit 09:48, "
    "commit source terakhir 7656095 2026-12-01), worktree bersih. Parity 913/913/913 root, "
    "908/908/908 frontend; reachable 25/30; dead 5; hardcoded 343 di 23 file (CJK 0); "
    "unreferenced 464/913. Build lokal: npm run build, exit 0, 1.77s, 186 modul, "
    "632.29 kB / 190.78 kB gzip, hash index-XPU72gSc.js identik; dist dihapus. "
    "Npm drift tidak berubah (vue-i18n 11.4.25, vue-router 5.6.1, vite 8.4.1, plugin-vue 6.1.1). "
    "Jules stable/sessionCompleted 2026-10-28T09:40:19Z (idle 36 hari). "
    "PR #48 OPEN draft, mergeable CONFLICTING / mergeStateStatus DIRTY. Verdict FAIL."
)
cards["c-mirofish-cron-19"]["updated_at"] = NOW

cards["c-mirofish-cron-02"]["notes"] = (
    "CRON 2026-12-03 10:22 WIB. Phase-gate V1-V8 rerun (fresh cron context, 34 menit setelah "
    "run 09:48): delta NOL. V1 PARTIAL (parity MET 913/913 root & 908/908 frontend; build MET; "
    "cakupan PR NOT MET), V2 CONDITIONAL, V3 PASS, V4 CONDITIONAL (drift 4 paket, doc Vue I18n v11 "
    "lazy-loading dicek ulang run ini), V5 FAIL (chunk 632.29 kB eager glob), V6 PASS (hash bundle "
    "identik), V7 FAIL (5 dead code, 343 hardcoded/23 file, CJK 0), V8 CONDITIONAL. Verdict FAIL. "
    "Report .state/validation/audit-board-mirofish-i18n-cron/p01-audit.md (run 09:48 diarsipkan "
    "sebagai p01-audit-20261203-0948.md). Status tetap REWORK."
)
cards["c-mirofish-cron-02"]["updated_at"] = NOW

c14 = cards["c-mirofish-cron-14"]
if "KOREKSI 2026-12-03 10:22" not in c14["notes"]:
    c14["notes"] += (
        " KOREKSI 2026-12-03 10:22 WIB (F-044): kode aktual sudah createI18n({legacy:false}) di "
        "frontend/src/i18n/index.js:28-29; masalahnya hanya import.meta.glob(...,{eager:true}) di baris 4. "
        "Bukan legacy API."
    )
c14["updated_at"] = NOW

b["updated_at"] = NOW
d["updated_at"] = NOW

out = json.dumps(d, indent=2, ensure_ascii=False) + "\n"
targets = [
    SRC,
    REPO / ".state/boards/audit-board-mirofish-i18n-cron.json",
    pathlib.Path("/home/biezz/.state/board/audit-board-mirofish-i18n-cron.json"),
]
for t in targets:
    t.write_text(out)
    json.loads(t.read_text())
    print("wrote", t, t.stat().st_size, "bytes")
print("cards:", len(b["cards"]))
