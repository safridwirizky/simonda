import React from 'react';
import { RingkasanStatistik, UserProfile } from '../types';
import { KATEGORI_IIPD, URUTAN_KATEGORI_IIPD } from '../api';
import { Trophy, Info, PlusCircle, FileCheck, CheckCircle2, Zap, Building2 } from 'lucide-react';

interface DashboardIipdViewProps {
  stats: RingkasanStatistik | null;
  user: UserProfile | null;
  onOpenNewInovasi: () => void;
  onNavigateTab: (tab: 'inovasi' | 'spo') => void;
}

const fmt = (n: number) => n.toFixed(2).replace('.', ',');

// Dasbor akun operator: nilai Indeks Inovasi Perangkat Daerah (IIPD) OPD-nya sendiri.
// Akun Admin/Verifikator memakai DashboardView (skor IID kabupaten).
export const DashboardIipdView: React.FC<DashboardIipdViewProps> = ({
  stats,
  user,
  onOpenNewInovasi,
  onNavigateTab,
}) => {
  if (!stats) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <div className="animate-spin rounded-full h-10 w-10 border-b-2 border-emerald-600"></div>
      </div>
    );
  }

  const p = stats.iipd_terverifikasi;
  const pKlaim = stats.iipd_klaim;

  return (
    <div className="space-y-6">

      {/* Banner */}
      <div className="bg-gradient-to-r from-slate-900 via-slate-800 to-slate-900 rounded-2xl p-6 text-white shadow-xl border border-slate-800 relative overflow-hidden">
        <div className="absolute top-0 right-0 -mt-10 -mr-10 w-64 h-64 rounded-full bg-emerald-500/10 blur-3xl pointer-events-none"></div>
        <div className="relative z-10 flex flex-col md:flex-row md:items-center justify-between gap-6">
          <div>
            <div className="flex items-center space-x-2 text-emerald-400 text-xs font-bold uppercase tracking-wider mb-2">
              <Zap className="w-4 h-4" />
              <span>Indeks Inovasi Perangkat Daerah &bull; Tahun {stats.tahun}</span>
            </div>
            <h1 className="text-2xl sm:text-3xl font-extrabold text-white tracking-tight">
              {stats.opd ? stats.opd.nama : 'Indeks Inovasi Perangkat Daerah'}
            </h1>
            <p className="text-slate-300 text-sm mt-1 max-w-2xl">
              Nilai IIPD dihitung per Perangkat Daerah/Unit Pelaksana menurut Petunjuk Teknis IIPD Rote Ndao:
              Skor SPD &times; 25,2% + Skor SIPD &times; 74,8%.
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-3">
            <button
              onClick={onOpenNewInovasi}
              className="flex items-center space-x-2 px-4 py-2.5 rounded-xl bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-bold text-sm shadow-lg shadow-emerald-500/20 transition transform active:scale-95"
            >
              <PlusCircle className="w-4 h-4" />
              <span>Buat Inovasi Baru</span>
            </button>
          </div>
        </div>
      </div>

      {!p || !pKlaim ? (
        <div className="bg-amber-50 border border-amber-200 text-amber-800 rounded-2xl p-5 text-sm">
          Akun Anda belum terhubung ke Perangkat Daerah, sehingga nilai IIPD belum dapat dihitung. Hubungi
          verifikator Bapperida.
        </div>
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="lg:col-span-2 bg-white rounded-2xl p-6 shadow-sm border border-slate-200 flex flex-col justify-between">
            <div>
              <div className="flex items-center justify-between mb-4">
                <h2 className="text-lg font-bold text-slate-900 flex items-center space-x-2">
                  <Trophy className="w-5 h-5 text-amber-500" />
                  <span>Nilai IIPD Terverifikasi</span>
                </h2>
                <span className="text-xs bg-slate-100 text-slate-600 px-2.5 py-1 rounded-md font-semibold">
                  Skala 0 &ndash; 100
                </span>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-6 items-center my-2">
                <div className="bg-slate-50 rounded-xl p-5 border border-slate-100 text-center">
                  <div className="text-xs text-slate-500 font-bold uppercase tracking-wider mb-1">Nilai Akhir IIPD</div>
                  <div className="text-5xl font-black text-slate-900 tracking-tight">{fmt(p.indeks)}</div>
                  <div className="mt-3 inline-block">
                    <span className={`px-3 py-1 rounded-full text-xs font-bold tracking-wide ${KATEGORI_IIPD[p.kategori].badge}`}>
                      Kategori: {p.kategori}
                    </span>
                  </div>
                  <div className="text-[11px] text-slate-400 mt-2">Rentang {KATEGORI_IIPD[p.kategori].rentang}</div>
                </div>

                <div className="space-y-3">
                  <div className="p-3.5 rounded-xl bg-slate-50 border border-slate-100">
                    <div className="text-xs font-medium text-slate-500">Skor Klaim Mandiri OPD</div>
                    <div className="flex items-baseline space-x-2 mt-0.5">
                      <span className="text-2xl font-extrabold text-slate-700">{fmt(pKlaim.indeks)}</span>
                      <span className="text-xs text-slate-500">({pKlaim.kategori})</span>
                    </div>
                    <p className="text-[11px] text-slate-400 mt-1">
                      Memakai parameter yang dipilih OPD sendiri, sebelum verifikasi dan eliminasi inovasi yang belum layak.
                    </p>
                  </div>

                  <div className="p-3.5 rounded-xl bg-emerald-50/60 border border-emerald-100">
                    <div className="text-xs font-semibold text-emerald-900">Persyaratan Minimal Pembagi</div>
                    <div className="text-xs text-emerald-700 mt-0.5">
                      {p.kursi_kosong > 0
                        ? `Baru ${p.jumlah_inovasi} inovasi Penerapan terverifikasi. Pembagi rata-rata minimal 2, jadi ${p.kursi_kosong} slot masih kosong dan menurunkan skor rata-rata.`
                        : `Pembagi rata-rata saat ini ${p.pembagi} (${p.jumlah_inovasi} inovasi Penerapan terverifikasi).`}
                      {p.sisa_slot > 0
                        ? ` Skor Jumlah Inovasi maksimum tercapai pada ${p.batas_inovasi} inovasi.`
                        : ` Batas ${p.batas_inovasi} inovasi pada skor Jumlah Inovasi tercapai.`}
                    </div>
                  </div>
                </div>
              </div>
            </div>

            {/* Rincian rumus */}
            <div className="pt-4 border-t border-slate-100 mt-4 space-y-3 text-xs">
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <div className="p-3 rounded-lg bg-slate-50">
                  <div className="flex items-center justify-between">
                    <span className="text-slate-500 font-semibold">Skor SPD (bobot {fmt(p.bobot_spd)}%)</span>
                    <span className="text-base font-extrabold text-slate-900">{fmt(p.skor_spd)}</span>
                  </div>
                  <div className="text-[11px] text-slate-400 mt-1">
                    Jumlah nilai 6 indikator {p.skor_spd_mentah} / {p.skor_spd_mentah_maks} &times; 100
                  </div>
                  {user?.bisa_kelola_spo ? (
                    <button
                      onClick={() => onNavigateTab('spo')}
                      className="text-[11px] text-emerald-600 font-semibold hover:underline mt-1"
                    >
                      Isi Satuan Perangkat Daerah &rarr;
                    </button>
                  ) : (
                    <div className="text-[11px] text-slate-400 mt-1">Diisi oleh admin OPD.</div>
                  )}
                </div>
                <div className="p-3 rounded-lg bg-slate-50">
                  <div className="flex items-center justify-between">
                    <span className="text-slate-500 font-semibold">Skor SIPD (bobot {fmt(p.bobot_sipd)}%)</span>
                    <span className="text-base font-extrabold text-slate-900">{fmt(p.skor_sipd)}</span>
                  </div>
                  <div className="text-[11px] text-slate-400 mt-1">
                    ({p.rata_kematangan} + {p.skor_jumlah_inovasi}) / {p.skor_sipd_maks} &times; 100
                  </div>
                </div>
              </div>
              <div className="grid grid-cols-2 gap-3 text-center">
                <div className="p-2.5 rounded-lg bg-slate-50">
                  <span className="text-slate-500 font-medium block">Rata Kematangan (20 Indikator)</span>
                  <span className="text-base font-bold text-slate-900">{p.rata_kematangan} / 111</span>
                  <span className="text-[10px] text-slate-400 block">dibagi MAX(2, n) = {p.pembagi}</span>
                </div>
                <div className="p-2.5 rounded-lg bg-slate-50">
                  <span className="text-slate-500 font-medium block">Skor Jumlah Inovasi</span>
                  <span className="text-base font-bold text-slate-900">
                    {p.skor_jumlah_inovasi} / {p.skor_jumlah_inovasi_maks}
                  </span>
                  <span className="text-[10px] text-slate-400 block">{p.jumlah_inovasi_dihitung} &times; 7,6</span>
                </div>
              </div>
            </div>
          </div>

          {/* Cara membaca nilai */}
          <div className="bg-slate-900 text-white rounded-2xl p-6 shadow-sm border border-slate-800 flex flex-col justify-between">
            <div>
              <h3 className="text-base font-bold text-white flex items-center space-x-2 mb-3">
                <Info className="w-5 h-5 text-amber-400" />
                <span>Cara Nilai Dihitung</span>
              </h3>
              <div className="space-y-2 text-xs text-slate-300">
                <p>
                  <b className="text-white">SPD</b>: 6 indikator ekosistem, skor 0&ndash;4, diisi admin OPD dengan bukti dukung.
                </p>
                <p>
                  <b className="text-white">SIPD</b>: jumlah skor 20 indikator seluruh inovasi tahap <b>Penerapan</b> dibagi
                  MAX(2, n), ditambah n &times; 7,6 untuk Jumlah Inovasi (paling banyak {p?.batas_inovasi ?? 10} inovasi).
                </p>
                <p className="text-amber-300">
                  Inovasi Inisiatif atau Uji Coba belum dinilai. Indikator tanpa bukti dukung bernilai 0.
                </p>
                <p>
                  Nilai terverifikasi memerlukan rancang bangun minimal 300 kata dan indikator mandatori terisi.
                  Syarat umur inovasi <b className="text-white">tidak</b> berlaku pada IIPD (hanya pada IID/IGA).
                </p>
              </div>
            </div>

            {p && (
              <div className="mt-4 space-y-1.5">
                <span className="text-slate-400 font-semibold block text-[11px] uppercase tracking-wider">
                  Kategori nilai akhir
                </span>
                {[...URUTAN_KATEGORI_IIPD].reverse().map((k) => (
                  <div
                    key={k}
                    className={`flex items-center justify-between text-[11px] px-2.5 py-1 rounded-md ${
                      k === p.kategori ? 'bg-white/10 text-white font-bold' : 'text-slate-400'
                    }`}
                  >
                    <span>{k}</span>
                    <span>{KATEGORI_IIPD[k].rentang}</span>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      )}

      {/* Metrics Row */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-sm flex items-center space-x-3">
          <div className="p-3 bg-blue-50 text-blue-600 rounded-lg">
            <FileCheck className="w-5 h-5" />
          </div>
          <div>
            <div className="text-xs text-slate-500 font-semibold">Total Inovasi</div>
            <div className="text-2xl font-extrabold text-slate-900">{stats.total_inovasi}</div>
          </div>
        </div>

        <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-sm flex items-center space-x-3">
          <div className="p-3 bg-emerald-50 text-emerald-600 rounded-lg">
            <CheckCircle2 className="w-5 h-5" />
          </div>
          <div>
            <div className="text-xs text-slate-500 font-semibold">Terverifikasi</div>
            <div className="text-2xl font-extrabold text-emerald-600">{stats.terverifikasi}</div>
          </div>
        </div>

        <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-sm flex items-center space-x-3">
          <div className="p-3 bg-purple-50 text-purple-600 rounded-lg">
            <Zap className="w-5 h-5" />
          </div>
          <div>
            <div className="text-xs text-slate-500 font-semibold">Dihitung IIPD (Terverifikasi)</div>
            <div className="text-2xl font-extrabold text-purple-600">{p?.jumlah_inovasi ?? 0}</div>
          </div>
        </div>

        <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-sm flex items-center space-x-3">
          <div className="p-3 bg-amber-50 text-amber-600 rounded-lg">
            <Building2 className="w-5 h-5" />
          </div>
          <div>
            <div className="text-xs text-slate-500 font-semibold">Menunggu Verifikasi</div>
            <div className="text-2xl font-extrabold text-slate-900">{stats.menunggu_verifikasi}</div>
          </div>
        </div>
      </div>

      {/* Breakdown Lists Row */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="bg-white rounded-2xl p-5 border border-slate-200 shadow-sm">
          <h3 className="text-sm font-bold text-slate-900 mb-4 flex items-center justify-between">
            <span>Inovasi Menurut Tahapan</span>
            <button onClick={() => onNavigateTab('inovasi')} className="text-xs text-emerald-600 font-semibold hover:underline">
              Lihat Semua &rarr;
            </button>
          </h3>
          <div className="space-y-3">
            {stats.per_tahapan.map((t) => {
              const pct = stats.total_inovasi ? Math.round((t.jumlah / stats.total_inovasi) * 100) : 0;
              return (
                <div key={t.label} className="space-y-1">
                  <div className="flex justify-between text-xs font-semibold">
                    <span className="text-slate-700">{t.label}</span>
                    <span className="text-slate-900">{t.jumlah} ({pct}%)</span>
                  </div>
                  <div className="w-full bg-slate-100 rounded-full h-2">
                    <div className="bg-emerald-500 h-2 rounded-full transition-all duration-500" style={{ width: `${pct}%` }}></div>
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        <div className="bg-white rounded-2xl p-5 border border-slate-200 shadow-sm">
          <h3 className="text-sm font-bold text-slate-900 mb-4 flex items-center justify-between">
            <span>Inovasi Menurut Bentuk</span>
            <button onClick={() => onNavigateTab('inovasi')} className="text-xs text-emerald-600 font-semibold hover:underline">
              Lihat Semua &rarr;
            </button>
          </h3>
          <div className="space-y-3">
            {stats.per_bentuk.map((b) => {
              const pct = stats.total_inovasi ? Math.round((b.jumlah / stats.total_inovasi) * 100) : 0;
              return (
                <div key={b.label} className="space-y-1">
                  <div className="flex justify-between text-xs font-semibold">
                    <span className="text-slate-700 truncate max-w-[220px]">{b.label}</span>
                    <span className="text-slate-900">{b.jumlah} ({pct}%)</span>
                  </div>
                  <div className="w-full bg-slate-100 rounded-full h-2">
                    <div className="bg-blue-500 h-2 rounded-full transition-all duration-500" style={{ width: `${pct}%` }}></div>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </div>
    </div>
  );
};
