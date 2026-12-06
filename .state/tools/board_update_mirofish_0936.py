#!/usr/bin/env python3
"""Cron 2026-12-06 09:36 WIB: update board cards + registry + session log, sync kedua tree .state."""
import json, shutil, pathlib

TS = "2026-12-06T09:36:00+07:00"
HOME = pathlib.Path("/home/biezz/.state")
REPO = pathlib.Path("/home/biezz/Mirofish-enterprise/.state")

NOTE02 = (
    "CRON 2026-12-06 09:36 WIB: V1-V8 rerun. Jules stable (sessionCompleted 2026-10-28T09:40:19Z, idle 39 hari, "
    "lastAgentMessage 2026-10-15 minta izin owner). Repo: fetch origin/main -> HEAD 73e0856 = origin/main, 0 behind/0 ahead; "
    "tree frontend/src 457f2b493b06 / locales e0fc84d / frontend/locales bf0dfcd4 = identik run 03:03, 05:35, 09:04. "
    "Pinned i18n_strings.py: 343 hardcoded / 23 file reachable, CJK 0. i18n_verify.py: root 913/913/913, frontend 908/908/908, "
    "root-only 6, frontend-only 1, 5 dead component. Build tidak diulang (tree identik, artefak terakhir 632295 B exit 0). "
    "PR #48 OPEN draft head 51d6439 mergeable UNKNOWN, updatedAt 2026-10-28T09:40:40Z. Verdict FAIL - delta nol (run ke-4). "
    "Butuh keputusan owner: tutup PR #48 & refactor di main, atau hapus/sambungkan 5 dead component, atau hentikan cron."
)
NOTE19 = (
    "RUN 2026-12-06 09:36 WIB: Jules 3767768341149407718 status stable, lastActivity sessionCompleted "
    "2026-10-28T09:40:19.353380Z, idle 39 hari. Tidak ada aktivitas baru sejak 2026-10-15 11:04 (lastAgentMessage minta izin owner)."
)

cards_touched = []
targets = [HOME / "board" / "audit-board-mirofish-i18n-cron.json",
           HOME / "boards" / "audit-board-mirofish-i18n-cron.json",
           REPO / "board" / "audit-board-mirofish-i18n-cron.json",
           REPO / "boards" / "audit-board-mirofish-i18n-cron.json"]

for p in targets:
    if not p.exists():
        continue
    data = json.loads(p.read_text())
    b = data.get("board", data)
    hit = []
    for c in b.get("cards", []):
        if c.get("card_id") == "c-mirofish-cron-02":
            c["notes"] = NOTE02
            c["status"] = "REWORK"
            c["updated_at"] = TS
            hit.append("c02")
        elif c.get("card_id") == "c-mirofish-cron-19":
            c["notes"] = NOTE19
            c["updated_at"] = TS
            hit.append("c19")
    b["updated_at"] = TS
    data["updated_at"] = data.get("updated_at", TS) if "board" not in data else TS
    p.write_text(json.dumps(data, indent=2, ensure_ascii=False))
    cards_touched.append(f"{p}: {','.join(hit) or 'no card'}")

# registry
reg = HOME / "registry" / "boards.json"
r = json.loads(reg.read_text())
if "audit-board-mirofish-i18n-cron" in r.get("boards", {}):
    r["boards"]["audit-board-mirofish-i18n-cron"]["updated_at"] = TS
    reg.write_text(json.dumps(r, indent=2, ensure_ascii=False))
    cards_touched.append("registry updated")

# session log (append to both trees)
line = (
    f"\n## {TS} — cron i18n audit Mirofish (run 09:36)\n"
    "- Jules 3767768341149407718 stable/sessionCompleted 2026-10-28T09:40:19Z (idle 39 hari); PR #48 OPEN draft 51d6439, updatedAt 2026-10-28.\n"
    "- Repo HEAD 73e0856 = origin/main (0/0); tree frontend/src 457f2b4 identik run 03:03/05:35/09:04.\n"
    "- Pinned: 343 hardcoded/23 file, CJK 0; root 913/913/913, frontend 908/908/908, root-only 6, frontend-only 1, 5 dead.\n"
    "- Build tidak diulang (tree identik; artefak terakhir 632295 B exit 0). Verdict FAIL, delta nol run ke-4. Card c-02 REWORK, c-19 VALIDATED.\n"
)
for base in (HOME, REPO):
    f = base / "session-log.md"
    with f.open("a") as fh:
        fh.write(line)
shutil.copyfile(HOME / "validation" / "audit-board-mirofish-i18n-cron" / "p01-audit.md",
                REPO / "validation" / "audit-board-mirofish-i18n-cron" / "p01-audit.md")

print("\n".join(cards_touched))
print("validation report synced to repo tree")
