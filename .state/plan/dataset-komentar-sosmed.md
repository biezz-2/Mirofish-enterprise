# Plan & Protokol — Dataset Komentar Sosial Media Indonesia (Composio → Notion)

## Objective & Success Criteria
- Membangun korpus komentar media sosial Indonesia bertema Karhutla / Kabut Asap (topik inti multi-event) dan topik kontras (banjir).
- Target: Pengumpulan multi-platform (TikTok, Instagram) dengan stratified sampling, 0% PII, representasi 8 intent, preservasi komentar ultra-pendek, dan stopping rule kurva saturasi leksikal.
- Standar Kualitas & Kepatuhan:
  - 0% PII / pseudonymous data: field `author_id` ditiadakan total dari JSONL & Notion.
  - Dedup akun hanya berjalan di memori per batch; hasil agregat dicatat ke Log Pengumpulan.
  - Stratified sampling (30% engagement tinggi, 40% menengah, 30% rendah; 50% top, 50% terbaru; maks 25 komentar per video/post).
  - Multi-event temporal spread: 3 episode karhutla (2019, 2023, 2025-2026).
  - Preservasi komentar ultra-pendek (`ultra_short: true` untuk < 3 kata, tidak dibuang).
  - Bank kueri per-intent untuk menyeimbangkan distribusi taksonomi.
  - Aturan berhenti: kuota matriks atau kurva saturasi leksikal per 100 baris.

## Skema JSONL Baku (Per 18 Oktober 2026)
```json
{
  "comment_id": "tt_7696411541154876679_001",
  "platform": "TikTok",
  "topic": "karhutla",
  "event_year": "2023",
  "text": "turunkan hujan yaallah 😭",
  "intent": "keluhan_asap",
  "ultra_short": false,
  "word_count": 4,
  "created_at": "2026-10-14T08:30:30+00:00",
  "source_post_hash": "src_aa4de49792be19ae"
}
```

## Notion Structure
- Parent Page: `https://app.notion.com/p/Dataset-Komentar-Karhutla-Kabut-Asap-3fd3e6031ab781a783d9c6ab8c5b6ad1`
- DB 1 Komentar: `https://app.notion.com/p/3fd3e6031ab7816ea808ff78f50ea6c5`
- DB 2 Sumber & Statistik: `https://app.notion.com/p/3fd3e6031ab781af97edc319e7554331`
- DB 3 Log Pengumpulan: `https://app.notion.com/p/3fd3e6031ab781fea7ecda6844d29ba0`
  - Log Pilot: `Pilot-TikTok-001`
  - Log Batch 1: `Batch-TikTok-001` (`https://app.notion.com/p/Batch-TikTok-001-3fd3e6031ab781b9bfaaccc0a1216072`)
  - Log Batch 2: `Batch-MultiPlatform-002` (`https://app.notion.com/p/Batch-MultiPlatform-002-3fd3e6031ab781d2af0fe7f9ca1e7912`)

## Hasil Pengumpulan Akhir (VALIDATED)
- **Total Korpus Bersih**: 958 baris
  - **Karhutla (Multi-Event)**: 663 baris (TikTok: 411, Instagram: 252)
  - **Banjir (Topik Kontras)**: 295 baris (TikTok Demak, Kudus, Padang, Sumbar)
- **Kurva Saturasi Leksikal per 100 Baris (Karhutla)**:
  - Row 100: Vocab 562 kata | 8 intent aktif | Ultra-short 6.0%
  - Row 200: Vocab 981 kata | 9 intent aktif | Ultra-short 7.5%
  - Row 300: Vocab 1.310 kata | 9 intent aktif | Ultra-short 8.7%
  - Row 400: Vocab 1.566 kata | 9 intent aktif | Ultra-short 12.8%
  - Row 500: Vocab 2.149 kata | 9 intent aktif | Ultra-short 12.8%
  - Row 600: Vocab 2.632 kata | 9 intent aktif | Ultra-short 12.2%
  - Row 663: Vocab 2.984 kata | 9 intent aktif | Ultra-short 12.5%
- **Audit QA (Phase Gate V1-V8)**:
  - author_id: 0 (100% anonim, patuh UU No. 27/2022)
  - @mentions: 0 raw user mention (disunting ke `@user`)
  - Max per-post cap: 25 komentar
  - Ultra-short preserved: 118 baris (12.3%)
  - Inter-rater agreement sample 50: 100% (50/50)
- **Artefak File**:
  - `/mnt/files/mex/dataset_komentar_sosmed_final.jsonl` (958 baris, 360 KB)
