"""app.py - Antarmuka Streamlit DompetPelajar. Jalankan: streamlit run app.py"""

import html
import json
from datetime import date
from pathlib import Path

import pandas as pd
import streamlit as st

import logic

FILE_DATA = Path(__file__).parent / "data.json"
NAMA_BULAN = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli",
              "Agustus", "September", "Oktober", "November", "Desember"]
IKON = {"Makanan": "🍜", "Transportasi": "🛵", "Pendidikan": "📚", "Hiburan": "🎮",
        "Pulsa & Internet": "📶", "Uang Saku": "💵", "Hadiah": "🎁", "Usaha": "🛍️",
        "Lainnya": "📦"}

st.set_page_config(page_title="DompetPelajar", page_icon="💰", layout="centered")

# ---------- Gaya tampilan (termasuk khusus layar HP) ----------
st.markdown("""
<style>
.block-container {max-width: 820px; padding-top: 3.5rem; padding-bottom: 3rem;}
.hero {background: linear-gradient(135deg, #4F46E5, #7C3AED 55%, #DB2777);
       color: white; border-radius: 22px; padding: 22px; margin-bottom: 14px;
       box-shadow: 0 10px 28px rgba(79,70,229,.28);}
.hero small {opacity: .9;}
.hero .judul {font-size: 1.65rem; font-weight: 800;}
.hero .saldo {font-size: 2.1rem; font-weight: 800; margin-top: 10px;}
[data-testid="stMetric"] {background: white; border: 1px solid #E5E7F2; border-radius: 16px;
       padding: 12px 14px; box-shadow: 0 3px 10px rgba(30,27,58,.05);}
[data-testid="stMetricValue"] {font-size: 1.35rem;}
.stTabs [data-baseweb="tab-list"] {gap: 6px;}
.stTabs [data-baseweb="tab"] {flex: 1; justify-content: center; min-height: 46px;
       background: #EEF0FA; border-radius: 12px; padding: 0 8px;}
.stTabs [aria-selected="true"] {background: #E0DEFF; font-weight: 700;}
.stButton button, .stDownloadButton button {min-height: 46px; border-radius: 12px; font-weight: 600;}
.kartu {display: flex; align-items: center; gap: 12px; background: white; color: #1E1B3A;
       border: 1px solid #E5E7F2; border-radius: 14px; padding: 11px 13px; margin-bottom: 8px;}
.kartu .ikon {font-size: 1.5rem;}
.kartu .isi {flex: 1; min-width: 0; overflow-wrap: anywhere;}
.kartu .isi small {color: #6B6A85;}
.kartu .nilai {font-weight: 700; white-space: nowrap;}
.masuk {color: #047857;} .keluar {color: #BE123C;}
@media (max-width: 640px) {
  .block-container {padding-left: .8rem; padding-right: .8rem;}
  .hero {padding: 18px;} .hero .saldo {font-size: 1.8rem;}
  /* Kartu metrik dan tombol nominal tampil 2 kolom di HP */
  .st-key-metrik [data-testid="stHorizontalBlock"],
  .st-key-cepat [data-testid="stHorizontalBlock"] {flex-direction: row; flex-wrap: wrap; gap: .5rem;}
  .st-key-metrik [data-testid="stColumn"],
  .st-key-cepat [data-testid="stColumn"] {min-width: calc(50% - .5rem); flex: 1 1 calc(50% - .5rem);}
  /* Ukuran 16px mencegah iPhone zoom otomatis saat mengetik */
  input {font-size: 16px !important;}
}
</style>
""", unsafe_allow_html=True)

# ---------- Memori aplikasi (session_state) ----------
if "data" not in st.session_state:
    try:
        st.session_state.data = logic.muat_data(FILE_DATA)
    except (OSError, json.JSONDecodeError):
        st.error("File data.json tidak ditemukan atau rusak. Periksa file tersebut, lalu muat ulang.")
        st.stop()
st.session_state.setdefault("versi_form", 0)    # dinaikkan untuk mengosongkan form tambah
st.session_state.setdefault("versi_data", 0)    # dinaikkan untuk menyegarkan form edit

data = st.session_state.data


def simpan():
    """Simpan permanen ke data.json."""
    st.session_state.versi_data += 1
    try:
        logic.simpan_data(FILE_DATA, st.session_state.data)
    except OSError:
        st.session_state.gagal_simpan = True


def selesai(pesan):
    """Simpan, siapkan notifikasi, lalu muat ulang tampilan."""
    simpan()
    st.session_state.notifikasi = pesan
    st.rerun()


def isi_nominal(kunci, nilai):
    st.session_state[kunci] = nilai


def label_bulan(kode):
    if kode == "Semua":
        return "Semua bulan"
    tahun, bulan = kode.split("-")
    return f"{NAMA_BULAN[int(bulan) - 1]} {tahun}"


def label_tanggal(tgl):
    return f"{tgl.day} {NAMA_BULAN[tgl.month - 1]} {tgl.year}"


def tampil_kartu(item):
    masuk = item["jenis"] == "Pemasukan"
    st.markdown(
        f'<div class="kartu"><div class="ikon">{IKON.get(item["kategori"], "📦")}</div>'
        f'<div class="isi"><b>{html.escape(item["keterangan"])}</b><br>'
        f'<small>{html.escape(item["kategori"])} · {label_tanggal(date.fromisoformat(item["tanggal"]))}</small></div>'
        f'<div class="nilai {"masuk" if masuk else "keluar"}">{"+" if masuk else "−"}'
        f'{logic.format_rupiah(item["jumlah"])}</div></div>',
        unsafe_allow_html=True,
    )


if "notifikasi" in st.session_state:
    st.toast(st.session_state.pop("notifikasi"), icon="✅")
if st.session_state.pop("gagal_simpan", False):
    st.warning("Perubahan tersimpan sementara, tetapi gagal ditulis ke data.json.")

# ---------- Header ----------
total = logic.hitung_ringkasan(data["transaksi"])
st.markdown(
    '<div class="hero"><div class="judul">💰 DompetPelajar</div>'
    '<small>Catat uangmu, jaga anggaran, capai targetmu.</small>'
    f'<div class="saldo">{logic.format_rupiah(total["saldo"])}</div>'
    '<small>Saldo saat ini</small></div>',
    unsafe_allow_html=True,
)
st.info("**Aplikasi ini dibuat untuk siswa** yang mengalami masalah **uang saku cepat habis "
        "tanpa tahu dipakai untuk apa, sehingga target tabungan sulit tercapai.**", icon="🎯")
if total["saldo"] < 0:
    st.error("Saldo negatif. Periksa kembali catatan pemasukan dan pengeluaranmu.")

tab_catat, tab_kelola, tab_dashboard = st.tabs(["➕ Catat", "📋 Kelola", "📊 Dashboard"])

# ================= TAB 1: CATAT =================
with tab_catat:
    st.subheader("Catat transaksi baru")
    v = st.session_state.versi_form
    jenis = st.radio("Jenis", list(logic.KATEGORI), horizontal=True, key=f"jenis_{v}")
    kategori = st.selectbox("Kategori", logic.KATEGORI[jenis], key=f"kategori_{jenis}_{v}",
                            format_func=lambda k: f"{IKON[k]} {k}")

    kunci_jumlah = f"jumlah_{v}"
    st.caption("Pilih cepat nominal, atau ketik sendiri:")
    with st.container(key="cepat"):
        for kolom, nilai in zip(st.columns(4), [5000, 10000, 20000, 50000]):
            kolom.button(logic.format_rupiah(nilai), key=f"cepat_{nilai}", width="stretch",
                         on_click=isi_nominal, args=(kunci_jumlah, nilai))
    jumlah = st.number_input("Jumlah (Rp)", value=None, step=1000, format="%d",
                             placeholder="Contoh: 15000", key=kunci_jumlah)
    keterangan = st.text_input("Keterangan", max_chars=60, placeholder="Contoh: Nasi goreng kantin",
                               key=f"ket_{v}")
    tanggal = st.date_input("Tanggal", value=logic.hari_ini(), max_value=logic.hari_ini(),
                            format="DD/MM/YYYY", key=f"tgl_{v}")

    # Pratinjau: peringatkan SEBELUM transaksi disimpan
    batas = data["anggaran"].get(kategori)
    if jenis == "Pengeluaran" and batas and jumlah and jumlah > 0 and tanggal:
        bulan_ini = tanggal.strftime("%Y-%m")
        pakai = logic.pengeluaran_per_kategori(data["transaksi"], bulan_ini).get(kategori, 0) + jumlah
        status = logic.status_anggaran(pakai, batas)
        teks = (f"Jika disimpan, anggaran {kategori} {label_bulan(bulan_ini)} terpakai "
                f"{logic.format_rupiah(pakai)} dari {logic.format_rupiah(batas)}.")
        {"Aman": st.success, "Waspada": st.warning, "Lewat": st.error}[status](teks)

    if st.button("💾 Simpan transaksi", type="primary", width="stretch"):
        berhasil, baru, pesan = logic.tambah_transaksi(
            data["transaksi"], tanggal, jenis, kategori, keterangan, jumlah)
        if berhasil:
            data["transaksi"] = baru
            st.session_state.versi_form += 1
            selesai("Transaksi berhasil disimpan!")
        for p in pesan:
            st.error(p)

    st.markdown("##### 🕒 Transaksi terbaru")
    terbaru = logic.filter_transaksi(data["transaksi"])[:3]
    if not terbaru:
        st.caption("Belum ada transaksi.")
    for item in terbaru:
        tampil_kartu(item)

# ================= TAB 2: KELOLA (CRUD + CARI) =================
with tab_kelola:
    st.subheader("Riwayat transaksi")
    kata = st.text_input("🔍 Cari", placeholder="Ketik keterangan atau kategori, lalu tekan Enter")
    with st.expander("⚙️ Filter"):
        f_jenis = st.selectbox("Filter jenis", ["Semua"] + list(logic.KATEGORI))
        semua_kategori = list(dict.fromkeys(sum(logic.KATEGORI.values(), [])))
        f_kategori = st.selectbox("Filter kategori", ["Semua"] + semua_kategori)
        f_bulan = st.selectbox("Filter bulan", ["Semua"] + logic.daftar_bulan(data["transaksi"]),
                               format_func=label_bulan)
    hasil = logic.filter_transaksi(data["transaksi"], kata, f_jenis, f_kategori, f_bulan)

    if not hasil:
        st.warning("Data tidak ditemukan. Coba kata kunci atau filter lain.")
    else:
        ringkas = logic.hitung_ringkasan(hasil)
        st.caption(f"{len(hasil)} transaksi · Masuk {logic.format_rupiah(ringkas['pemasukan'])} · "
                   f"Keluar {logic.format_rupiah(ringkas['pengeluaran'])}")
        with st.container(height=380):
            for item in hasil:
                tampil_kartu(item)
        st.download_button("⬇️ Unduh hasil (CSV)", logic.ke_csv(hasil),
                           "transaksi.csv", "text/csv", width="stretch")

        st.markdown("##### ✏️ Ubah atau hapus")
        peta = {x["id"]: x for x in hasil}
        id_pilih = st.selectbox(
            "Pilih transaksi", list(peta),
            format_func=lambda i: f"#{i} · {peta[i]['keterangan']} · {logic.format_rupiah(peta[i]['jumlah'])}")
        lama = peta[id_pilih]
        k = f"{id_pilih}_{st.session_state.versi_data}"

        with st.expander("Ubah data"):
            e_jenis = st.radio("Jenis transaksi", list(logic.KATEGORI), horizontal=True,
                               index=list(logic.KATEGORI).index(lama["jenis"]), key=f"ej_{k}")
            pilihan = logic.KATEGORI[e_jenis]
            e_kategori = st.selectbox(
                "Kategori transaksi", pilihan, key=f"ek_{k}_{e_jenis}",
                index=pilihan.index(lama["kategori"]) if lama["kategori"] in pilihan else 0)
            e_ket = st.text_input("Keterangan transaksi", lama["keterangan"], max_chars=60, key=f"et_{k}")
            e_jumlah = st.number_input("Nominal (Rp)", value=lama["jumlah"], step=1000,
                                       format="%d", key=f"en_{k}")
            e_tgl = st.date_input("Tanggal transaksi", date.fromisoformat(lama["tanggal"]),
                                  format="DD/MM/YYYY", key=f"ed_{k}")
            if st.button("Simpan perubahan", type="primary", width="stretch", key=f"ubah_{k}"):
                berhasil, baru, pesan = logic.ubah_transaksi(
                    data["transaksi"], id_pilih, e_tgl, e_jenis, e_kategori, e_ket, e_jumlah)
                if berhasil:
                    data["transaksi"] = baru
                    selesai("Perubahan disimpan.")
                for p in pesan:
                    st.error(p)

        with st.expander("Hapus data"):
            yakin = st.checkbox("Saya yakin ingin menghapus transaksi ini", key=f"yakin_{k}")
            if st.button("🗑️ Hapus transaksi", width="stretch", key=f"hapus_{k}"):
                if not yakin:
                    st.warning("Centang kotak konfirmasi terlebih dahulu.")
                else:
                    berhasil, baru, pesan = logic.hapus_transaksi(data["transaksi"], id_pilih)
                    if berhasil:
                        data["transaksi"] = baru
                        selesai("Transaksi dihapus.")
                    for p in pesan:
                        st.error(p)

# ================= TAB 3: DASHBOARD =================
with tab_dashboard:
    daftar_pilihan = logic.daftar_bulan(data["transaksi"]) or [logic.hari_ini().strftime("%Y-%m")]
    bulan = st.selectbox("📅 Pilih bulan", daftar_pilihan, format_func=label_bulan)
    per_bulan = logic.filter_transaksi(data["transaksi"], bulan=bulan)
    r = logic.hitung_ringkasan(per_bulan)
    analisis = logic.analisis_anggaran(data["transaksi"], data["anggaran"], bulan)
    jumlah_lewat = sum(a["status"] == "Lewat" for a in analisis)

    with st.container(key="metrik"):
        m = st.columns(4)
        m[0].metric("Pemasukan", logic.format_rupiah(r["pemasukan"]))
        m[1].metric("Pengeluaran", logic.format_rupiah(r["pengeluaran"]))
        m[2].metric("Selisih", logic.format_rupiah(r["saldo"]))
        m[3].metric("Lewat batas", f"{jumlah_lewat} kategori")

    st.markdown("##### 🚨 Peringatan anggaran")
    ada_masalah = False
    for a in analisis:
        if a["status"] == "Lewat":
            ada_masalah = True
            st.error(f"**{a['kategori']}** melewati batas sebesar {logic.format_rupiah(-a['sisa'])}.")
        elif a["status"] == "Waspada":
            ada_masalah = True
            st.warning(f"**{a['kategori']}** hampir habis. Sisa {logic.format_rupiah(a['sisa'])}.")
    if not ada_masalah:
        st.success("Semua anggaran masih aman. Pertahankan! 🎉")

    with st.expander("Lihat pemakaian tiap kategori"):
        for a in analisis:
            st.progress(min(a["persen"] / 100, 1.0),
                        text=f"{IKON.get(a['kategori'], '📦')} {a['kategori']}: "
                             f"{logic.format_rupiah(a['terpakai'])} / "
                             f"{logic.format_rupiah(a['batas'])} ({a['persen']:.0f}%)")

    with st.expander("⚙️ Atur batas anggaran bulanan"):
        kat = st.selectbox("Kategori anggaran", list(data["anggaran"]))
        batas_baru = st.number_input("Batas per bulan (Rp)", value=data["anggaran"][kat],
                                     step=5000, format="%d",
                                     key=f"batas_{kat}_{st.session_state.versi_data}")
        if st.button("Simpan batas", width="stretch"):
            pesan = logic.validasi_nominal(batas_baru, "Batas anggaran")
            if pesan:
                st.error(pesan[0])
            else:
                data["anggaran"][kat] = int(batas_baru)
                selesai("Batas anggaran diperbarui.")

    st.markdown("##### 📊 Pengeluaran per kategori")
    per_kategori = logic.pengeluaran_per_kategori(data["transaksi"], bulan)
    if per_kategori:
        df = pd.DataFrame({"Kategori": list(per_kategori), "Rupiah": list(per_kategori.values())})
        st.bar_chart(df, x="Kategori", y="Rupiah", color="#7C3AED", horizontal=True)
    else:
        st.caption("Belum ada pengeluaran di bulan ini.")

    st.markdown("##### 📈 Perkembangan saldo (semua waktu)")
    tren = logic.tren_saldo(data["transaksi"])
    if tren:
        df_tren = pd.DataFrame({"Tanggal": pd.to_datetime(list(tren)), "Saldo": list(tren.values())})
        st.line_chart(df_tren, x="Tanggal", y="Saldo", color="#DB2777")
    else:
        st.caption("Belum ada data.")

    # ---------- Target tabungan ----------
    st.divider()
    st.subheader("🎯 Target tabungan")
    target = data["target"]
    rata = logic.rata_tabungan_mingguan(data["transaksi"])
    est = logic.estimasi_target(target["nominal"], total["saldo"], rata)
    st.progress(est["progres"], text=f"{target['nama']}: {est['progres']:.0%} dari "
                                     f"{logic.format_rupiah(target['nominal'])}")
    t1, t2 = st.columns(2)
    t1.metric("Masih kurang", logic.format_rupiah(est["sisa"]))
    t2.metric("Rata-rata sisa per minggu", logic.format_rupiah(round(rata)))

    if est["sisa"] == 0:
        st.success("Selamat, saldomu sudah cukup untuk target ini! 🏆")
        if st.button("🎈 Rayakan", width="stretch"):
            st.balloons()
    elif est["minggu"] is None:
        st.warning("Dengan pola saat ini, target belum bisa diperkirakan. Kurangi pengeluaran dulu.")
    else:
        st.info(f"Perkiraan tercapai **{est['minggu']} minggu lagi**, "
                f"sekitar **{label_tanggal(est['tanggal'])}**.")

    if est["sisa"] > 0:
        st.markdown("**🔮 Simulasi: bagaimana jika aku menabung...**")
        nabung = st.slider("Tabungan per minggu (Rp)", 10000, 300000, 50000, 5000, format="%d")
        sim = logic.estimasi_target(target["nominal"], total["saldo"], nabung)
        if sim["minggu"] is None:
            st.warning("Terlalu lama. Coba naikkan nominal tabungan.")
        else:
            st.success(f"Dengan {logic.format_rupiah(nabung)} per minggu, target tercapai dalam "
                       f"**{sim['minggu']} minggu** ({label_tanggal(sim['tanggal'])}).")

    with st.expander("✏️ Ubah target"):
        nama_baru = st.text_input("Nama target", target["nama"], max_chars=40)
        nominal_baru = st.number_input("Nominal target (Rp)", value=target["nominal"],
                                       step=50000, format="%d")
        if st.button("Simpan target", width="stretch"):
            pesan = logic.validasi_nominal(nominal_baru, "Nominal target")
            if not nama_baru.strip():
                pesan.insert(0, "Nama target tidak boleh kosong.")
            if pesan:
                for p in pesan:
                    st.error(p)
            else:
                data["target"] = {"nama": nama_baru.strip(), "nominal": int(nominal_baru)}
                selesai("Target diperbarui.")

    st.divider()
    st.download_button("📦 Unduh cadangan semua data (JSON)",
                       json.dumps(data, indent=2, ensure_ascii=False),
                       "cadangan_dompet.json", "application/json", width="stretch")
