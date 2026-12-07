"""Uji kontrak antara API dan antarmuka.

Setiap kolom yang dibaca berkas .jsx harus benar-benar ada di respons API.
Ini yang biasanya jebol saat backend berubah tetapi frontend belum ikut.

    DEBUG=1 SECRET_KEY=... ALLOWED_HOSTS=localhost,testserver python uji_kontrak.py
"""
import os
from datetime import date

import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "simonda.settings")
django.setup()

from django.test import Client  # noqa: E402

from inovasi.models import OPD, Indikator, Inovasi, NilaiSPO, Periode, User  # noqa: E402

c = Client()
lolos = gagal = 0
SANDI = "RahasiaKuat2026"


def cek(nama, syarat, tambahan=""):
    global lolos, gagal
    if syarat:
        lolos += 1
        print(f"  OK   {nama}")
    else:
        gagal += 1
        print(f"  GAGAL {nama} {tambahan}")


def punya(nama, obj, kolom):
    """obj harus memuat semua kolom yang dipakai antarmuka."""
    hilang = [k for k in kolom if k not in obj]
    cek(nama, not hilang, f"kolom hilang: {hilang}")


def kepala(t):
    return {"HTTP_AUTHORIZATION": f"Bearer {t}"}


print("\n== Menyiapkan data ==")
periode = Periode.objects.get(aktif=True)
periode.window_buka, periode.window_tutup = date(2027, 6, 1), date(2027, 8, 31)
periode.save()
User.objects.filter(username__startswith="kon_").delete()
Inovasi.objects.all().delete()

opd = OPD.objects.get(kode="DINKES")
User.objects.create_user("kon_opd", password=SANDI, peran=User.OPERATOR, opd=opd,
                         first_name="Operator", last_name="Dinkes")
User.objects.create_user("kon_verif", password=SANDI, peran=User.VERIFIKATOR,
                         opd=OPD.objects.get(kode="BAPPERIDA"), first_name="Verifikator")
User.objects.create_user("kon_adm", password=SANDI, peran=User.OPERATOR, opd=opd, is_admin_opd=True,
                         first_name="Admin", last_name="Dinkes")


def masuk(n):
    return c.post("/api/auth/masuk", {"username": n, "password": SANDI},
                  content_type="application/json").json()["akses"]


t_op, t_vr, t_ad = masuk("kon_opd"), masuk("kon_verif"), masuk("kon_adm")
sid = list(Indikator.objects.filter(periode=periode, aspek="sid").order_by("nomor"))
spd = list(Indikator.objects.filter(periode=periode, aspek="spd").order_by("nomor", "sub"))
spo = list(Indikator.objects.filter(periode=periode, aspek="spo").order_by("nomor", "sub"))
# Nilai SPO sisa uji lain (uji_alur) pada OPD ini dibersihkan supaya total SPO di bawah pasti.
for n in NilaiSPO.objects.filter(periode=periode, opd=opd):
    for b in n.daftar_berkas.all():
        b.berkas.delete(save=False)
        b.delete()
    n.delete()

inv_id = c.post("/api/inovasi", {
    "nama": "SIPADU", "urusan": "Kesehatan", "tahapan": "penerapan",
    "tujuan": "x", "mulai_penerapan": "2024-03-01", "rancang_bangun": "kata " * 300,
    "nama_inisiator": "Tim Yankes", "asta_cita": "4", "pkpn_klaster": "kesehatan",
}, content_type="application/json", **kepala(t_op)).json()["id"]
for ind in sid[:6]:
    c.put(f"/api/inovasi/{inv_id}/nilai/{ind.id}", {"pilihan": 3, "catatan": "SK ada"},
          content_type="application/json", **kepala(t_op))
for ind in spd[:5]:
    c.put(f"/api/spd/{ind.id}", {"pilihan": 2}, content_type="application/json", **kepala(t_vr))
for ind in spo[:5]:
    c.put(f"/api/spo/{ind.id}", {"pilihan": 3, "tautan": "https://drive.google.com/uji"},
          content_type="application/json", **kepala(t_ad))
print("  data uji siap")

print("\n== App.jsx dan Masuk.jsx ==")
profil = c.get("/api/auth/saya", **kepala(t_op)).json()
punya("profil", profil, ["id", "username", "nama", "peran", "bisa_verifikasi", "is_admin_opd", "bisa_kelola_spo", "opd"])
cek("operator biasa: is_admin_opd False dan tidak bisa_kelola_spo", profil["is_admin_opd"] is False and profil["bisa_kelola_spo"] is False)
cek("admin OPD: is_admin_opd dan bisa_kelola_spo True",
    c.get("/api/auth/saya", **kepala(t_ad)).json()["is_admin_opd"] is True and c.get("/api/auth/saya", **kepala(t_ad)).json()["bisa_kelola_spo"] is True)
cek("verifikator tidak bisa_kelola_spo", c.get("/api/auth/saya", **kepala(t_vr)).json()["bisa_kelola_spo"] is False)
punya("profil.opd", profil["opd"], ["id", "kode", "nama"])
cek("operator bukan verifikator", profil["bisa_verifikasi"] is False)
cek("verifikator dikenali",
    c.get("/api/auth/saya", **kepala(t_vr)).json()["bisa_verifikasi"] is True)
cek("lencana antrean terbaca",
    c.get("/api/inovasi", {"status": "diajukan"}, **kepala(t_vr)).status_code == 200)

print("\n== Beranda.jsx ==")
r = c.get("/api/statistik/ringkasan", **kepala(t_vr)).json()
punya("ringkasan", r, ["tahun", "total_inovasi", "layak", "menunggu_verifikasi",
                       "terverifikasi", "opd_terlibat", "opd_belum_lapor",
                       "proyeksi_klaim", "proyeksi_terverifikasi",
                       "opd", "iipd_klaim", "iipd_terverifikasi",
                       "per_tahapan", "per_bentuk"])
cek("admin: IIPD kosong (admin melihat IID kabupaten)", r["iipd_klaim"] is None and r["iipd_terverifikasi"] is None and r["opd"] is None)
punya("proyeksi", r["proyeksi_klaim"],
      ["jumlah_inovasi", "pembagi", "kursi_kosong", "skor_spd", "rata_kematangan",
       "skor_jumlah_inovasi", "skor_sid", "skor_total", "indeks", "kategori",
       "yandas_terpenuhi", "yandas_kurang", "yandas_terisi", "yandas_kosong"])
punya("per_tahapan[0]", r["per_tahapan"][0], ["label", "jumlah"])
cek("kategori salah satu dari empat",
    r["proyeksi_klaim"]["kategori"] in
    ("Sangat Inovatif", "Inovatif", "Kurang Inovatif", "Tidak Dapat Dinilai"),
    r["proyeksi_klaim"]["kategori"])
cek("yandas_kosong daftar teks",
    all(isinstance(u, str) for u in r["proyeksi_klaim"]["yandas_kosong"]))

# Batang komposisi tidak boleh melebihi lebar 250 poin.
p = r["proyeksi_klaim"]
lebar = float(p["skor_spd"]) + float(p["rata_kematangan"]) + float(p["skor_jumlah_inovasi"])
cek("komposisi tidak melampaui 250 poin", lebar <= 250, lebar)
cek("skor_total sama dengan jumlah bloknya", abs(lebar - float(p["skor_total"])) < 0.01,
    (lebar, p["skor_total"]))

print("\n== Beranda operator: IIPD OPD ==")
ro = c.get("/api/statistik/ringkasan", **kepala(t_op)).json()
punya("ringkasan operator", ro, ["tahun", "total_inovasi", "layak", "opd", "iipd_klaim", "iipd_terverifikasi",
                                  "proyeksi_klaim", "proyeksi_terverifikasi", "per_tahapan", "per_bentuk"])
punya("ringkasan.opd", ro["opd"], ["id", "kode", "nama"])
cek("operator: IID kosong (operator melihat IIPD OPD-nya)", ro["proyeksi_klaim"] is None and ro["proyeksi_terverifikasi"] is None)
KATEGORI_IIPD = ("Belum Berkembang", "Kurang Inovatif", "Cukup Inovatif", "Inovatif", "Sangat Inovatif")
pi = ro["iipd_klaim"]
punya("IIPD", pi, ["jumlah_inovasi", "pembagi", "kursi_kosong", "jumlah_inovasi_dihitung", "batas_inovasi", "sisa_slot",
                   "skor_spd_mentah", "skor_spd_mentah_maks", "skor_spd", "rata_kematangan", "skor_jumlah_inovasi",
                   "skor_jumlah_inovasi_maks", "skor_sipd_mentah", "skor_sipd_maks", "skor_sipd", "bobot_spd", "bobot_sipd",
                   "indeks", "kategori"])
cek("kategori IIPD salah satu dari lima", pi["kategori"] in KATEGORI_IIPD, pi["kategori"])
gab = float(pi["skor_spd"]) * float(pi["bobot_spd"]) / 100 + float(pi["skor_sipd"]) * float(pi["bobot_sipd"]) / 100
cek("indeks = skor SPD x 25,2% + skor SIPD x 74,8% (selisih pembulatan <= 0,02)", abs(gab - float(pi["indeks"])) <= 0.02, (gab, pi["indeks"]))
cek("skor SIPD mentah = rata kematangan + skor Jumlah Inovasi", abs(float(pi["rata_kematangan"]) + float(pi["skor_jumlah_inovasi"]) - float(pi["skor_sipd_mentah"])) < 0.02)
cek("pembagi = MAX(2, jumlah inovasi) dan kursi kosong = 2 - jumlah (min 0)",
    pi["pembagi"] == max(2, pi["jumlah_inovasi"]) and pi["kursi_kosong"] == max(0, 2 - pi["jumlah_inovasi"]), (pi["pembagi"], pi["kursi_kosong"]))
cek("SPO tertata: 5 baris x skor 3 = 15 dari 24", float(pi["skor_spd_mentah"]) == 15.0 and float(pi["skor_spd_mentah_maks"]) == 24.0,
    (pi["skor_spd_mentah"], pi["skor_spd_mentah_maks"]))
cek("skor SIPD tidak melampaui 187 dan skor SPO tidak melampaui 24", float(pi["skor_sipd_mentah"]) <= 187 and float(pi["skor_spd_mentah"]) <= 24)

print("\n== DaftarInovasi.jsx ==")
daftar = c.get("/api/inovasi", **kepala(t_op)).json()
punya("baris daftar", daftar[0],
      ["id", "nama", "opd", "tahapan", "jenis", "bentuk", "urusan", "status",
       "skor_klaim", "skor_terverifikasi", "persen_terverifikasi",
       "klasifikasi_kematangan", "layak", "diperbarui_pada"])
punya("baris.opd", daftar[0]["opd"], ["id", "kode", "nama"])
cek("klasifikasi_kematangan salah satu dari tiga",
    daftar[0]["klasifikasi_kematangan"] in ("danger", "warning", "hijau"),
    daftar[0]["klasifikasi_kematangan"])
cek("saringan status bekerja",
    c.get("/api/inovasi", {"status": "draft"}, **kepala(t_op)).status_code == 200)
cek("saringan klasifikasi bekerja",
    c.get("/api/inovasi", {"klasifikasi": "danger"}, **kepala(t_op)).status_code == 200)
cek("pencarian bekerja",
    len(c.get("/api/inovasi", {"q": "SIPADU"}, **kepala(t_op)).json()) == 1)
cek("daftar OPD tersedia untuk verifikator",
    len(c.get("/api/opd", **kepala(t_vr)).json()) > 0)

print("\n== DetailInovasi.jsx ==")
d = c.get(f"/api/inovasi/{inv_id}", **kepala(t_op)).json()
punya("detail", d,
      ["id", "nama", "opd", "status", "skor_klaim", "skor_terverifikasi",
       "klasifikasi_kematangan", "layak",
       "bisa_diubah", "masalah_kelayakan", "wajib_belum_terisi", "catatan_verifikasi",
       "bukti", "nama_inisiator", "klasifikasi", "asta_cita", "pkpn_klaster",
       "pkpn_program", "pengembangan_terbaru", "mulai_uji_coba", "mulai_penerapan",
       "rancang_bangun", "tujuan", "manfaat", "hasil", "catatan_internal",
       "anggaran", "pic_nama", "inisiator", "tahapan", "jenis", "bentuk", "urusan"])
punya("baris bukti", d["bukti"][0],
      ["indikator_id", "kode", "nomor", "variabel", "nama_indikator", "bobot", "wajib",
       "parameter_1", "parameter_2", "parameter_3", "panduan", "pilihan", "basis_ukur", "skor",
       "skor_maks", "catatan", "tautan", "berkas", "verifikasi",
       "catatan_verifikator"])
cek("berkas adalah daftar", isinstance(d["bukti"][0]["berkas"], list))
cek("20 baris bukti", len(d["bukti"]) == 20, len(d["bukti"]))
cek("nomor indikator SIPD 1 s.d. 20 dan 5 di antaranya mandatori (1, 2, 17, 18, 20)",
    [b["nomor"] for b in d["bukti"]] == list(range(1, 21)) and [b["nomor"] for b in d["bukti"] if b["wajib"]] == [1, 2, 17, 18, 20])
cek("tiap baris bukti memuat bukti dukung yang diminta", all(b["panduan"] for b in d["bukti"]))
cek("bobot bukan nol", all(float(b["bobot"]) > 0 for b in d["bukti"]))
cek("skor_maks = bobot x 3",
    all(abs(float(b["skor_maks"]) - float(b["bobot"]) * 3) < 0.01 for b in d["bukti"]))
cek("ada indikator wajib untuk ditandai", any(b["wajib"] for b in d["bukti"]))
cek("verifikasi salah satu dari tiga",
    all(b["verifikasi"] in ("menunggu", "diterima", "ditolak") for b in d["bukti"]))
cek("masalah_kelayakan daftar teks", isinstance(d["masalah_kelayakan"], list))
cek("wajib_belum_terisi daftar teks",
    all(isinstance(x, str) for x in d["wajib_belum_terisi"]))

# Rusuk lontar memerlukan bobot yang benar-benar berbeda.
bobot = {float(b["bobot"]) for b in d["bukti"]}
cek("bobot beragam sehingga lebar ruas berbeda", len(bobot) >= 4, sorted(bobot))
video = next(b for b in d["bukti"] if b["nomor"] == 20)
cek("ruas Video paling lebar", float(video["bobot"]) == max(bobot), video["bobot"])

print("\n== IndikatorSPD.jsx ==")
s = c.get("/api/spd", **kepala(t_vr)).json()
punya("baris SPD", s[0],
      ["indikator_id", "kode", "variabel", "nama", "bobot", "wajib", "parameter_1",
       "parameter_2", "parameter_3", "pilihan", "skor", "skor_maks", "keterangan",
       "tautan", "berkas"])
cek("berkas SPD adalah daftar", isinstance(s[0]["berkas"], list))
cek("20 baris SPD", len(s) == 20, len(s))
cek("3 variabel untuk pengelompokan", len({b["variabel"] for b in s}) == 3,
    {b["variabel"] for b in s})
cek("total SPD tidak melebihi 63", sum(float(b["skor"]) for b in s) <= 63)

print("\n== SPO (Satuan Perangkat Daerah, IIPD): halaman admin OPD ==")
so = c.get("/api/spo", **kepala(t_ad)).json()
punya("baris SPO", so[0], ["indikator_id", "kode", "variabel", "nama", "bobot", "parameter_1", "parameter_2", "parameter_3",
                           "parameter_4", "panduan", "pilihan", "skor", "skor_maks", "keterangan", "tautan", "berkas"])
cek("SPO tidak membawa penanda mandatori", "wajib" not in so[0])
cek("6 baris SPO, satu variabel", len(so) == 6 and len({b["variabel"] for b in so}) == 1, len(so))
cek("skor_maks tiap baris SPO = bobot x 4", all(abs(float(b["skor_maks"]) - float(b["bobot"]) * 4) < 0.01 for b in so))
cek("total SPO tidak melebihi 24", sum(float(b["skor"]) for b in so) <= 24)
cek("total SPO terhitung dari 5 baris x skor 3 (bukti tautan) = 15", sum(float(b["skor"]) for b in so) == 15.0, sum(float(b["skor"]) for b in so))
cek("operator biasa tidak melihat SPO", c.get("/api/spo", **kepala(t_op)).status_code == 403)
ind_all = c.get("/api/indikator", **kepala(t_op)).json()
punya("baris indikator", ind_all[0], ["id", "kode", "aspek", "nomor", "variabel", "nama", "bobot", "wajib", "parameter_1",
                                       "parameter_2", "parameter_3", "parameter_4", "panduan"]) if ind_all and "aspek" in ind_all[0] else None
cek("daftar indikator memuat 20 SPD + 6 SPO + 20 SID", len(ind_all) == 46, len(ind_all))
ak = c.get("/api/akun-opd", **kepala(t_vr)).json()
punya("baris akun OPD", ak[0], ["id", "username", "nama", "opd", "nip", "telepon", "is_active", "is_admin_opd"])
cek("akun admin OPD terdaftar sebagai admin OPD", next(a for a in ak if a["username"] == "kon_adm")["is_admin_opd"] is True)

print("\n== RekapOPD.jsx ==")
rek = c.get("/api/statistik/opd", **kepala(t_vr)).json()
punya("baris rekap", rek[0],
      ["opd", "jumlah", "terverifikasi", "layak", "rata_skor_klaim",
       "rata_skor_terverifikasi", "jumlah_penerapan", "skor_spd", "iipd_klaim", "iipd_terverifikasi", "kategori"])
cek("kategori rekap salah satu dari lima kategori IIPD", all(x["kategori"] in KATEGORI_IIPD for x in rek))
punya("rekap.opd", rek[0]["opd"], ["id", "kode", "nama"])

print("\n== FormInovasi.jsx ==")
semua = c.put(f"/api/inovasi/{inv_id}", {
    "nama": "SIPADU", "tahapan": "penerapan", "inisiator": "asn",
    "nama_inisiator": "dr. A", "klasifikasi": "perangkat_daerah", "jenis": "digital",
    "bentuk": "pelayanan_publik", "urusan": "Kesehatan",
    "lintang": "-10.737300", "bujur": "123.074000", "asta_cita": "4",
    "pkpn_klaster": "kesehatan", "pkpn_program": "Pemeriksaan Kesehatan Gratis",
    "mulai_uji_coba": "2023-11-01", "mulai_penerapan": "2024-03-01",
    "pengembangan_terbaru": "2025-06-01", "rancang_bangun": "kata " * 300,
    "tujuan": "t", "manfaat": "m", "hasil": "h", "anggaran": "45000000",
    "sumber_anggaran": "APBD 2025", "pic_nama": "Kasi", "pic_kontak": "0812",
    "catatan_internal": "internal",
}, content_type="application/json", **kepala(t_op))
cek("seluruh kolom formulir diterima", semua.status_code == 200, semua.content[:250])
h = semua.json()
cek("koordinat tersimpan", h["lintang"] is not None and h["bujur"] is not None)
cek("pkpn_program tersimpan", h["pkpn_program"] == "Pemeriksaan Kesehatan Gratis")
cek("kolom kosong boleh null",
    c.put(f"/api/inovasi/{inv_id}", {"nama": "SIPADU", "urusan": "Kesehatan",
                                     "mulai_penerapan": None, "anggaran": None,
                                     "lintang": None, "bujur": None},
          content_type="application/json", **kepala(t_op)).status_code == 200)

print("\n== Galat ditampilkan dengan jelas ==")
r = c.post("/api/auth/masuk", {"username": "kon_opd", "password": "salah"},
           content_type="application/json")
cek("sandi salah memberi pesan terbaca",
    r.status_code == 401 and "detail" in r.json(), r.content[:120])
r = c.post(f"/api/inovasi/{inv_id}/verifikasi", {"keputusan": "revisi", "catatan": ""},
           content_type="application/json", **kepala(t_vr))
cek("revisi tanpa catatan memberi pesan", "detail" in r.json(), r.content[:120])

print(f"\n{'=' * 46}\n  {lolos} lolos, {gagal} gagal\n{'=' * 46}\n")
raise SystemExit(1 if gagal else 0)
