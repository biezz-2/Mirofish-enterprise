# Rencana & Dokumentasi: Sinkronisasi Repo OSIS & Redundansi Database Supabase

## 1. Ringkasan Eksekutif
Proyek Website OSIS Agora Acta SMAIT Fithrah Insani telah disinkronkan dengan versi repositori resmi GitHub terbaru (`v2.1.57`) tanpa menghilangkan seluruh konfigurasi lingkungan (`.env`), aset unggahan, fitur kustom admin Gmail inbox, dan skrip daemon lokal. Selain itu, sistem redundansi database otomatis telah diimplementasikan untuk mereplikasi database produksi MySQL (`strapi-osis-agoraacta`) ke instance Supabase PostgreSQL self-hosted (skema `osis_strapi`).

## 2. Status & Hasil
- **Download & Sync GitHub**: Berhasil mengintegrasikan full commit tree v2.1.57 (Portal MUBES, Clerk Auth, sanitasi keamanan, header CSP).
- **Preservasi Konfigurasi Lokal**: Seluruh file `.env`, media lokal `public/uploads/`, ekstensi kustom Strapi admin, dan link-in-bio Edufest tetap utuh.
- **Redundansi Database Supabase**:
  - Target: Instance Supabase PostgreSQL lokal (`127.0.0.1:5432`, pooler `postgres.your-tenant-id`, db `postgres`).
  - Skema Terisolasi: `osis_strapi`.
  - Replikasi: 82 tabel berhasil disinkronkan (13.430 baris data).
  - Skrip Replikasi: `strapi-cms/scripts/sync-supabase-redundancy.js`.
  - Daemon & PM2: Ditambahkan service `osis-supabase-redundancy` di `ecosystem.config.js` dan skrip `scripts/supabase-redundancy-daemon.js`.
