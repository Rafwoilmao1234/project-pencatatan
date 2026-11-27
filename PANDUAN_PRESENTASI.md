# Panduan Presentasi (untuk belajar, tidak wajib dikumpulkan)

## Alur demo (±4 menit)
1. Bacakan rumusan masalah.
2. **Catat:** pilih Pengeluaran > Hiburan, tekan tombol nominal cepat, tunjukkan pratinjau anggaran.
3. Kosongkan keterangan lalu simpan, tunjukkan pesan error. Coba juga angka negatif.
4. Isi dengan benar, lalu simpan.
5. **Kelola:** cari `BAKSO` (huruf besar tetap ketemu), cari `zzz` (data tidak ditemukan), ubah dan hapus data.
6. **Dashboard:** peringatan anggaran, grafik, geser simulasi tabungan, unduh cadangan.

## Cara kerja kode
- **Alur:** pengguna mengisi widget → `app.py` memanggil fungsi di `logic.py` → fungsi mengembalikan hasil → data disimpan → tampilan dimuat ulang.
- **Mengapa `session_state`?** Streamlit menjalankan ulang seluruh skrip setiap ada interaksi. `session_state` menyimpan nilai antar-run selama sesi masih terbuka. Penyimpanan permanen memakai `data.json`.
- **Mengapa dipisah 2 file?** Logika bisa diuji tanpa tampilan dan kode lebih rapi.
- **`versi_form`:** angka ini bagian dari `key` widget. Saat dinaikkan, Streamlit menganggapnya widget baru, sehingga form kosong lagi.
- **`st.rerun()`:** memuat ulang agar saldo dan grafik langsung terbaru.
- **`html.escape`:** mencegah teks dari pengguna dibaca sebagai kode HTML.
- **Mobile:** CSS `@media (max-width: 640px)` mengatur tampilan layar kecil.

## Latihan tanya jawab
1. **Di mana CRUD?** `tambah_transaksi`, `filter_transaksi`, `ubah_transaksi`, `hapus_transaksi`.
2. **Bagaimana ID dibuat?** ID terbesar yang ada ditambah 1.
3. **Mengapa pencarian tidak peduli huruf besar/kecil?** Kata kunci dan teks sama-sama diubah dengan `casefold()`.
4. **Apa arti `math.ceil`?** Pembulatan ke atas. Contoh: 4,2 minggu menjadi 5 minggu.
5. **Apa kelemahan aplikasi ini?** Satu pengguna, belum ada login, dan estimasi hanya berdasarkan pola masa lalu.

## Tantangan agar kamu paham
Coba ubah batas "Waspada" dari 80% menjadi 75%, atau tambahkan kategori baru, lalu catat di AI Log.
