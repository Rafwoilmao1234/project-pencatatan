"""logic.py - Logika DompetPelajar (Python murni, TANPA Streamlit)."""

import csv
import io
import json
import math
from datetime import date, datetime, timedelta, timezone

KATEGORI = {
    "Pengeluaran": ["Makanan", "Transportasi", "Pendidikan", "Hiburan", "Pulsa & Internet", "Lainnya"],
    "Pemasukan": ["Uang Saku", "Hadiah", "Usaha", "Lainnya"],
}
MAKS_JUMLAH = 100_000_000


# ---------- Bantuan ----------
def hari_ini():
    """Tanggal hari ini menurut WIB (aman walau server memakai zona waktu lain)."""
    return datetime.now(timezone(timedelta(hours=7))).date()


def format_rupiah(angka):
    """15000 -> 'Rp15.000'."""
    tanda = "-" if angka < 0 else ""
    return f"{tanda}Rp{abs(int(angka)):,}".replace(",", ".")


# ---------- Penyimpanan file ----------
def muat_data(path):
    """Baca data dari file JSON."""
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def simpan_data(path, data):
    """Simpan data ke file JSON."""
    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2, ensure_ascii=False)


# ---------- Validasi ----------
def validasi_transaksi(tanggal, jenis, kategori, keterangan, jumlah):
    """Kembalikan daftar pesan kesalahan. Daftar kosong berarti data valid."""
    pesan = []
    if tanggal is None:
        pesan.append("Tanggal wajib diisi.")
    elif tanggal > hari_ini():
        pesan.append("Tanggal tidak boleh di masa depan.")
    if jenis not in KATEGORI:
        pesan.append("Pilih jenis transaksi.")
    elif kategori not in KATEGORI[jenis]:
        pesan.append("Pilih kategori yang sesuai.")
    if not keterangan or not keterangan.strip():
        pesan.append("Keterangan tidak boleh kosong.")
    elif len(keterangan.strip()) > 60:
        pesan.append("Keterangan maksimal 60 karakter.")
    pesan += validasi_nominal(jumlah, "Jumlah")
    return pesan


def validasi_nominal(angka, nama):
    """Nominal harus diisi, lebih dari 0, dan masuk akal."""
    if angka is None:
        return [f"{nama} wajib diisi."]
    if angka < 0:
        return [f"{nama} tidak boleh negatif."]
    if angka == 0:
        return [f"{nama} harus lebih dari 0."]
    if angka > MAKS_JUMLAH:
        return [f"{nama} maksimal {format_rupiah(MAKS_JUMLAH)}."]
    return []


def cek_saldo_cukup(daftar):
    """True jika total pengeluaran tidak melebihi total pemasukan."""
    return hitung_ringkasan(daftar)["saldo"] >= 0


# ---------- CRUD ----------
def cari_by_id(daftar, id_transaksi):
    """Cari satu transaksi. Kembalikan None jika tidak ditemukan."""
    for item in daftar:
        if item["id"] == id_transaksi:
            return item
    return None


def _buat_item(id_transaksi, tanggal, jenis, kategori, keterangan, jumlah):
    return {
        "id": id_transaksi,
        "tanggal": tanggal.isoformat(),
        "jenis": jenis,
        "kategori": kategori,
        "keterangan": keterangan.strip(),
        "jumlah": int(jumlah),
    }


def tambah_transaksi(daftar, tanggal, jenis, kategori, keterangan, jumlah):
    """CREATE. Hasil: (berhasil, daftar_baru, daftar_pesan)."""
    pesan = validasi_transaksi(tanggal, jenis, kategori, keterangan, jumlah)
    if pesan:
        return False, daftar, pesan
    id_baru = max((item["id"] for item in daftar), default=0) + 1
    baru = daftar + [_buat_item(id_baru, tanggal, jenis, kategori, keterangan, jumlah)]
    if jenis == "Pengeluaran" and not cek_saldo_cukup(baru):
        saldo = hitung_ringkasan(daftar)["saldo"]
        return False, daftar, [f"Saldo tidak cukup. Saldo saat ini {format_rupiah(saldo)}."]
    return True, baru, []


def ubah_transaksi(daftar, id_transaksi, tanggal, jenis, kategori, keterangan, jumlah):
    """UPDATE. Hasil: (berhasil, daftar_baru, daftar_pesan)."""
    if cari_by_id(daftar, id_transaksi) is None:
        return False, daftar, ["Data tidak ditemukan."]
    pesan = validasi_transaksi(tanggal, jenis, kategori, keterangan, jumlah)
    if pesan:
        return False, daftar, pesan
    revisi = _buat_item(id_transaksi, tanggal, jenis, kategori, keterangan, jumlah)
    baru = [revisi if item["id"] == id_transaksi else item for item in daftar]
    saldo_baru = hitung_ringkasan(baru)["saldo"]
    # Tolak hanya jika perubahan membuat saldo negatif DAN lebih buruk dari sebelumnya
    if saldo_baru < 0 and saldo_baru < hitung_ringkasan(daftar)["saldo"]:
        return False, daftar, ["Perubahan ditolak karena membuat saldo menjadi negatif."]
    return True, baru, []


def hapus_transaksi(daftar, id_transaksi):
    """DELETE. Hasil: (berhasil, daftar_baru, daftar_pesan)."""
    if cari_by_id(daftar, id_transaksi) is None:
        return False, daftar, ["Data tidak ditemukan."]
    return True, [item for item in daftar if item["id"] != id_transaksi], []


# ---------- Cari & filter ----------
def filter_transaksi(daftar, kata_kunci="", jenis="Semua", kategori="Semua", bulan="Semua"):
    """Cari (tidak peduli huruf besar/kecil) + filter, urut dari yang terbaru."""
    kunci = (kata_kunci or "").strip().casefold()
    hasil = []
    for item in daftar:
        teks = f"{item['keterangan']} {item['kategori']}".casefold()
        if kunci and kunci not in teks:
            continue
        if jenis != "Semua" and item["jenis"] != jenis:
            continue
        if kategori != "Semua" and item["kategori"] != kategori:
            continue
        if bulan != "Semua" and not item["tanggal"].startswith(bulan):
            continue
        hasil.append(item)
    return sorted(hasil, key=lambda x: (x["tanggal"], x["id"]), reverse=True)


def daftar_bulan(daftar):
    """Daftar bulan 'YYYY-MM' yang ada di data, terbaru dulu."""
    return sorted({item["tanggal"][:7] for item in daftar}, reverse=True)


# ---------- Ringkasan & grafik ----------
def hitung_ringkasan(daftar):
    """Total pemasukan, pengeluaran, dan saldo."""
    masuk = sum(x["jumlah"] for x in daftar if x["jenis"] == "Pemasukan")
    keluar = sum(x["jumlah"] for x in daftar if x["jenis"] == "Pengeluaran")
    return {"pemasukan": masuk, "pengeluaran": keluar, "saldo": masuk - keluar}


def pengeluaran_per_kategori(daftar, bulan="Semua"):
    """Contoh hasil: {'Makanan': 150000, ...}, urut dari terbesar."""
    total = {}
    for item in filter_transaksi(daftar, jenis="Pengeluaran", bulan=bulan):
        total[item["kategori"]] = total.get(item["kategori"], 0) + item["jumlah"]
    return dict(sorted(total.items(), key=lambda x: x[1], reverse=True))


def tren_saldo(daftar):
    """Saldo kumulatif per tanggal untuk grafik garis."""
    saldo = 0
    per_tanggal = {}
    for item in sorted(daftar, key=lambda x: x["tanggal"]):
        saldo += item["jumlah"] if item["jenis"] == "Pemasukan" else -item["jumlah"]
        per_tanggal[item["tanggal"]] = saldo
    return per_tanggal


# ---------- LOGIKA UTAMA 1: Peringatan Anggaran ----------
def status_anggaran(terpakai, batas):
    """Aman (< 80%), Waspada (80% - 100%), Lewat (> 100%)."""
    persen = terpakai / batas * 100
    if persen > 100:
        return "Lewat"
    if persen >= 80:
        return "Waspada"
    return "Aman"


def analisis_anggaran(daftar, anggaran, bulan):
    """Bandingkan pengeluaran bulan terpilih dengan batas tiap kategori."""
    terpakai = pengeluaran_per_kategori(daftar, bulan)
    hasil = []
    for kategori, batas in anggaran.items():
        pakai = terpakai.get(kategori, 0)
        hasil.append({
            "kategori": kategori,
            "terpakai": pakai,
            "batas": batas,
            "sisa": batas - pakai,
            "persen": pakai / batas * 100,
            "status": status_anggaran(pakai, batas),
        })
    return sorted(hasil, key=lambda x: x["persen"], reverse=True)


# ---------- LOGIKA UTAMA 2: Estimasi Target Tabungan ----------
def rata_tabungan_mingguan(daftar):
    """Rata-rata uang tersisa per minggu, dari transaksi pertama sampai terakhir.

    Rentang minimal 7 hari agar hasil tidak melonjak saat data masih sedikit.
    """
    if not daftar:
        return 0
    tanggal = [date.fromisoformat(x["tanggal"]) for x in daftar]
    jumlah_hari = max((max(tanggal) - min(tanggal)).days + 1, 7)
    return hitung_ringkasan(daftar)["saldo"] / jumlah_hari * 7


def estimasi_target(target, terkumpul, per_minggu, mulai=None):
    """Perkirakan berapa minggu lagi target tercapai.

    minggu = None berarti target tidak bisa tercapai dengan kecepatan saat ini.
    """
    terkumpul = max(terkumpul, 0)
    sisa = max(target - terkumpul, 0)
    progres = min(terkumpul / target, 1.0) if target > 0 else 0.0
    hasil = {"sisa": sisa, "progres": progres, "minggu": None, "tanggal": None}
    mulai = mulai or hari_ini()
    if sisa == 0:
        hasil.update(minggu=0, tanggal=mulai)
    elif per_minggu > 0:
        minggu = math.ceil(sisa / per_minggu)
        if minggu <= 520:  # lebih dari 10 tahun dianggap tidak realistis
            hasil.update(minggu=minggu, tanggal=mulai + timedelta(weeks=minggu))
    return hasil


# ---------- Ekspor ----------
def ke_csv(daftar):
    """Ubah daftar transaksi menjadi teks CSV."""
    kolom = ["id", "tanggal", "jenis", "kategori", "keterangan", "jumlah"]
    keluaran = io.StringIO()
    penulis = csv.DictWriter(keluaran, fieldnames=kolom)
    penulis.writeheader()
    for item in daftar:
        baris = dict(item)
        # Cegah teks dibaca sebagai rumus oleh Excel
        if baris["keterangan"].startswith(("=", "+", "-", "@")):
            baris["keterangan"] = "'" + baris["keterangan"]
        penulis.writerow(baris)
    return keluaran.getvalue()
