# WONDER (`SOK NGIDE`)

Asisten AI dual-platform (rebranding dari JARVIS) yang dirancang ramah pemula—punya Mode Dasar (fokus chat & aksi aman) dan Mode Lanjutan (preset kepribadian, suara lokal/ElevenLabs, matriks izin, dan `audit_logs`).

## Quick Start (Windows)
1. Salin `.env.example` menjadi `.env` (jangan commit `.env`).
2. Jalankan salah satu skrip di root repo:
   - Klik ganda / jalankan `run_wonder.bat`
   - Atau di PowerShell: `.\start-wonder.ps1`

## Dokumentasi & Arsitektur
- Target & peta fase kerja: `docs/WONDER_TARGET.md`
- Backend API: `apps/wonder_app/wonder_api` (FastAPI + SQLite)
- Aplikasi UI: `apps/wonder_app` (Flutter)
- Modul inti yang dipertahankan: `config.py`, `guardrails.py`, `db.py`, `tools.py`, `cli.py`, `TEST/test_tools.py`

## Keamanan & Privasi
- Tidak mengekspos file SQLite mentah ke internet.
- Aksi berdampak keluar memakai konfirmasi `y/n` dan dicatat di `audit_logs`.
- Alur SPADA bersifat manual (pengingat + buka halaman + konfirmasi pengguna).