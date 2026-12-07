"""Menguji katalog indikator dan mesin skor terhadap angka yang disebut
sendiri oleh Pedoman Umum IGA 2026. Jalankan tanpa Django:

    python uji_skor.py
"""
from decimal import Decimal

from inovasi import iga

lolos = gagal = 0


def cek(nama, syarat, tambahan=""):
    global lolos, gagal
    if syarat:
        lolos += 1
        print(f"  OK   {nama}")
    else:
        gagal += 1
        print(f"  GAGAL {nama} {tambahan}")


print("\n== Struktur katalog ==")
nomor_spd = sorted({b[0] for b in iga.SPD})
cek("15 indikator SPD", len(nomor_spd) == 15, nomor_spd)
cek("20 baris skor SPD", len(iga.SPD) == 20, len(iga.SPD))
cek("20 indikator SID", len(iga.SID) == 20, len(iga.SID))
cek("SID bernomor 1 s.d. 20 (penomoran lokal; di IID bernomor 16-35)", [b[0] for b in iga.SID] == list(range(1, 21)))
cek("SPD (IID kabupaten) tetap bernomor 1 s.d. 15", sorted({b[0] for b in iga.SPD}) == list(range(1, 16)))
cek("SPO (IIPD) 6 indikator bernomor 1 s.d. 6", [b[0] for b in iga.SPO] == list(range(1, 7)))
cek("SPO punya 4 uraian skor", all(len(b[6]) == 4 for b in iga.SPO))
cek("uraian SPO tidak melebihi kolom 250 karakter", all(len(t) <= 250 for b in iga.SPO for t in b[6]))
cek("SPO tanpa indikator mandatori (juknis IIPD)", not any(b[5] for b in iga.SPO))
cek("bukti dukung tersedia untuk 6 SPO dan 20 SID", all(iga.panduan("spo", b[0]) for b in iga.SPO) and all(iga.panduan("sid", b[0]) for b in iga.SID))
cek("indikator 10 mengikuti redaksi IID (bukan juknis IIPD)", iga.SID[9][3] == "Sosialisasi Inovasi Daerah" and iga.SID[9][6][1] == "Konten media sosial atau pemberitaan milik pemda" and iga.SID[9][6][2] == "Media berita bukan milik pemerintah daerah")
cek("indikator 15 mengikuti redaksi IID (bukan juknis IIPD)", iga.SID[14][3] == "Layanan Terintegrasi" and iga.SID[14][6][0] == "Layanan berjalan terpisah atau independen" and iga.SID[14][6][2] == "Terintegrasi dengan unit organisasi lain")
cek("3 variabel SPD", len({b[2] for b in iga.SPD}) == 3, {b[2] for b in iga.SPD})
cek("5 variabel SID", len({b[2] for b in iga.SID}) == 5, {b[2] for b in iga.SID})
cek("setiap baris punya 3 parameter", all(len(b[6]) == 3 for b in iga.SPD + iga.SID))

print("\n== Skor maksimum (angka resmi pedoman) ==")
maks_spd = sum(iga.skor_baris(b[4], 3) for b in iga.SPD)
maks_sid = sum(iga.skor_baris(b[4], 3) for b in iga.SID)
cek("SPD maksimum 63", maks_spd == iga.MAKS_SPD, maks_spd)
cek("SID indikator maksimum 111", maks_sid == iga.MAKS_SID_INDIKATOR, maks_sid)
cek("Jumlah Inovasi maksimum 76",
    iga.skor_jumlah_inovasi(200, 6) == iga.MAKS_JUMLAH_INOVASI,
    iga.skor_jumlah_inovasi(200, 6))
cek("Total maksimum 250", maks_spd + maks_sid + iga.MAKS_JUMLAH_INOVASI == iga.MAKS_TOTAL)

print("\n== Proporsi aspek ==")
p_spd = maks_spd / iga.MAKS_TOTAL * 100
p_sid_ind = maks_sid / iga.MAKS_TOTAL * 100
p_jml = iga.MAKS_JUMLAH_INOVASI / iga.MAKS_TOTAL * 100
cek("SPD 25,20%", round(p_spd, 2) == Decimal("25.20"), p_spd)
cek("indikator SID 44,40%", round(p_sid_ind, 2) == Decimal("44.40"), p_sid_ind)
cek("Jumlah Inovasi 30,40%", round(p_jml, 2) == Decimal("30.40"), p_jml)

print("\n== Indikator wajib (mandatori) ==")
wajib_spd = [f"{b[0]}{b[1]}" for b in iga.SPD if b[5]]
wajib_sid = [b[3] for b in iga.SID if b[5]]
cek("10 indikator SPD wajib", len({f.rstrip('ab') for f in wajib_spd}) == 10,
    sorted({f.rstrip('ab') for f in wajib_spd}))
cek("5 indikator SID wajib", len(wajib_sid) == 5, wajib_sid)
cek("indikator SID wajib bernomor 1, 2, 17, 18, 20", [b[0] for b in iga.SID if b[5]] == [1, 2, 17, 18, 20])
cek("Regulasi, SDM, Kecepatan, Kemanfaatan, Video",
    set(wajib_sid) == {"Regulasi Inovasi Daerah",
                       "Ketersediaan dan peran SDM terhadap inovasi daerah",
                       "Kecepatan penciptaan inovasi", "Kemanfaatan inovasi",
                       "Video inovasi daerah"})

print("\n== Nilai sempurna ==")
sempurna = iga.hitung_indeks(maks_spd, [maks_sid] * 200, 6)
cek("indeks 100,00", sempurna["indeks"] == Decimal("100.00"), sempurna["indeks"])
cek("kategori Sangat Inovatif", sempurna["kategori"] == "Sangat Inovatif")

print("\n== Aturan 6 dari 6 urusan wajib pelayanan dasar ==")
cukup = iga.hitung_indeks(40, [70] * 20, 6)
kurang = iga.hitung_indeks(40, [70] * 20, 5)
cek("6 urusan: skor jumlah inovasi terhitung", cukup["skor_jumlah_inovasi"] > 0)
cek("5 urusan: skor jumlah inovasi nol", kurang["skor_jumlah_inovasi"] == 0)
selisih = cukup["indeks"] - kurang["indeks"]
cek("kehilangan lebih dari 3 poin indeks", selisih > 3, f"selisih {selisih}")
print(f"       20 inovasi, 5 urusan yandas: {kurang['indeks']} ({kurang['kategori']})")
print(f"       20 inovasi, 6 urusan yandas: {cukup['indeks']} ({cukup['kategori']})")

print("\n== Pembagi MAX(14, n) ==")
delapan = iga.hitung_indeks(40, [80] * 8, 6)
empat_belas = iga.hitung_indeks(40, [80] * 14, 6)
cek("8 inovasi tetap dibagi 14", delapan["pembagi"] == 14, delapan["pembagi"])
cek("15 inovasi dibagi 15", iga.hitung_indeks(40, [80] * 15, 6)["pembagi"] == 15)
cek("6 kursi kosong terdeteksi", delapan["kursi_kosong"] == 6, delapan["kursi_kosong"])
cek("14 inovasi lebih tinggi dari 8", empat_belas["indeks"] > delapan["indeks"])
print(f"       8 inovasi bermutu 80: {delapan['indeks']}")
print(f"      14 inovasi bermutu 80: {empat_belas['indeks']}")

print("\n== Nilai tambah satu inovasi ==")
naik_ke_9 = iga.potensi_tambahan(40, [80] * 8, 6, 80)
naik_ke_21 = iga.potensi_tambahan(40, [80] * 20, 6, 80)
cek("menambah inovasi ke-9 menaikkan indeks", naik_ke_9 > 0, naik_ke_9)
cek("tambahan di bawah 14 lebih besar dampaknya", naik_ke_9 > naik_ke_21,
    f"{naik_ke_9} vs {naik_ke_21}")
print(f"       inovasi ke-9  : +{naik_ke_9} poin indeks")
print(f"       inovasi ke-21 : +{naik_ke_21} poin indeks")

print("\n== IIPD: angka maksimum (juknis IIPD, adaptasi IID) ==")
maks_spo = sum(iga.skor_baris(b[4], 4, 4) for b in iga.SPO)
cek("SPO maksimum 24 (6 indikator x skor 4)", maks_spo == iga.MAKS_SPO_MENTAH == 24, maks_spo)
cek("skor SPO tidak melewati 4, SID tidak melewati 3",
    iga.skor_baris("1", 9, 4) == 4 and iga.skor_baris("1", 9) == 3 and iga.skor_baris("1", 4) == 3)
cek("Jumlah Inovasi IIPD: 10 inovasi x 7,6 = 76", iga.skor_jumlah_inovasi_iipd(10) == iga.MAKS_JUMLAH_INOVASI_IIPD == 76)
cek("bobot 7,6 per inovasi dan batas 10", iga.BOBOT_JUMLAH_INOVASI_IIPD == Decimal("7.6") and iga.BATAS_INOVASI_IIPD == 10)
cek("inovasi ke-11 tidak menambah skor Jumlah Inovasi", iga.skor_jumlah_inovasi_iipd(11) == iga.skor_jumlah_inovasi_iipd(200) == 76)
cek("SIPD maksimum 187 (111 + 76)", maks_sid + iga.MAKS_JUMLAH_INOVASI_IIPD == iga.MAKS_SIPD == 187)
cek("bobot SPO 25,2% dan SIPD 74,8% berjumlah 100%", iga.BOBOT_SPO + iga.BOBOT_SIPD == 100)

print("\n== IIPD: tanpa syarat 6 urusan pelayanan dasar ==")
sempurna_iipd = iga.hitung_iipd(24, [111] * 10)
cek("nilai sempurna 100,00", sempurna_iipd["indeks"] == Decimal("100.00"), sempurna_iipd["indeks"])
cek("nilai sempurna: Sangat Inovatif", sempurna_iipd["kategori"] == "Sangat Inovatif")
cek("Jumlah Inovasi tetap terhitung (tidak ada syarat yandas)", sempurna_iipd["skor_jumlah_inovasi"] == 76)
cek("fungsi IIPD tidak menerima parameter urusan yandas", "yandas" not in str(iga.hitung_iipd.__code__.co_varnames))

print("\n== IIPD: pembagi MAX(2, n) ==")
nol = iga.hitung_iipd(0, [])
satu = iga.hitung_iipd(0, [80])
dua = iga.hitung_iipd(0, [80, 80])
tiga = iga.hitung_iipd(0, [80, 80, 80])
cek("tanpa inovasi tidak pecah oleh pembagi nol: rata 0 dan IIPD 0", nol["rata_kematangan"] == 0 and nol["indeks"] == 0)
cek("1 inovasi tetap dibagi 2", satu["pembagi"] == 2 and satu["rata_kematangan"] == Decimal("40.00"), (satu["pembagi"], satu["rata_kematangan"]))
cek("2 inovasi dibagi 2", dua["pembagi"] == 2 and dua["rata_kematangan"] == Decimal("80.00"))
cek("3 inovasi dibagi 3 (n melewati batas minimum)", tiga["pembagi"] == 3 and tiga["rata_kematangan"] == Decimal("80.00"))
cek("kursi kosong: 0 inovasi 2, 1 inovasi 1, 2 inovasi 0",
    (nol["kursi_kosong"], satu["kursi_kosong"], dua["kursi_kosong"]) == (2, 1, 0))
cek("pembagi memakai SEMUA inovasi Penerapan, bukan dibatasi 10",
    iga.hitung_iipd(0, [111] * 12)["pembagi"] == 12 and iga.hitung_iipd(0, [111] * 12)["jumlah_inovasi_dihitung"] == 10)
cek("Jumlah Inovasi terhitung dari n, bukan dari pembagi: 1 inovasi = 7,6",
    satu["skor_jumlah_inovasi"] == Decimal("7.60"), satu["skor_jumlah_inovasi"])
cek("2 inovasi lebih tinggi dari 1 inovasi bermutu sama", dua["indeks"] > satu["indeks"])
print(f"       1 inovasi bermutu 80: {satu['indeks']}   2 inovasi: {dua['indeks']}   3 inovasi: {tiga['indeks']}")

print("\n== IIPD: rumus IIPD = SPO x 25,2% + SIPD x 74,8% ==")
# SPO 18/24 -> 75. Tiga inovasi 60, 80, 100: jumlah 240 / MAX(2, 3) = 80; + 3 x 7,6 = 22,8 -> 102,8
# SIPD = 102,8 / 187 x 100 = 54,97; IIPD = 75 x 0,252 + 54,9733 x 0,748 = 18,9 + 41,12 = 60,02
tangan = iga.hitung_iipd(18, [60, 80, 100])
cek("skor SPO 75,00 (18 / 24 x 100)", tangan["skor_spd"] == Decimal("75.00"), tangan["skor_spd"])
cek("rata kematangan 80,00 (240 / 3)", tangan["rata_kematangan"] == Decimal("80.00"), tangan["rata_kematangan"])
cek("SIPD mentah 102,80 dan skor SIPD 54,97", tangan["skor_sipd_mentah"] == Decimal("102.80") and tangan["skor_sipd"] == Decimal("54.97"))
cek("IIPD 60,02 dan kategori Inovatif", tangan["indeks"] == Decimal("60.02") and tangan["kategori"] == "Inovatif", (tangan["indeks"], tangan["kategori"]))
# satu inovasi bermutu 60 saja: rata = 60 / 2 = 30 (bukan 60)
dibagi_dua = iga.hitung_iipd(0, [60])
cek("1 inovasi bermutu 60 dibagi 2 -> rata 30,00", dibagi_dua["rata_kematangan"] == Decimal("30.00"), dibagi_dua["rata_kematangan"])
cek("SPO penuh tanpa inovasi = 25,20", iga.hitung_iipd(24, [])["indeks"] == Decimal("25.20"))

print("\n== Ambang kategori ==")
cek("65,01 Sangat Inovatif", iga.kategori("65.01") == "Sangat Inovatif")
cek("65,00 Inovatif", iga.kategori("65.00") == "Inovatif")
cek("40,00 Kurang Inovatif", iga.kategori("40.00") == "Kurang Inovatif")
cek("0 Tidak Dapat Dinilai", iga.kategori("0") == "Tidak Dapat Dinilai")

print("\n== Kategori IIPD (juknis IIPD, lima kategori; terpisah dari kategori IID) ==")
for nilai, nama in (("0.00", "Belum Berkembang"), ("20.00", "Belum Berkembang"), ("20.01", "Kurang Inovatif"),
                    ("40.00", "Kurang Inovatif"), ("40.01", "Cukup Inovatif"), ("60.00", "Cukup Inovatif"),
                    ("60.01", "Inovatif"), ("80.00", "Inovatif"), ("80.01", "Sangat Inovatif"),
                    ("100.00", "Sangat Inovatif")):
    cek(f"IIPD {nilai} -> {nama}", iga.kategori_iipd(nilai) == nama, iga.kategori_iipd(nilai))
cek("kategori IIPD dinilai pada angka yang tampil: 20,004 -> Belum Berkembang", iga.kategori_iipd("20.004") == "Belum Berkembang")
cek("kategori IIPD dinilai pada angka yang tampil: 20,005 -> Kurang Inovatif", iga.kategori_iipd("20.005") == "Kurang Inovatif")
cek("lima kategori IIPD", len(iga.DAFTAR_KATEGORI_IIPD) == 5, iga.DAFTAR_KATEGORI_IIPD)
cek("kategori IID kabupaten tidak berubah: 65,01 tetap Sangat Inovatif, 40,01 tetap Inovatif", iga.kategori("65.01") == "Sangat Inovatif" and iga.kategori("40.01") == "Inovatif")
cek("pembulatan setengah ke atas (2,675 -> 2,68)", iga.bulatkan("2.675") == Decimal("2.68"))

print("\n== Klasifikasi kematangan per inovasi (skor SID 0-111) ==")
cek("0 danger", iga.klasifikasi_kematangan(0) == "danger")
cek("65 danger (batas bawah tetap danger)", iga.klasifikasi_kematangan(65) == "danger")
cek("65.5 warning (tepat di atas batas danger)", iga.klasifikasi_kematangan("65.5") == "warning")
cek("66 warning", iga.klasifikasi_kematangan(66) == "warning")
cek("84 warning (batas atas tetap warning)", iga.klasifikasi_kematangan(84) == "warning")
cek("84.5 hijau (tepat di atas batas warning)", iga.klasifikasi_kematangan("84.5") == "hijau")
cek("85 hijau", iga.klasifikasi_kematangan(85) == "hijau")
cek("111 hijau (skor maksimum)", iga.klasifikasi_kematangan(111) == "hijau")

print(f"\n{'=' * 46}\n  {lolos} lolos, {gagal} gagal\n{'=' * 46}\n")
raise SystemExit(1 if gagal else 0)
