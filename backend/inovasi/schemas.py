from datetime import date, datetime
from typing import List, Optional

from ninja import Schema


# ------------------------------- auth -------------------------------

class MasukIn(Schema):
    username: str
    password: str


class TokenOut(Schema):
    akses: str
    kedaluwarsa: datetime


class OpsiMasukOut(Schema):
    esa_office: bool      # tombol "Masuk dengan Esa Office" ditampilkan
    login_lokal: bool     # False: sandi lokal hanya untuk administrator


class TiketIn(Schema):
    tiket: str
    verifier: str         # rahasia acak di sessionStorage browser yang memulai login


class OPDRingkas(Schema):
    id: int
    kode: str
    nama: str


class ProfilOut(Schema):
    id: int
    username: str
    nama: str
    peran: str
    bisa_verifikasi: bool
    is_admin_opd: bool = False
    bisa_kelola_spo: bool = False      # operator + is_admin_opd + punya OPD
    opd: Optional[OPDRingkas] = None


# ---------------------------- akun OPD ----------------------------

class AkunOPDIn(Schema):
    username: str
    password: str
    nama_depan: str = ""
    opd_id: int
    nip: str = ""
    telepon: str = ""
    is_admin_opd: bool = False


class AkunOPDOut(Schema):
    id: int
    username: str
    nama: str
    opd: OPDRingkas
    nip: str = ""
    telepon: str = ""
    is_active: bool
    is_admin_opd: bool = False


class AdminOpdIn(Schema):
    is_admin_opd: bool


class ResetSandiIn(Schema):
    password: str


# ------------------------------ periode -----------------------------

class PeriodeOut(Schema):
    id: int
    tahun: int
    window_buka: Optional[date] = None
    window_tutup: Optional[date] = None
    aktif: bool


class IndikatorOut(Schema):
    id: int
    aspek: str
    kode: str
    nomor: int
    variabel: str
    nama: str
    bobot: float
    wajib: bool
    parameter_1: str
    parameter_2: str
    parameter_3: str
    parameter_4: str = ""
    panduan: str = ""


# ------------------------------- bukti ------------------------------

class BerkasOut(Schema):
    id: int
    url: str
    nama_asli: str
    diunggah_pada: datetime


class BuktiOut(Schema):
    indikator_id: int
    kode: str
    nomor: int
    variabel: str
    nama_indikator: str
    bobot: float
    wajib: bool
    parameter_1: str
    parameter_2: str
    parameter_3: str
    panduan: str = ""
    pilihan: int
    basis_ukur: str = ""
    skor: float
    skor_maks: float
    catatan: str = ""
    tautan: str = ""
    nomor_dokumen: str = ""
    tanggal_dokumen: Optional[date] = None
    berkas: List[BerkasOut] = []
    verifikasi: str
    catatan_verifikator: str = ""
    diperbarui_pada: Optional[datetime] = None


class BuktiIn(Schema):
    pilihan: int
    basis_ukur: str = ""
    catatan: str = ""
    tautan: str = ""
    nomor_dokumen: str = ""
    tanggal_dokumen: Optional[date] = None


class NilaiSPDIn(Schema):
    pilihan: int
    keterangan: str = ""
    tautan: str = ""


class NilaiSPDOut(Schema):
    indikator_id: int
    kode: str
    variabel: str
    nama: str
    bobot: float
    wajib: bool
    parameter_1: str
    parameter_2: str
    parameter_3: str
    pilihan: int
    skor: float
    skor_maks: float
    keterangan: str = ""
    tautan: str = ""
    berkas: List[BerkasOut] = []


class NilaiSPOIn(Schema):
    pilihan: int            # 0-4
    keterangan: str = ""
    tautan: str = ""


class NilaiSPOOut(Schema):
    indikator_id: int
    kode: str
    variabel: str
    nama: str
    bobot: float
    parameter_1: str
    parameter_2: str
    parameter_3: str
    parameter_4: str
    panduan: str = ""
    pilihan: int
    skor: float
    skor_maks: float
    keterangan: str = ""
    tautan: str = ""
    berkas: List[BerkasOut] = []


class VerifikasiBuktiIn(Schema):
    keputusan: str          # diterima | ditolak | menunggu
    catatan: str = ""


# ------------------------------ inovasi -----------------------------

class InovasiIn(Schema):
    nama: str
    opd_id: Optional[int] = None      # diabaikan bila pengirim operator OPD
    tahapan: str = "inisiatif"
    inisiator: str = "perangkat_daerah"
    nama_inisiator: str = ""
    klasifikasi: str = "perangkat_daerah"
    jenis: str = "non_digital"
    bentuk: str = "pelayanan_publik"
    urusan: str = ""
    lintang: Optional[float] = None
    bujur: Optional[float] = None
    asta_cita: str = ""
    pkpn_klaster: str = ""
    pkpn_program: str = ""
    mulai_uji_coba: Optional[date] = None
    mulai_penerapan: Optional[date] = None
    pengembangan_terbaru: Optional[date] = None
    rancang_bangun: str = ""
    tujuan: str = ""
    manfaat: str = ""
    hasil: str = ""
    anggaran: Optional[float] = None
    sumber_anggaran: str = ""
    pic_nama: str = ""
    pic_kontak: str = ""
    catatan_internal: str = ""


class InovasiRingkas(Schema):
    id: int
    nama: str
    opd: OPDRingkas
    tahapan: str
    jenis: str
    bentuk: str
    urusan: str
    status: str
    skor_klaim: float
    skor_terverifikasi: float
    persen_terverifikasi: int
    klasifikasi_kematangan: str
    layak: bool
    diperbarui_pada: datetime


class InovasiDetail(InovasiRingkas):
    inisiator: str
    mulai_uji_coba: Optional[date] = None
    mulai_penerapan: Optional[date] = None
    rancang_bangun: str
    tujuan: str
    manfaat: str
    hasil: str
    anggaran: Optional[float] = None
    sumber_anggaran: str
    pic_nama: str
    pic_kontak: str
    catatan_internal: str
    catatan_verifikasi: str
    diajukan_pada: Optional[datetime] = None
    diverifikasi_pada: Optional[datetime] = None
    nama_inisiator: str
    klasifikasi: str
    lintang: Optional[float] = None
    bujur: Optional[float] = None
    asta_cita: str
    pkpn_klaster: str
    pkpn_program: str
    pengembangan_terbaru: Optional[date] = None
    bisa_diubah: bool
    masalah_kelayakan: List[str]
    wajib_belum_terisi: List[str]
    bukti: List[BuktiOut]


class VerifikasiInovasiIn(Schema):
    keputusan: str          # terima | revisi
    catatan: str = ""


class EksporInovasiIn(Schema):
    ids: List[int]


# ----------------------------- statistik ----------------------------

class HitunganOut(Schema):
    label: str
    jumlah: int


class ProyeksiOut(Schema):
    """Proyeksi Indeks Inovasi Daerah (IID) kabupaten -- akun Admin/Verifikator.

    Rumus Lampiran I butir XI.B penuh (termasuk SPD 15 indikator dan syarat sebaran
    urusan wajib pelayanan dasar) atas seluruh inovasi daerah.
    """
    mode: str
    jumlah_inovasi: int
    pembagi: int
    kursi_kosong: int
    skor_spd: Optional[float] = None
    skor_spd_maks: Optional[float] = None
    rata_kematangan: float
    skor_jumlah_inovasi: float
    skor_jumlah_inovasi_maks: float
    skor_sid: float
    skor_total: float
    skor_total_maks: float
    indeks: float
    kategori: str
    yandas_terpenuhi: Optional[int] = None
    yandas_kurang: Optional[int] = None
    yandas_terisi: List[str] = []
    yandas_kosong: List[str] = []


class ProyeksiIipdOut(Schema):
    """Nilai Indeks Inovasi Perangkat Daerah (IIPD) satu OPD -- akun operator.

    IIPD = skor_spd x bobot_spd% + skor_sipd x bobot_sipd%, skala 0-100. skor_spd berasal
    dari 6 indikator SPO (Satuan Perangkat Daerah). Hanya inovasi tahap Penerapan yang
    dihitung (jumlah_inovasi); rata_kematangan = jumlah skor 20 indikator / pembagi,
    pembagi = MAX(2, jumlah_inovasi).
    """
    jumlah_inovasi: int             # inovasi tahap Penerapan yang ikut dihitung
    pembagi: int                    # MAX(2, jumlah_inovasi)
    kursi_kosong: int               # slot pembagi yang masih kosong (2 - jumlah_inovasi)
    jumlah_inovasi_dihitung: int    # dibatasi batas_inovasi (skor Jumlah Inovasi)
    batas_inovasi: int
    sisa_slot: int                  # inovasi lagi sampai skor Jumlah Inovasi maksimum
    skor_spd_mentah: float          # jumlah nilai 6 indikator SPO
    skor_spd_mentah_maks: float
    skor_spd: float                 # dinormalisasi 0-100
    rata_kematangan: float          # jumlah skor 20 indikator / pembagi
    skor_jumlah_inovasi: float
    skor_jumlah_inovasi_maks: float
    skor_sipd_mentah: float         # rata_kematangan + skor_jumlah_inovasi
    skor_sipd_maks: float
    skor_sipd: float                # dinormalisasi 0-100
    bobot_spd: float
    bobot_sipd: float
    indeks: float
    kategori: str


class RingkasanOut(Schema):
    tahun: int
    total_inovasi: int
    layak: int
    menunggu_verifikasi: int
    terverifikasi: int
    opd_terlibat: int
    opd_belum_lapor: int
    # Admin/verifikator: IID kabupaten. Operator: kosong.
    proyeksi_klaim: Optional[ProyeksiOut] = None
    proyeksi_terverifikasi: Optional[ProyeksiOut] = None
    # Operator: IIPD OPD-nya sendiri. Admin/verifikator: kosong.
    opd: Optional[OPDRingkas] = None
    iipd_klaim: Optional[ProyeksiIipdOut] = None
    iipd_terverifikasi: Optional[ProyeksiIipdOut] = None
    per_tahapan: List[HitunganOut]
    per_bentuk: List[HitunganOut]


class RekapOPDOut(Schema):
    opd: OPDRingkas
    jumlah: int
    terverifikasi: int
    layak: int
    rata_skor_klaim: float
    rata_skor_terverifikasi: float
    jumlah_penerapan: int           # inovasi tahap Penerapan (yang dihitung IIPD)
    skor_spd: float                 # skor SPO 0-100 milik OPD
    iipd_klaim: float
    iipd_terverifikasi: float
    kategori: str                   # kategori IIPD (dari nilai terverifikasi)


class PesanOut(Schema):
    pesan: str
