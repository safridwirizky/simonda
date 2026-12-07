from datetime import date
from decimal import Decimal

from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.core.validators import FileExtensionValidator, MaxValueValidator
from django.db import models
from django.utils import timezone

from . import iga


class OPD(models.Model):
    kode = models.CharField(max_length=20, unique=True)
    nama = models.CharField(max_length=150)
    singkatan = models.CharField(max_length=40, blank=True)
    esa_id = models.CharField(
        max_length=100, blank=True, default="",
        help_text="ID perangkat daerah ini di Esa Office (klaim perangkat_daerah.id). Kosong bila belum "
                  "dipetakan; SANDO mengisinya sendiri saat login pertama bila namanya cocok persis "
                  "(lihat README, bagian SSO).")
    aktif = models.BooleanField(default=True)

    class Meta:
        verbose_name = "OPD"
        verbose_name_plural = "OPD"
        ordering = ["nama"]
        constraints = [
            models.UniqueConstraint(fields=["esa_id"], condition=~models.Q(esa_id=""),
                                    name="opd_esa_id_unik"),
        ]

    def __str__(self):
        return self.nama


class User(AbstractUser):
    """Operator OPD hanya menyentuh inovasi miliknya. Verifikator melihat semua."""

    ADMIN, VERIFIKATOR, OPERATOR = "admin", "verifikator", "operator"
    PERAN = [(ADMIN, "Administrator"), (VERIFIKATOR, "Verifikator"), (OPERATOR, "Operator OPD")]

    peran = models.CharField(max_length=20, choices=PERAN, default=OPERATOR)
    opd = models.ForeignKey(OPD, null=True, blank=True, on_delete=models.PROTECT,
                            related_name="pengguna")
    nip = models.CharField(max_length=25, blank=True)
    telepon = models.CharField(max_length=25, blank=True)
    # Pemilik akun menurut penyedia login eksternal (Esa Office, OIDC) ditentukan
    # oleh pasangan (penyedia, subject) -- bukan nama, NIP, atau nomor telepon.
    # Kosong untuk akun yang hanya masuk dengan kata sandi lokal.
    identity_provider = models.CharField(max_length=40, blank=True, default="")
    external_subject = models.CharField(max_length=255, blank=True, default="")
    # Seluruh ASN bisa masuk lewat SSO Esa Office dan otomatis menjadi operator OPD-nya.
    # Hanya admin OPD yang boleh mengisi Satuan Perangkat Daerah (SPO) untuk OPD-nya;
    # operator lain hanya mengelola inovasi dan melihat skor IIPD. Diatur oleh
    # verifikator/admin (Kelola Akun) atau lewat Django Admin.
    is_admin_opd = models.BooleanField(
        default=False,
        help_text="Boleh mengisi Satuan Perangkat Daerah (SPO) untuk OPD-nya sendiri.")

    class Meta(AbstractUser.Meta):
        constraints = [
            models.UniqueConstraint(fields=["identity_provider", "external_subject"],
                                    condition=~models.Q(external_subject=""),
                                    name="user_identitas_eksternal_unik"),
        ]

    @property
    def bisa_verifikasi(self) -> bool:
        return self.peran in (self.ADMIN, self.VERIFIKATOR)

    @property
    def bisa_kelola_spo(self) -> bool:
        """Operator yang ditunjuk sebagai admin OPD-nya, untuk mengisi SPO OPD itu."""
        return self.peran == self.OPERATOR and self.is_admin_opd and self.opd_id is not None

    def __str__(self):
        return self.get_full_name() or self.username


class Periode(models.Model):
    """Satu tahun penilaian, beserta jendela pelaporan Kemendagri."""

    tahun = models.PositiveIntegerField(unique=True)
    window_buka = models.DateField(null=True, blank=True)
    window_tutup = models.DateField(null=True, blank=True)
    pembagi_minimal = models.PositiveSmallIntegerField(
        default=iga.PEMBAGI_MINIMAL,
        help_text="Jumlah inovasi pembagi rata-rata kematangan. 14 pada 2027, naik ke 16 (2028), 18 (2029).")
    min_urusan_yandas = models.PositiveSmallIntegerField(
        default=iga.MIN_URUSAN_YANDAS,
        help_text="Urusan wajib pelayanan dasar minimal. 6 (seluruhnya) mulai 2027.")
    aktif = models.BooleanField(default=False)
    catatan = models.TextField(blank=True)

    class Meta:
        ordering = ["-tahun"]

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if self.aktif:
            Periode.objects.exclude(pk=self.pk).update(aktif=False)

    def __str__(self):
        return f"Periode {self.tahun}"


class Indikator(models.Model):
    """Satu baris skor dalam Lampiran II Pedoman IGA atau juknis IIPD.

    Aspek SPD (Satuan Pemerintah Daerah, IID kabupaten) diisi sekali per tahun oleh
    perangkat daerah yang membidangi inovasi. Aspek SPO (Satuan Perangkat Daerah,
    IIPD, skor 0-4) diisi sekali per tahun untuk setiap OPD. Aspek SID diisi ulang
    untuk setiap inovasi yang dilaporkan.
    """

    SPD, SPO, SID = "spd", "spo", "sid"
    ASPEK = [(SPD, "Satuan Pemerintah Daerah"), (SPO, "Satuan Perangkat Daerah"),
             (SID, "Satuan Inovasi Daerah")]

    periode = models.ForeignKey(Periode, on_delete=models.CASCADE, related_name="indikator")
    aspek = models.CharField(max_length=3, choices=ASPEK)
    nomor = models.PositiveSmallIntegerField(help_text="1-15 untuk SPD, 1-6 untuk SPO, 1-20 untuk SID")
    sub = models.CharField(max_length=2, blank=True, help_text="a atau b bila indikator dipecah")
    variabel = models.CharField(max_length=60)
    nama = models.CharField(max_length=200)
    bobot = models.DecimalField(max_digits=4, decimal_places=2)
    wajib = models.BooleanField(default=False, help_text="Indikator mandatori")
    parameter_1 = models.CharField(max_length=250)
    parameter_2 = models.CharField(max_length=250)
    parameter_3 = models.CharField(max_length=250)
    parameter_4 = models.CharField(
        max_length=250, blank=True, default="",
        help_text="Uraian skor 4. Hanya dipakai indikator SPO (skor 0-4)")
    panduan = models.TextField(blank=True, help_text="Dokumen dukung yang diminta juknis")
    aktif = models.BooleanField(default=True)

    class Meta:
        ordering = ["nomor", "sub"]
        unique_together = [("periode", "aspek", "nomor", "sub")]
        verbose_name_plural = "Indikator"

    @property
    def kode(self):
        return f"{self.nomor}{self.sub}"

    @property
    def pilihan_maks(self) -> int:
        """Skor tertinggi satu indikator: 4 untuk SPO (IIPD), 3 untuk SPD dan SID."""
        return iga.PARAMETER_MAKS_SPO if self.aspek == self.SPO else 3

    @property
    def skor_maks(self):
        return self.bobot * self.pilihan_maks

    def teks_parameter(self, pilihan):
        return {1: self.parameter_1, 2: self.parameter_2, 3: self.parameter_3,
                4: self.parameter_4}.get(pilihan, "")

    def __str__(self):
        return f"{self.kode}. {self.nama}"


class NilaiSPD(models.Model):
    """Indikator tingkat daerah. Satu baris per indikator per periode."""

    periode = models.ForeignKey(Periode, on_delete=models.CASCADE, related_name="nilai_spd")
    indikator = models.ForeignKey(Indikator, on_delete=models.CASCADE, related_name="nilai_spd")
    pilihan = models.PositiveSmallIntegerField(
        default=0, validators=[MaxValueValidator(3)],
        help_text="0 belum diisi, 1-3 parameter terpilih")
    keterangan = models.TextField(blank=True)
    tautan = models.URLField(blank=True, max_length=500)
    diperbarui_oleh = models.ForeignKey(settings.AUTH_USER_MODEL, null=True,
                                        on_delete=models.SET_NULL, related_name="+")
    diperbarui_pada = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = [("periode", "indikator")]
        ordering = ["indikator__nomor", "indikator__sub"]
        verbose_name = "Nilai SPD"
        verbose_name_plural = "Nilai SPD"

    @property
    def skor(self):
        """Parameter terpilih belum menyumbang skor sampai ada bukti dukung --
        berkas terunggah, atau tautan (dipakai saat berkas lebih dari 1 MB
        dan tidak lolos batas unggah). Klaim tanpa bukti sama sekali tidak
        boleh terhitung."""
        if not self.daftar_berkas.exists() and not self.tautan:
            return Decimal("0")
        return iga.skor_baris(self.indikator.bobot, self.pilihan)


class BerkasSPD(models.Model):
    """Satu berkas bukti dukung untuk satu indikator SPD. Banyak berkas boleh
    menumpuk pada indikator yang sama -- unggahan baru tidak menimpa yang lama."""

    nilai = models.ForeignKey(NilaiSPD, on_delete=models.CASCADE, related_name="daftar_berkas")
    berkas = models.FileField(upload_to="spd/%Y/", validators=[FileExtensionValidator(["pdf"])])
    nama_asli = models.CharField(max_length=255, blank=True)
    diunggah_oleh = models.ForeignKey(settings.AUTH_USER_MODEL, null=True,
                                      on_delete=models.SET_NULL, related_name="+")
    diunggah_pada = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["diunggah_pada"]
        verbose_name = "Berkas SPD"
        verbose_name_plural = "Berkas SPD"


class NilaiSPO(models.Model):
    """Penilaian ekosistem inovasi satu OPD (Satuan Perangkat Daerah, IIPD).

    Satu baris per OPD per indikator per periode. Skor 0-4 menurut uraian juknis IIPD.
    Berbeda dari NilaiSPD, yang menyimpan indikator IID tingkat kabupaten.
    """

    periode = models.ForeignKey(Periode, on_delete=models.CASCADE, related_name="nilai_spo")
    opd = models.ForeignKey(OPD, on_delete=models.PROTECT, related_name="nilai_spo")
    indikator = models.ForeignKey(Indikator, on_delete=models.CASCADE, related_name="nilai_spo")
    pilihan = models.PositiveSmallIntegerField(
        default=0, validators=[MaxValueValidator(4)],
        help_text="0 tidak ada bukti, 1-4 uraian skor terpilih")
    keterangan = models.TextField(blank=True)
    tautan = models.URLField(blank=True, max_length=500)
    diperbarui_oleh = models.ForeignKey(settings.AUTH_USER_MODEL, null=True,
                                        on_delete=models.SET_NULL, related_name="+")
    diperbarui_pada = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = [("periode", "opd", "indikator")]
        ordering = ["opd__nama", "indikator__nomor", "indikator__sub"]
        verbose_name = "Nilai SPO (Satuan Perangkat Daerah)"
        verbose_name_plural = "Nilai SPO (Satuan Perangkat Daerah)"

    @property
    def skor(self):
        """Skor terpilih belum menyumbang skor sampai ada bukti dukung -- berkas terunggah,
        atau tautan (dipakai saat berkas lebih dari 1 MB). Klaim tanpa bukti sama sekali
        tidak boleh terhitung. Memakai .all() (bukan .exists()) supaya hasil
        prefetch_related terpakai saat banyak OPD dihitung sekaligus."""
        if not self.tautan and not self.daftar_berkas.all():
            return Decimal("0")
        return iga.skor_baris(self.indikator.bobot, self.pilihan, iga.PARAMETER_MAKS_SPO)


class BerkasSPO(models.Model):
    """Satu berkas bukti dukung untuk satu indikator SPO. Banyak berkas boleh menumpuk
    pada indikator yang sama -- unggahan baru tidak menimpa yang lama."""

    nilai = models.ForeignKey(NilaiSPO, on_delete=models.CASCADE, related_name="daftar_berkas")
    berkas = models.FileField(upload_to="spo/%Y/", validators=[FileExtensionValidator(["pdf"])])
    nama_asli = models.CharField(max_length=255, blank=True)
    diunggah_oleh = models.ForeignKey(settings.AUTH_USER_MODEL, null=True,
                                      on_delete=models.SET_NULL, related_name="+")
    diunggah_pada = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["diunggah_pada"]
        verbose_name = "Berkas SPO"
        verbose_name_plural = "Berkas SPO"


class Inovasi(models.Model):
    DRAFT, DIAJUKAN, REVISI, TERVERIFIKASI = "draft", "diajukan", "revisi", "terverifikasi"
    STATUS = [(DRAFT, "Draft"), (DIAJUKAN, "Menunggu verifikasi"),
              (REVISI, "Perlu revisi"), (TERVERIFIKASI, "Terverifikasi")]
    INISIATIF, UJI_COBA, PENERAPAN = "inisiatif", "uji_coba", "penerapan"
    TAHAPAN = [(INISIATIF, "Inisiatif"), (UJI_COBA, "Uji Coba"), (PENERAPAN, "Penerapan")]
    JENIS = [("digital", "Digital"), ("non_digital", "Non-Digital")]
    BENTUK = [("tata_kelola", "Inovasi Tata Kelola Pemerintahan Daerah"),
              ("pelayanan_publik", "Inovasi Pelayanan Publik"),
              ("lainnya", "Inovasi Daerah Lainnya")]
    INISIATOR = [("kepala_daerah", "Kepala Daerah"), ("dprd", "Anggota DPRD"), ("asn", "ASN"),
                 ("perangkat_daerah", "Perangkat Daerah"), ("masyarakat", "Masyarakat")]
    KLASIFIKASI = [("perangkat_daerah", "Inovasi Perangkat Daerah"),
                   ("desa", "Inovasi Desa"), ("masyarakat", "Inovasi Masyarakat")]
    ASTA_CITA = [(str(i), f"Asta Cita {i}") for i in range(1, 9)]
    PKPN = [("pangan", "Kedaulatan Pangan"), ("energi", "Kemandirian Energi dan Air"),
            ("pendidikan", "Pendidikan"), ("kesehatan", "Kesehatan"),
            ("hilirisasi", "Hilirisasi dan Industrialisasi"),
            ("infrastruktur", "Infrastruktur Perumahan dan Ketahanan Bencana"),
            ("desa", "Ekonomi Kerakyatan dan Desa"), ("kemiskinan", "Penurunan Kemiskinan"),
            ("non_pkpn", "Non PKPN")]

    periode = models.ForeignKey(Periode, on_delete=models.PROTECT, related_name="inovasi")
    opd = models.ForeignKey(OPD, on_delete=models.PROTECT, related_name="inovasi")

    nama = models.CharField(max_length=250)
    tahapan = models.CharField(max_length=20, choices=TAHAPAN, default="inisiatif")
    inisiator = models.CharField(max_length=25, choices=INISIATOR, default="perangkat_daerah")
    nama_inisiator = models.CharField(max_length=200, blank=True)
    klasifikasi = models.CharField(max_length=20, choices=KLASIFIKASI, default="perangkat_daerah")
    jenis = models.CharField(max_length=15, choices=JENIS, default="non_digital")
    bentuk = models.CharField(max_length=20, choices=BENTUK, default="pelayanan_publik")
    urusan = models.CharField(max_length=100, blank=True, help_text="Urusan pemerintahan utama")
    lintang = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    bujur = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    asta_cita = models.CharField(max_length=2, choices=ASTA_CITA, blank=True)
    pkpn_klaster = models.CharField(max_length=20, choices=PKPN, blank=True)
    pkpn_program = models.CharField(max_length=200, blank=True)

    mulai_uji_coba = models.DateField(null=True, blank=True)
    mulai_penerapan = models.DateField(null=True, blank=True)
    pengembangan_terbaru = models.DateField(
        null=True, blank=True,
        help_text="Wajib bila penerapan awal sebelum 2024 dan inovasi masih dikembangkan")

    rancang_bangun = models.TextField(blank=True, help_text="Minimal 300 kata")
    tujuan = models.TextField(blank=True)
    manfaat = models.TextField(blank=True)
    hasil = models.TextField(blank=True)

    anggaran = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    sumber_anggaran = models.CharField(max_length=100, blank=True)
    pic_nama = models.CharField(max_length=120, blank=True)
    pic_kontak = models.CharField(max_length=60, blank=True)
    catatan_internal = models.TextField(blank=True, help_text="Tidak ikut diekspor ke IGA")

    status = models.CharField(max_length=20, choices=STATUS, default=DRAFT)
    catatan_verifikasi = models.TextField(blank=True)
    diverifikasi_oleh = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True,
                                          on_delete=models.SET_NULL, related_name="verifikasi")
    diverifikasi_pada = models.DateTimeField(null=True, blank=True)
    diajukan_pada = models.DateTimeField(null=True, blank=True)

    dibuat_oleh = models.ForeignKey(settings.AUTH_USER_MODEL, null=True,
                                    on_delete=models.SET_NULL, related_name="inovasi_dibuat")
    dibuat_pada = models.DateTimeField(auto_now_add=True)
    diperbarui_pada = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-diperbarui_pada"]
        verbose_name_plural = "Inovasi"
        indexes = [models.Index(fields=["periode", "opd", "status"])]

    @property
    def bisa_diubah_opd(self) -> bool:
        return self.status in (self.DRAFT, self.REVISI)

    # ------------------------------ penilaian ------------------------------

    def _skor(self, hanya_terverifikasi: bool) -> Decimal:
        nilai = {n.indikator_id: n for n in self.nilai.all()}
        total = Decimal("0")
        for ind in self.periode.indikator.filter(aspek=Indikator.SID, aktif=True):
            n = nilai.get(ind.id)
            if not n or not n.pilihan:
                continue
            if hanya_terverifikasi and n.verifikasi_efektif != NilaiSID.DITERIMA:
                continue
            total += n.skor
        return total

    @property
    def skor_klaim(self) -> Decimal:
        """Skor SID menurut OPD sendiri, dari maksimum 111."""
        return self._skor(False)

    @property
    def skor_terverifikasi(self) -> Decimal:
        """Skor SID yang sudah dibenarkan verifikator. Angka ini yang dipakai."""
        return self._skor(True)

    @property
    def klasifikasi_kematangan(self) -> str:
        """Klasifikasi kesiapan inovasi (danger/warning/hijau) dari skor_klaim
        -- lihat iga.klasifikasi_kematangan untuk ambang batasnya."""
        return iga.klasifikasi_kematangan(self.skor_klaim)

    @property
    def persen_klaim(self) -> int:
        return round(self.skor_klaim / iga.MAKS_SID_INDIKATOR * 100)

    @property
    def persen_terverifikasi(self) -> int:
        return round(self.skor_terverifikasi / iga.MAKS_SID_INDIKATOR * 100)

    @property
    def wajib_belum_terisi(self):
        """Indikator mandatori yang masih kosong."""
        nilai = {n.indikator_id: n.pilihan for n in self.nilai.all()}
        return [ind for ind in self.periode.indikator.filter(
            aspek=Indikator.SID, wajib=True, aktif=True) if not nilai.get(ind.id)]

    @property
    def masalah_umur(self):
        """Syarat umur inovasi, Lampiran I butir IV.B. Berlaku pada IID/IGA saja; IIPD tidak
        memakai syarat umur (lihat masalah_kelayakan_iipd)."""
        pesan = []
        batas_awal, batas_akhir = date(2025, 1, 1), date(2026, 12, 31)
        if not self.mulai_penerapan:
            pesan.append("Waktu penerapan awal belum diisi.")
        elif self.mulai_penerapan > batas_akhir:
            pesan.append("Penerapan setelah 31 Desember 2026, belum bisa dilaporkan tahun ini.")
        elif self.mulai_penerapan < batas_awal and not self.pengembangan_terbaru:
            pesan.append("Penerapan sebelum 2025. Isi waktu pengembangan terbaru, "
                         "atau inovasi ini tidak memenuhi syarat.")
        elif self.pengembangan_terbaru and not (batas_awal <= self.pengembangan_terbaru <= batas_akhir):
            pesan.append("Pengembangan terbaru di luar rentang 2025 sampai 2026.")
        return pesan

    @property
    def masalah_rancang_bangun(self):
        """Rancang bangun minimal 300 kata. Berlaku pada IID/IGA dan IIPD."""
        kata = len(self.rancang_bangun.split())
        return [f"Rancang bangun baru {kata} kata, minimal 300."] if kata < 300 else []

    @property
    def masalah_kelayakan(self):
        """Syarat IID/IGA: umur inovasi dan panjang rancang bangun, Lampiran I butir IV.B."""
        return self.masalah_umur + self.masalah_rancang_bangun

    @property
    def layak(self) -> bool:
        """Layak IID/IGA: syarat umur, 300 kata, dan indikator mandatori terisi."""
        return not self.masalah_kelayakan and not self.wajib_belum_terisi

    @property
    def masalah_kelayakan_iipd(self):
        """Syarat inovasi yang dihitung pada IIPD terverifikasi: tahap Penerapan dan rancang
        bangun 300 kata. IIPD tidak memakai syarat umur inovasi."""
        pesan = []
        if self.tahapan != self.PENERAPAN:
            pesan.append(f"Tahap masih {self.get_tahapan_display()}; IIPD hanya menilai tahap Penerapan.")
        return pesan + self.masalah_rancang_bangun

    @property
    def layak_iipd(self) -> bool:
        """Dihitung pada IIPD terverifikasi: tahap Penerapan, 300 kata, dan indikator
        mandatori terisi. Tanpa syarat umur inovasi."""
        return not self.masalah_kelayakan_iipd and not self.wajib_belum_terisi

    def __str__(self):
        return self.nama


def path_bukti(instance, filename):
    return (f"bukti/{instance.nilai.inovasi.periode.tahun}/{instance.nilai.inovasi.opd.kode}/"
            f"{instance.nilai.inovasi_id}/{filename}")


class NilaiSID(models.Model):
    """Parameter terpilih untuk satu indikator pada satu inovasi, beserta bukti
    dukungnya. Pilihan 0 berarti belum diisi dan bernilai nol."""

    MENUNGGU, DITERIMA, DITOLAK = "menunggu", "diterima", "ditolak"
    VERIFIKASI = [(MENUNGGU, "Menunggu"), (DITERIMA, "Diterima"), (DITOLAK, "Ditolak")]

    inovasi = models.ForeignKey(Inovasi, on_delete=models.CASCADE, related_name="nilai")
    indikator = models.ForeignKey(Indikator, on_delete=models.CASCADE, related_name="nilai_sid")

    pilihan = models.PositiveSmallIntegerField(
        default=0, validators=[MaxValueValidator(3)],
        help_text="0 belum diisi, 1-3 parameter terpilih")
    basis_ukur = models.CharField(max_length=2, blank=True,
                                  help_text="Untuk indikator 33, basis a sampai f")
    catatan = models.TextField(blank=True)
    tautan = models.URLField(blank=True, max_length=500)
    nomor_dokumen = models.CharField(
        max_length=150, blank=True,
        help_text="Nomor surat/dokumen bukti dukung. Dipakai indikator 16, 17, 18, 20, "
                  "21, 22, 23, 24, 28, 31 (SK, surat penugasan, undangan, dsb).")
    tanggal_dokumen = models.DateField(
        null=True, blank=True, help_text="Tanggal surat/dokumen bukti dukung.")

    verifikasi = models.CharField(max_length=15, choices=VERIFIKASI, default=MENUNGGU)
    catatan_verifikator = models.TextField(blank=True)
    diverifikasi_oleh = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True,
                                          on_delete=models.SET_NULL, related_name="+")
    # Cuplikan bukti pada saat verifikasi diputuskan -- dipakai verifikasi_efektif
    # untuk mengetahui persis berkas/tautan/pilihan mana yang sudah benar-benar
    # diperiksa. Begitu salah satu berubah, keputusan lama otomatis tidak
    # berlaku lagi tanpa endpoint mana pun perlu memanggil reset manual.
    verifikasi_bukti_berkas = models.JSONField(default=list, blank=True)
    verifikasi_bukti_tautan = models.CharField(max_length=500, blank=True)
    verifikasi_bukti_pilihan = models.PositiveSmallIntegerField(default=0)
    diperbarui_oleh = models.ForeignKey(settings.AUTH_USER_MODEL, null=True,
                                        on_delete=models.SET_NULL, related_name="+")
    diperbarui_pada = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = [("inovasi", "indikator")]
        ordering = ["indikator__nomor"]
        verbose_name = "Nilai SID"
        verbose_name_plural = "Nilai SID"

    @property
    def skor(self):
        """Sama seperti SPD -- parameter terpilih belum menyumbang skor sampai
        ada bukti dukung: berkas terunggah, atau tautan (dipakai saat berkas
        lebih dari 1 MB dan tidak lolos batas unggah)."""
        if not self.daftar_berkas.exists() and not self.tautan:
            return Decimal("0")
        return iga.skor_baris(self.indikator.bobot, self.pilihan)

    @property
    def verifikasi_efektif(self) -> str:
        """Status Diterima/Ditolak cuma berlaku selama bukti yang diperiksa
        verifikator (set berkas, tautan, dan pilihan persis saat itu) belum
        berubah. Begitu OPD atau verifikator sendiri menambah/menghapus
        berkas, mengedit tautan, atau mengganti pilihan -- baris ini otomatis
        kembali "menunggu", karena keputusan lama tidak lagi mengikat bukti
        yang sekarang ada."""
        if self.verifikasi == self.MENUNGGU:
            return self.MENUNGGU
        berkas_sekarang = sorted(b.id for b in self.daftar_berkas.all())
        cocok = (
            berkas_sekarang == sorted(self.verifikasi_bukti_berkas)
            and self.tautan == self.verifikasi_bukti_tautan
            and self.pilihan == self.verifikasi_bukti_pilihan
        )
        return self.verifikasi if cocok else self.MENUNGGU


class BerkasSID(models.Model):
    """Satu berkas bukti dukung untuk satu indikator SID pada satu inovasi.
    Banyak berkas boleh menumpuk pada indikator yang sama -- unggahan baru
    tidak menimpa yang lama."""

    nilai = models.ForeignKey(NilaiSID, on_delete=models.CASCADE, related_name="daftar_berkas")
    # Superset seluruh ekstensi yang mungkin diterima lintas indikator SID --
    # penyaringan yang sesungguhnya (per indikator: PDF saja, PDF+gambar untuk
    # 25/30, atau video saja untuk 35) dilakukan di endpoint unggah_berkas
    # lewat iga.ekstensi_sid_diizinkan(), karena ekstensi yang diizinkan
    # berbeda-beda per indikator dan FileExtensionValidator di sini tidak bisa
    # tahu indikator mana yang sedang diisi.
    berkas = models.FileField(
        upload_to=path_bukti,
        validators=[FileExtensionValidator(
            list(dict.fromkeys(iga.EKSTENSI_SID_DEFAULT + iga.EKSTENSI_SID_GAMBAR
                                + iga.EKSTENSI_SID_VIDEO)))])
    nama_asli = models.CharField(max_length=255, blank=True)
    diunggah_oleh = models.ForeignKey(settings.AUTH_USER_MODEL, null=True,
                                      on_delete=models.SET_NULL, related_name="+")
    diunggah_pada = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["diunggah_pada"]
        verbose_name = "Berkas SID"
        verbose_name_plural = "Berkas SID"


class LogAktivitas(models.Model):
    """Jejak audit. Wajib ada untuk data yang dipakai pengambilan keputusan."""

    pengguna = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL)
    aksi = models.CharField(max_length=60)
    objek = models.CharField(max_length=120, blank=True)
    ringkasan = models.TextField(blank=True)
    waktu = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-waktu"]
        verbose_name_plural = "Log aktivitas"

    @classmethod
    def catat(cls, pengguna, aksi, objek="", ringkasan=""):
        cls.objects.create(pengguna=pengguna, aksi=aksi, objek=str(objek), ringkasan=ringkasan)


class TiketMasuk(models.Model):
    """Tiket sekali pakai yang menukar hasil login Esa Office menjadi JWT SANDO.

    Setelah Esa Office membuktikan siapa penggunanya, backend mengalihkan browser
    ke frontend dengan tiket di fragmen URL (tidak pernah dikirim ke server atau
    tercatat di log); frontend menukarnya sekali lewat /api/auth/esa/tukar. Yang
    disimpan hanya SHA-256 tiket, dan masa berlakunya semenit.

    ``tantangan`` mengikat tiket ke browser yang memulai login: SHA-256 dari
    ``verifier`` acak yang hanya ada di sessionStorage browser itu. Tanpanya,
    penyerang yang punya akun Esa Office bisa menyodorkan tiket miliknya lewat
    tautan ke korban, dan korban masuk sebagai penyerang.
    """

    sidik = models.CharField(max_length=64, unique=True)
    pengguna = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="+")
    tantangan = models.CharField(max_length=43)
    kedaluwarsa = models.DateTimeField(db_index=True)
