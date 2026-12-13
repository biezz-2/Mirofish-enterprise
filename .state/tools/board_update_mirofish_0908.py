import json, os, shutil, datetime

TS = "2026-12-04T09:08:00+07:00"
SRC = "/home/biezz/.state/validation/audit-board-mirofish-i18n-cron/p01-audit-2026-12-04-0908.md"
shutil.copyfile(SRC, "/home/biezz/.state/validation/audit-board-mirofish-i18n-cron/p01-audit.md")

NOTE02 = ("CRON 2026-12-04 09:08 WIB. Phase-gate V1-V8 rerun (fresh cron context): delta NOL vs run 08:34 WIB "
          "(source e3ab0ab, HEAD:frontend/src 457f2b49, rev-list HEAD...origin/main = 0/0). Jules stable/sessionCompleted "
          "2026-10-28T09:40:19Z (idle 37d). PR #48 OPEN draft head 51d6439, mergeable CONFLICTING->UNKNOWN (flapping, "
          "head tidak bergerak). V1 PARTIAL (root parity 913/913/913, frontend 908/908/908 + step2.startMultiWorldSim; "
          "343 hardcoded/23 file; 6 root-only key), V2 CONDITIONAL (node_modules lock-faithful vue 3.5.46/vue-i18n 11.4.24/"
          "vue-router 5.5.3/vite 8.4.0/plugin-vue 6.0.11; build exit 0, 2.42s, 186 modules, index-XPU72gSc.js 632.29 kB/"
          "190.78 kB gzip, hash identik), V3 PASS, V4 MET (docs live 2026-12-04: vue-i18n composition 200 + vite build 200; "
          "npm drift vue 3.5.47, vue-i18n 11.4.25, vue-router 5.6.1, vite 8.4.1, plugin-vue 6.1.1), V5 PARTIAL (632.29 kB, "
          "INEFFECTIVE_DYNAMIC_IMPORT pendingUpload.js), V6 NOT MET (no VALIDATED baseline), V7 PARTIAL (343 hardcoded/23 file, "
          "5 dead code, 464/913 unreferenced), V8 PARTIAL. Verdict: FAIL. F-001/F-003 MAJOR terbuka; F-016/F-029/F-031 open. "
          "Shipped-string identik (Prediction Report x2, GENERATED ENTITY TYPES x1, Agen Swarm Aktif x1, Silakan pilih dokumen x1, "
          "Waiting for Report Agent x2, Daftar Langganan Webhook Aktif x1, Checkpoints WAL: Aktif x1). dist dihapus. "
          "Report: .state/validation/audit-board-mirofish-i18n-cron/p01-audit.md")

NOTE19 = ("Monitoring 2026-12-04 09:08 WIB: Jules stable (sessionCompleted 2026-10-28T09:40:19Z, idle 37 hari), PR #48 masih "
          "draft/OPEN head 51d6439, mergeable UNKNOWN (flapping dari CONFLICTING), origin/main e3ab0ab tidak berubah, delta audit NOL. "
          "Verdict FAIL berlanjut; butuh keputusan owner.")

LOG = ("\n## 2026-12-04 09:08 WIB — i18n cron audit (p01)\n"
       "- Jules 3767768341149407718: stable, sessionCompleted 2026-10-28T09:40:19Z (idle 37d); PR #48 draft head 51d6439, mergeable UNKNOWN.\n"
       "- Repo: fetch OK, HEAD=e3ab0ab=origin/main (0/0), HEAD:frontend/src=457f2b49.\n"
       "- Counters (pinned): root parity 913/913/913, frontend 908/908/908, hardcoded 343/23 file (CJK 0), dead 5, unreferenced 464/913.\n"
       "- Build: npm run build exit 0, 2.42s, index-XPU72gSc.js 632.29 kB / 190.78 kB gzip (hash identik). dist dihapus.\n"
       "- Verdict FAIL (F-001, F-003 MAJOR terbuka). Report: .state/validation/audit-board-mirofish-i18n-cron/p01-audit.md\n")

for base in ("/home/biezz/.state", "/home/biezz/Mirofish-enterprise/.state"):
    bp = f"{base}/boards/audit-board-mirofish-i18n-cron.json"
    with open(bp, encoding="utf-8") as f:
        d = json.load(f)
    b = d["board"]
    for c in b["cards"]:
        if c.get("card_id") == "c-mirofish-cron-02":
            c["notes"], c["updated_at"], c["status"] = NOTE02, TS, "REWORK"
        elif c.get("card_id") == "c-mirofish-cron-19":
            c["notes"], c["updated_at"], c["status"] = NOTE19, TS, "VALIDATED"
    b["updated_at"] = d["updated_at"] = TS
    with open(bp, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)
    # report copy
    vdir = f"{base}/validation/audit-board-mirofish-i18n-cron"
    os.makedirs(vdir, exist_ok=True)
    shutil.copyfile(SRC, f"{vdir}/p01-audit.md")
    if os.path.abspath(f"{vdir}/p01-audit-2026-12-04-0908.md") != os.path.abspath(SRC):
        shutil.copyfile(SRC, f"{vdir}/p01-audit-2026-12-04-0908.md")
    # session log
    lp = f"{base}/session-log.md"
    with open(lp, "a", encoding="utf-8") as f:
        f.write(LOG)
    print("updated", base)

rp = "/home/biezz/.state/registry/boards.json"
with open(rp, encoding="utf-8") as f:
    reg = json.load(f)
reg["boards"]["audit-board-mirofish-i18n-cron"]["updated_at"] = TS
with open(rp, "w", encoding="utf-8") as f:
    json.dump(reg, f, ensure_ascii=False, indent=2)
print("registry updated; cards:", len(json.load(open("/home/biezz/.state/boards/audit-board-mirofish-i18n-cron.json"))["board"]["cards"]))
