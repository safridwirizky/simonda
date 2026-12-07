"""Menerapkan katalog IIPD pada data yang sudah ada. Tidak ada data yang dihapus.

  * Indikator SID dinomori ulang 16-35 -> 1-20 (penomoran lokal juknis IIPD) dan diisi
    bukti dukungnya. Teks, bobot, dan penanda mandatori tidak diubah: 20 indikator SIPD
    sama persis dengan 20 indikator SID IID. NilaiSID (nilai, bukti, status verifikasi)
    tertaut lewat kunci asing, jadi semua data inovasi tetap utuh.
  * Enam indikator SPO (Satuan Perangkat Daerah, IIPD) dibuat untuk tiap periode. Nilainya
    kosong sampai admin OPD mengisinya.
  * Indikator SPD (15 indikator IID tingkat kabupaten) tidak disentuh.
"""
from django.db import migrations

from inovasi import iga

OFFSET_NOMOR_SID_LAMA = 15  # SID lama 16-35 -> baru 1-20


def terapkan(apps, schema_editor):
    Periode = apps.get_model("inovasi", "Periode")
    Indikator = apps.get_model("inovasi", "Indikator")

    for periode in Periode.objects.all():
        # Urut naik: 16->1 membebaskan nomor 16 sebelum 31 pindah ke sana.
        lama = list(Indikator.objects.filter(periode=periode, aspek="sid", nomor__gte=16)
                    .order_by("nomor"))
        for ind in lama:
            ind.nomor -= OFFSET_NOMOR_SID_LAMA
            ind.panduan = iga.panduan("sid", ind.nomor)
            ind.save(update_fields=["nomor", "panduan"])

        for nomor, sub, variabel, nama, bobot, wajib, params in iga.SPO:
            Indikator.objects.update_or_create(
                periode=periode, aspek="spo", nomor=nomor, sub=sub,
                defaults={"variabel": variabel, "nama": nama, "bobot": bobot, "wajib": wajib,
                          "aktif": True, "parameter_1": params[0], "parameter_2": params[1],
                          "parameter_3": params[2], "parameter_4": params[3],
                          "panduan": iga.panduan("spo", nomor)})


def kembalikan(apps, schema_editor):
    Indikator = apps.get_model("inovasi", "Indikator")
    # Urut turun: 20->35 membebaskan nomor 20 sebelum 5 pindah ke 20.
    for ind in list(Indikator.objects.filter(aspek="sid", nomor__lte=20).order_by("-nomor")):
        ind.nomor += OFFSET_NOMOR_SID_LAMA
        ind.panduan = ""
        ind.save(update_fields=["nomor", "panduan"])
    Indikator.objects.filter(aspek="spo").delete()  # NilaiSPO/BerkasSPO ikut lewat cascade


class Migration(migrations.Migration):

    dependencies = [
        ("inovasi", "0011_iipd_skema"),
    ]

    operations = [
        migrations.RunPython(terapkan, kembalikan),
    ]
