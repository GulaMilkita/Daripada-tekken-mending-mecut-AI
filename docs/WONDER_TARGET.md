# WONDER (`SOK NGIDE`) — Target & Peta Fase Kerja

## Ringkasan Target
- **Identitas & Kepribadian:** Rebranding dari JARVIS ke **WONDER** dengan profil/preset gaya bahasa, nada, dan aturan kerja.
- **Suara Fleksibel:** Paket unduhan lokal atau provider eksternal (ElevenLabs / Voice AI lain) via pengaturan, tetap menampilkan teks & riwayat.
- **Lintas Platform:** Laptop & HP lewat jalur privat aman (tidak mengekspos file SQLite mentah ke internet).
- **Izin & Kontrol:** Matriks izin terpusat (`WORKSPACE`, suara, alarm, domain web), konfirmasi `y/n`, dan pencatatan ke `audit_logs` di SQLite.
- **Kampus & SPADA:** Ringkas catatan, draf, alarm/pengingat kuliah, serta alur SPADA manual (pengingat + buka halaman + konfirmasi manual, tanpa auto-submit kredensial).
- **Ramah Pemula (UI & Fungsi):** Mode Dasar (tanpa istilah teknis seperti `localhost`/`port`/`SQLite`, fokus chat + *quick prompt*) + Mode Lanjutan (toggle di *Settings*), *setup wizard*, dan *Test Connection*.
- **Standar Open Source:** Lisensi terbuka (MIT/Apache-2.0), `README.md` *quick start*, `.env.example`, kontrak API terbuka, skrip satu perintah, dan isolasi riwayat/sesi per pengguna.
- **Pondasi Inti:** Tetap bertumpu pada `config.py`, `guardrails.py`, `db.py`, `tools.py`, `cli.py`, dan `TEST/test_tools.py`.

## Peta Fase Kerja (0–5)
- **Fase 0:** Fondasi, `docs/WONDER_TARGET.md`, `.env.example`, `start-wonder.ps1`, isolasi dasar sesi.
- **Fase 1:** Sambungkan `POST /wonder` & `GET /history` ke modul inti + adapter LLM (online/lokal) + preset kepribadian.
- **Fase 2:** Matriks izin di *Settings*, gerbang konfirmasi `y/n`, `audit_logs`.
- **Fase 3:** Poles UI `wonder_app` (Mode Dasar + Mode Lanjutan, status koneksi, timestamp WIB, *empty state*).
- **Fase 4:** Workflow harian, alarm kuliah, alur aman SPADA.
- **Fase 5:** Suara dua arah (lokal / ElevenLabs) + jalur privat aman laptop/HP + build APK setelah stabil.