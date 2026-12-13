# Plan: Deployment Web-Based IDE Kolaboratif (VS Code Tunnel + Live Share + Hermes Agent)

- **Project ID**: `project-web-ide-collab`
- **Owner**: `biezz`
- **Target Host**: Linux Ubuntu 24.04 (Local Server `/home/biezz`)
- **Status**: `PROPOSED`

---

## 1. Tujuan & Kriteria Keberhasilan (Objective & Success Criteria)

### Tujuan:
Menyediakan satu lingkungan web IDE terpusat di server yang dapat diakses 100% via web browser oleh seluruh tim, mendukung kolaborasi real-time multi-kursor ("Canva-style" via Microsoft Live Share Web), terintegrasi penuh dengan Hermes Agent (`hermes acp`), stabil berjalan 24/7, dan konsumsi RAM server dijamin ketat di bawah 500 MB.

### Kriteria Keberhasilan (Testable):
1. **Zero Client Install**: Anggota tim dapat membuka dan mengedit proyek langsung melalui browser (`https://vscode.dev/tunnel/...`) tanpa menginstal aplikasi desktop lokal.
2. **Multiplayer Editing (Canva-style)**: Minimal 2 sesi browser dapat mengedit file yang sama secara bersamaan dengan kursor/seleksi live yang terlihat seketika.
3. **RAM Ceiling Compliance**: Penggunaan RAM proses `code tunnel` dan server child-nya termonitor dan dibatasi secara keras oleh systemd pada nilai `MemoryMax=450M` (tidak pernah melebihi 500 MB).
4. **Hermes Integration**: Dari dalam web IDE, anggota tim dapat menjalankan perintah terminal atau memanggil Hermes Agent melalui ACP / CLI secara responsif.
5. **24/7 Resilience**: Service terdaftar di systemd user service dengan konfigurasi `Restart=always` dan auto-start saat boot (`loginctl enable-linger`).

---

## 2. Cakupan (Scope & Non-Scope)

### Scope:
- Download dan instalasi binary standalone `code` CLI ke `~/.local/bin/`.
- Inisialisasi service tunnel resmi Microsoft ke akun GitHub/Microsoft.
- Pembuatan dan pengaktifan systemd user service `code-tunnel.service` dengan cgroup memory limits (`MemoryHigh=380M`, `MemoryMax=450M`).
- Pengujian ekstensi Live Share pada `vscode.dev` dan verifikasi koneksi Hermes ACP (`hermes acp`).
- Skrip audit/watchdog pemantauan memori harian/berkala.

### Non-Scope:
- Instalasi code-server (Node.js) atau software pihak ketiga yang boros memori (>500MB).
- Pembuatan domain reverse-proxy publik mandiri (karena tunneling sudah di-handle aman secara end-to-end oleh tunnel resmi Microsoft Azure Relay).
- Perubahan konfigurasi core Hermes Agent atau LLM provider.

---

## 3. Rincian Fase Implementasi

### Fase 1: Setup Standalone VS Code CLI & Binaries
- **Goal**: Memasang binary resmi `code` CLI di server tanpa dependensi desktop UI.
- **Deliverables**: Binary `~/.local/bin/code` aktif dan terverifikasi pada `$PATH`.
- **Acceptance Criteria**: `code --version` berjalan sukses dan `code tunnel --help` tersedia.
- **Risiko**: Rendah.

### Fase 2: Service Systemd 24/7 & Cgroup Memory Limit (<500MB)
- **Goal**: Menjadikan daemon tunnel berjalan terus-menerus dengan isolasi memori ketat.
- **Deliverables**: Unit file `~/.config/systemd/user/code-tunnel.service` dengan batas memori.
- **Acceptance Criteria**:
  - `systemctl --user status code-tunnel` aktif (running).
  - Memory limit terverifikasi via `systemctl --user show code-tunnel -p MemoryMax`.
  - Server boot survival dipastikan via `loginctl enable-linger biezz`.
- **Risiko**: Autentikasi OAuth GitHub perlu konfirmasi interaktif sekali dari user.

### Fase 3: Integrasi Web UI & Ekstensi Kolaborasi (Live Share)
- **Goal**: Menghubungkan sesi browser ke tunnel dan mengaktifkan kolaborasi live.
- **Deliverables**: URL akses `https://vscode.dev/tunnel/<nama-mesin>/` dan sesi Live Share aktif.
- **Acceptance Criteria**:
  - Sesi Live Share dapat digenerate dan dibuka oleh anggota tim via browser.
  - Hermes Agent dapat dipanggil langsung via integrated terminal atau ekstensi ACP Client.
- **Risiko**: Browser browser permissions untuk clipboard / websocket.

### Fase 4: Pengujian E2E & Watchdog Monitoring
- **Goal**: Validasi stres memori, simulasi kolaborasi 2 sesi, dan pembuatan audit monitoring.
- **Deliverables**: Laporan validasi V1–V8 dan registrasi cron audit memori.
- **Acceptance Criteria**: Penggunaan RAM riil saat kolaborasi tetap di bawah 450 MB.
- **Risiko**: Rendah.

---

## 4. Rencana Validasi (Validation Plan per Phase)
- **V1 (Spec Completeness)**: Pengujian semua fitur wajib (Web-based, Canva-style collaboration, Hermes connectivity).
- **V2 (Logic Correctness)**: Verifikasi live sync dokumen saat concurrent write.
- **V3 (Security)**: Pemeriksaan hak akses tunnel, token GitHub, dan sanitasi terminal.
- **V4 (Standards)**: Verifikasi kesesuaian dokumentasi VS Code Tunnels & Live Share Web 2026.
- **V5 (Performance & Resource)**: Monitoring `free -m` dan cgroup RSS memory selama pengetikan aktif.
- **V6 (Regression)**: Memastikan service tidak mengganggu Hermes gateway, Discord bot, atau servis lain di server.
- **V7 (Code Quality)**: Kerapian konfigurasi systemd dan helper script.
- **V8 (Handoff & Docs)**: Panduan ringkas operasional untuk tim.

---

## 5. Board Plan & Koordinasi
- **Master Board**: `project-web-ide-collab` (Type: `PROJECT`)
- **Phase Boards**:
  - `phase-board-web-ide-p01` (Setup CLI)
  - `phase-board-web-ide-p02` (Systemd & Memory Cgroup)
  - `phase-board-web-ide-p03` (Live Share & Hermes ACP)
  - `phase-board-web-ide-p04` (Validation & Audit)

---

## 6. Rencana Audit Otomatis (Cron / Watchdog)
- **`audit:web-ide-ram-watchdog`**: Pengecekan setiap 6 jam untuk memastikan RSS RAM proses code-tunnel tidak bocor mendekati 450 MB.
- **`audit:project-daily`**: Rollup status kesehatan service dan stabilitas koneksi.

---

## 7. Risk Register

| Risiko | Probabilitas | Dampak | Mitigasi |
| :--- | :--- | :--- | :--- |
| **RAM Spikes akibat Language Server (LSP)** | Sedang | Tinggi | Set `MemoryHigh=380M` dan `MemoryMax=450M` pada cgroup systemd agar kernel otomatis melakukan reclaim cache sebelum swap/OOM. |
| **Sesi Token GitHub Expired** | Rendah | Sedang | Service tunnel menyimpan keyring auth di `~/.vscode/cli`; pasang auto-restart policy. |
| **Koneksi Jaringan Putus** | Sedang | Rendah | vscode.dev secara otomatis melakukan reconnect transparan begitu koneksi internet pulih. |
