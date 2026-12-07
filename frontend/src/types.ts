export interface OPD {
  id: number;
  kode: string;
  nama: string;
  singkatan?: string;
  aktif?: boolean;
}

export interface UserProfile {
  id: number;
  username: string;
  nama: string;
  peran: 'admin' | 'verifikator' | 'operator';
  bisa_verifikasi: boolean;
  // Operator yang ditunjuk verifikator sebagai admin OPD-nya: boleh mengisi Satuan Perangkat
  // Daerah (SPO) untuk OPD itu. bisa_kelola_spo = operator + is_admin_opd + punya OPD.
  is_admin_opd: boolean;
  bisa_kelola_spo: boolean;
  opd?: OPD | null;
}

export interface AkunOPD {
  id: number;
  username: string;
  nama: string;
  opd: OPD;
  nip?: string;
  telepon?: string;
  is_active: boolean;
  is_admin_opd: boolean;
}

export interface Periode {
  id: number;
  tahun: number;
  window_buka?: string | null;
  window_tutup?: string | null;
  pembagi_minimal: number;
  min_urusan_yandas: number;
  aktif: boolean;
  catatan?: string;
}

export interface Indikator {
  id: number;
  periode_id: number;
  // spd = Satuan Pemerintah Daerah (IID kabupaten), spo = Satuan Perangkat Daerah (IIPD per OPD)
  aspek: 'spd' | 'spo' | 'sid';
  nomor: number;
  sub: string;
  kode: string;
  variabel: string;
  nama: string;
  bobot: number;
  skor_maks: number;
  wajib: boolean;
  parameter_1: string;
  parameter_2: string;
  parameter_3: string;
  parameter_4?: string; // hanya indikator SPO (skor 0-4)
  panduan?: string;
  aktif: boolean;
}

export interface BerkasFile {
  id: number;
  url: string;
  nama_asli: string;
  diunggah_pada: string;
}

export interface NilaiBukti {
  indikator_id: number;
  kode: string;
  nomor: number;
  variabel: string;
  nama_indikator: string;
  bobot: number;
  wajib: boolean;
  parameter_1: string;
  parameter_2: string;
  parameter_3: string;
  panduan?: string; // bukti dukung yang diminta juknis
  pilihan: number; // 0, 1, 2, 3
  basis_ukur?: string;
  skor: number;
  skor_maks: number;
  catatan?: string;
  tautan?: string;
  nomor_dokumen?: string;
  tanggal_dokumen?: string | null;
  berkas: BerkasFile[];
  verifikasi: 'menunggu' | 'diterima' | 'ditolak';
  catatan_verifikator?: string;
  diperbarui_pada?: string | null;
}

export interface InovasiRingkas {
  id: number;
  nama: string;
  tahapan: 'inisiatif' | 'uji_coba' | 'penerapan';
  jenis: 'digital' | 'non_digital';
  bentuk: 'tata_kelola' | 'pelayanan_publik' | 'lainnya';
  urusan: string;
  status: 'draft' | 'diajukan' | 'revisi' | 'terverifikasi';
  opd: OPD;
  skor_klaim: number;
  skor_terverifikasi: number;
  persen_terverifikasi: number;
  klasifikasi_kematangan: 'danger' | 'warning' | 'hijau';
  layak: boolean;
  diperbarui_pada: string;
}

export interface InovasiDetail extends InovasiRingkas {
  inisiator: string;
  nama_inisiator?: string;
  klasifikasi: string;
  lintang?: number | null;
  bujur?: number | null;
  asta_cita?: string;
  pkpn_klaster?: string;
  pkpn_program?: string;
  mulai_uji_coba?: string | null;
  mulai_penerapan?: string | null;
  pengembangan_terbaru?: string | null;
  rancang_bangun: string;
  tujuan: string;
  manfaat: string;
  hasil: string;
  anggaran?: number | null;
  sumber_anggaran?: string;
  pic_nama?: string;
  pic_kontak?: string;
  catatan_internal?: string;
  catatan_verifikasi?: string;
  diajukan_pada?: string | null;
  diverifikasi_pada?: string | null;
  bisa_diubah: boolean;
  masalah_kelayakan: string[];
  wajib_belum_terisi: string[];
  bukti: NilaiBukti[];
}

export interface NilaiSPD {
  indikator_id: number;
  kode: string;
  variabel: string;
  nama: string;
  bobot: number;
  wajib: boolean;
  parameter_1: string;
  parameter_2: string;
  parameter_3: string;
  pilihan: number;
  skor: number;
  skor_maks: number;
  keterangan: string;
  tautan: string;
  berkas: BerkasFile[];
}

export interface ProyeksiHitungan {
  // IID kabupaten (akun Admin/Verifikator), rumus Lampiran I penuh. Selalu "daerah";
  // operator OPD melihat IIPD (ProyeksiIipd), bukan ini.
  mode: 'daerah' | 'perangkat_daerah';
  jumlah_inovasi: number;
  pembagi: number;
  skor_spd: number | null;
  skor_spd_maks: number | null;
  rata_kematangan: number;
  skor_jumlah_inovasi: number;
  skor_jumlah_inovasi_maks: number;
  skor_sid: number;
  skor_total: number;
  skor_total_maks: number;
  indeks: number;
  kategori: string;
  yandas_terpenuhi: number | null;
  yandas_kurang: number | null;
  yandas_terisi: string[];
  yandas_kosong: string[];
  kursi_kosong: number;
}

// Satuan Perangkat Daerah (SPO, IIPD): 6 indikator ekosistem, skor 0-4, per OPD.
// Berbeda dari NilaiSPD (Satuan Pemerintah Daerah, 15 indikator IID tingkat kabupaten).
export interface NilaiSPO {
  indikator_id: number;
  kode: string;
  variabel: string;
  nama: string;
  bobot: number;
  parameter_1: string;
  parameter_2: string;
  parameter_3: string;
  parameter_4: string;
  panduan: string; // data dukung yang diminta juknis
  pilihan: number; // 0-4
  skor: number;
  skor_maks: number;
  keterangan: string;
  tautan: string;
  berkas: BerkasFile[];
}

// Lima kategori nilai akhir IIPD (juknis IIPD). Terpisah dari kategori IID kabupaten.
export type KategoriIipd =
  | 'Belum Berkembang'
  | 'Kurang Inovatif'
  | 'Cukup Inovatif'
  | 'Inovatif'
  | 'Sangat Inovatif';

// IIPD satu OPD = skor_spd x bobot_spd% + skor_sipd x bobot_sipd%, skala 0-100.
// rata_kematangan = jumlah skor 20 indikator / pembagi, pembagi = MAX(2, jumlah_inovasi).
export interface ProyeksiIipd {
  jumlah_inovasi: number; // inovasi tahap Penerapan yang ikut dihitung
  pembagi: number; // MAX(2, jumlah_inovasi)
  kursi_kosong: number; // 2 - jumlah_inovasi (minimal 0)
  jumlah_inovasi_dihitung: number; // dibatasi batas_inovasi
  batas_inovasi: number;
  sisa_slot: number; // inovasi lagi sampai skor Jumlah Inovasi maksimum
  skor_spd_mentah: number; // jumlah nilai 6 indikator SPO (0-24)
  skor_spd_mentah_maks: number;
  skor_spd: number; // dinormalisasi 0-100
  rata_kematangan: number;
  skor_jumlah_inovasi: number;
  skor_jumlah_inovasi_maks: number;
  skor_sipd_mentah: number; // rata_kematangan + skor_jumlah_inovasi (0-187)
  skor_sipd_maks: number;
  skor_sipd: number; // dinormalisasi 0-100
  bobot_spd: number; // persen
  bobot_sipd: number; // persen
  indeks: number;
  kategori: KategoriIipd;
}

export interface RingkasanStatistik {
  tahun: number;
  total_inovasi: number;
  layak: number;
  menunggu_verifikasi: number;
  terverifikasi: number;
  opd_terlibat: number;
  opd_belum_lapor: number;
  // Admin/verifikator: IID kabupaten. Operator: null.
  proyeksi_klaim: ProyeksiHitungan | null;
  proyeksi_terverifikasi: ProyeksiHitungan | null;
  // Operator: IIPD OPD-nya sendiri. Admin/verifikator: null.
  opd: OPD | null;
  iipd_klaim: ProyeksiIipd | null;
  iipd_terverifikasi: ProyeksiIipd | null;
  per_tahapan: { label: string; jumlah: number }[];
  per_bentuk: { label: string; jumlah: number }[];
}

export interface RekapOPD {
  opd: OPD;
  jumlah: number;
  terverifikasi: number;
  layak: number;
  rata_skor_klaim: number;
  rata_skor_terverifikasi: number;
  jumlah_penerapan: number; // inovasi tahap Penerapan (yang dihitung IIPD)
  skor_spd: number; // skor SPO 0-100 milik OPD
  iipd_klaim: number;
  iipd_terverifikasi: number;
  kategori: KategoriIipd; // kategori IIPD, dari nilai terverifikasi
}
