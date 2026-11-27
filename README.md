# 💰 DompetPelajar

Aplikasi pengelola uang saku dan target tabungan, dibuat dengan Python dan Streamlit.

## Rumusan Masalah
Aplikasi ini dibuat untuk **siswa** yang mengalami masalah **uang saku cepat habis tanpa tahu dipakai untuk apa, sehingga target tabungan sulit tercapai**.

## Cara Menjalankan
1. Pasang Python 3.10 atau lebih baru.
2. Buka terminal di folder proyek ini.
3. `pip install -r requirements.txt`
4. `streamlit run app.py`
5. Buka `http://localhost:8501`.

**Membuka di HP:** sambungkan HP dan laptop ke Wi-Fi yang sama, lalu buka alamat "Network URL" yang muncul di terminal. Firewall atau Wi-Fi sekolah bisa memblokirnya.

## Struktur Folder
| File | Fungsi |
|---|---|
| `app.py` | Tampilan Streamlit |
| `logic.py` | Logika Python murni (CRUD, filter, validasi, perhitungan) |
| `data.json` | 22 transaksi contoh, batas anggaran, dan target |
| `.streamlit/config.toml` | Warna tema |
| `requirements.txt` | Daftar library |

## Fitur dan 8 Kriteria Wajib
| # | Kriteria | Penerapan |
|---|---|---|
| 1 | Rumusan masalah | Tampil di aplikasi dan README |
| 2 | Pemisahan file | `app.py` dan `logic.py` |
| 3 | 2–3 tab | Catat, Kelola, Dashboard (`st.tabs`) |
| 4 | CRUD + cari/filter | Tambah, lihat, ubah, hapus; pencarian tidak peduli huruf besar/kecil |
| 5 | Logika utama | Peringatan anggaran dan estimasi target tabungan |
| 6 | Memori dan ekspor | `st.session_state`, `data.json`, unduh CSV dan JSON |
| 7 | Dashboard | Kartu `st.metric`, grafik batang dan garis |
| 8 | Validasi | Menolak input kosong, nol, negatif, saldo kurang; pesan jika data tidak ditemukan |

## Aturan Logika Utama
**Peringatan anggaran** (per kategori per bulan)
- Aman: terpakai di bawah 80%
- Waspada: 80% sampai 100%
- Lewat: di atas 100%

**Estimasi target**
- Dana terkumpul = saldo saat ini.
- Rata-rata per minggu = saldo ÷ jumlah hari dari transaksi pertama sampai terakhir (minimal 7) × 7.
- Minggu tersisa = (target − saldo) ÷ rata-rata per minggu, dibulatkan ke atas.

## Batasan
- Dibuat untuk **satu pengguna**. Jika dipasang online, semua pengunjung memakai `data.json` yang sama.
- Di hosting gratis seperti Streamlit Community Cloud, perubahan file bisa hilang saat server dimulai ulang. Unduh cadangan secara berkala.

## Catatan AI Log Pribadi
> Lengkapi dengan jujur sesuai pengalamanmu.

| Tanggal | Alat AI | Yang saya minta | Yang diberikan AI | Yang saya cek/ubah | Yang saya pelajari |
|---|---|---|---|---|---|
| 27-11-2026 | Claude | Aplikasi web Streamlit yang menarik, interaktif, ramah HP, sesuai 8 kriteria | Kode awal `app.py`, `logic.py`, `data.json`, tema, README | _(isi)_ | _(isi)_ |
| | | | | | |
