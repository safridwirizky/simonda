import React, { useState } from 'react';
import { NilaiSPO } from '../types';
import { FileSpreadsheet, Check, ExternalLink, Trash2 } from 'lucide-react';
import { acceptBerkas, EKSTENSI_SPD } from '../api';

interface SPOViewProps {
  spoData: NilaiSPO[] | null;
  namaOpd: string;
  onUpdateSpo: (
    indikatorId: number,
    data: { pilihan: number; keterangan?: string; tautan?: string }
  ) => Promise<void>;
  onUploadBerkas: (indikatorId: number, file: File) => Promise<void>;
  onDeleteBerkas: (indikatorId: number, berkasId: number) => Promise<void>;
}

// Uraian skor SPD (juknis Bab VIII): skor 0 berarti tidak ada bukti/dukungan, 1-4 menurut uraian tiap indikator.
const uraianSkor = (item: NilaiSPO, skor: number): string =>
  [
    'Tidak ada bukti atau dukungan',
    item.parameter_1,
    item.parameter_2,
    item.parameter_3,
    item.parameter_4,
  ][skor] ?? '';

export const SPOView: React.FC<SPOViewProps> = ({
  spoData,
  namaOpd,
  onUpdateSpo,
  onUploadBerkas,
  onDeleteBerkas,
}) => {
  const [selectedSpo, setSelectedSpo] = useState<NilaiSPO | null>(null);
  const [editPilihan, setEditPilihan] = useState<number>(0);
  const [editKeterangan, setEditKeterangan] = useState<string>('');
  const [editTautan, setEditTautan] = useState<string>('');
  const [uploadingFiles, setUploadingFiles] = useState<File[]>([]);
  const [saving, setSaving] = useState(false);
  const [deletingId, setDeletingId] = useState<number | null>(null);

  if (!spoData) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <div className="animate-spin rounded-full h-10 w-10 border-b-2 border-emerald-600"></div>
      </div>
    );
  }

  const totalSkor = spoData.reduce((sum, item) => sum + item.skor, 0);
  const totalSkorMaks = spoData.reduce((sum, item) => sum + item.skor_maks, 0);
  const skorSpdLokal = totalSkorMaks ? (totalSkor / totalSkorMaks) * 100 : 0;

  const openModal = (item: NilaiSPO) => {
    setSelectedSpo(item);
    setEditPilihan(item.pilihan);
    setEditKeterangan(item.keterangan || '');
    setEditTautan(item.tautan || '');
    setUploadingFiles([]);
  };

  const handleSaveSpd = async () => {
    if (!selectedSpo) return;
    setSaving(true);
    try {
      await onUpdateSpo(selectedSpo.indikator_id, {
        pilihan: editPilihan,
        keterangan: editKeterangan,
        tautan: editTautan,
      });
      for (const file of uploadingFiles) {
        await onUploadBerkas(selectedSpo.indikator_id, file);
      }
      setSelectedSpo(null);
    } catch (e: any) {
      alert(e.message || 'Gagal menyimpan indikator SPD.');
    } finally {
      setSaving(false);
    }
  };

  const handleDeleteBerkas = async (berkasId: number) => {
    if (!selectedSpo) return;
    if (!confirm('Hapus berkas ini? Berkas akan dihapus permanen dari penyimpanan.')) return;
    setDeletingId(berkasId);
    try {
      await onDeleteBerkas(selectedSpo.indikator_id, berkasId);
      setSelectedSpo({
        ...selectedSpo,
        berkas: selectedSpo.berkas.filter((b) => b.id !== berkasId),
      });
    } catch (e: any) {
      alert(e.message || 'Gagal menghapus berkas.');
    } finally {
      setDeletingId(null);
    }
  };

  return (
    <div className="space-y-6">

      {/* Header Banner */}
      <div className="bg-white rounded-2xl p-6 border border-slate-200 shadow-sm flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <div className="flex items-center space-x-2 text-xs font-bold text-emerald-600 mb-1 uppercase tracking-wider">
            <FileSpreadsheet className="w-4 h-4" />
            <span>Satuan Perangkat Daerah (SPD)</span>
          </div>
          <h1 className="text-2xl font-extrabold text-slate-900 tracking-tight">6 Indikator Ekosistem Inovasi</h1>
          <p className="text-xs text-slate-500 mt-1 max-w-xl">
            Komitmen, perencanaan, pendanaan, sumber daya, kolaborasi, dan evaluasi inovasi pada satu
            Perangkat Daerah/Unit Pelaksana. Skor 0&ndash;4 per indikator, diisi langsung oleh admin OPD
            berdasarkan bukti dukung. Skor SPD = jumlah nilai &divide; 24 &times; 100.
          </p>
        </div>

        <div className="bg-slate-900 text-white rounded-xl p-4 text-center shrink-0">
          <div className="text-[11px] text-slate-400 font-semibold uppercase">Total Skor SPD</div>
          <div className="text-3xl font-black text-emerald-400">
            {totalSkor.toFixed(0)} <span className="text-sm text-slate-400 font-normal">/ {totalSkorMaks.toFixed(0)}</span>
          </div>
          <div className="text-[11px] text-slate-400 mt-0.5">Skor SPD lokal {skorSpdLokal.toFixed(2).replace('.', ',')}</div>
        </div>
      </div>

      {/* OPD selalu OPD akun yang masuk (admin OPD); tidak bisa memilih OPD lain */}
      <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-4 text-xs text-slate-600">
        Anda mengisi Satuan Perangkat Daerah untuk <b className="text-slate-900">{namaOpd}</b>. Halaman ini hanya
        tersedia bagi admin OPD.
      </div>

      {/* Indikator List */}
      <div className="space-y-3">
        {spoData.map((item) => {
          const isFilled = item.pilihan > 0;
          const hasBukti = item.berkas.length > 0 || !!item.tautan;
          return (
            <div
              key={item.indikator_id}
              onClick={() => openModal(item)}
              className="bg-white p-5 rounded-2xl border border-slate-200 hover:border-emerald-500/50 hover:shadow-sm transition cursor-pointer flex flex-col sm:flex-row sm:items-center justify-between gap-4"
            >
              <div className="space-y-1.5">
                <div className="flex items-center space-x-2">
                  <span className="px-2.5 py-0.5 bg-slate-900 text-white font-black text-xs rounded">
                    SPD {item.kode}
                  </span>
                  <span className="text-sm font-bold text-slate-900">{item.nama}</span>
                </div>

                <div className="text-xs text-slate-500">
                  Variabel: <span className="font-semibold text-slate-700">{item.variabel}</span> &bull; Bobot: {item.bobot}
                </div>

                {isFilled ? (
                  <p className={`text-xs font-medium ${hasBukti ? 'text-emerald-700' : 'text-amber-600'}`}>
                    Skor Terpilih ({item.pilihan}): {uraianSkor(item, item.pilihan)}
                    {!hasBukti && ' — skor belum terhitung, menunggu berkas atau tautan'}
                  </p>
                ) : (
                  <p className="text-xs text-rose-500 font-medium italic">Belum dinilai</p>
                )}
              </div>

              <div className="flex items-center space-x-4 shrink-0 self-end sm:self-center">
                <div className="text-right">
                  <div className="text-[11px] text-slate-400 font-medium">Skor Baris</div>
                  <div className="text-sm font-extrabold text-slate-900">
                    {item.skor} <span className="text-xs text-slate-400 font-normal">/ {item.skor_maks}</span>
                  </div>
                </div>

                {isFilled && (
                  hasBukti ? (
                    <span className="inline-flex items-center space-x-1 px-2.5 py-1 rounded-full text-xs font-bold bg-emerald-100 text-emerald-800">
                      <Check className="w-3.5 h-3.5" />
                      <span>
                        {item.berkas.length > 1
                          ? `Terisi (${item.berkas.length} berkas)`
                          : item.berkas.length === 1
                          ? 'Terisi'
                          : 'Terisi (tautan)'}
                      </span>
                    </span>
                  ) : (
                    <span className="inline-flex items-center space-x-1 px-2.5 py-1 rounded-full text-xs font-bold bg-amber-100 text-amber-800">
                      <span>Menunggu Bukti</span>
                    </span>
                  )
                )}
              </div>
            </div>
          );
        })}
      </div>

      {/* Modal for SPD Indicator Selection */}
      {selectedSpo && (
        <div className="fixed inset-0 z-50 bg-slate-950/60 backdrop-blur-xs flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl max-w-xl w-full max-h-[90vh] overflow-y-auto p-6 shadow-2xl border border-slate-200 space-y-4">

            <div className="flex items-center justify-between border-b pb-3">
              <div>
                <span className="px-2 py-0.5 bg-slate-900 text-white font-bold text-xs rounded mr-2">
                  SPD {selectedSpo.kode}
                </span>
                <h3 className="text-base font-bold text-slate-900 inline">
                  {selectedSpo.nama}
                </h3>
              </div>
              <button onClick={() => setSelectedSpo(null)} className="text-slate-400 font-bold text-lg">
                &times;
              </button>
            </div>

            {/* Data dukung yang diminta juknis */}
            {selectedSpo.panduan && (
              <div className="p-3 rounded-xl bg-slate-50 border border-slate-200 text-[11px] text-slate-600">
                <span className="block font-bold text-slate-700 mb-0.5">Data dukung yang diminta:</span>
                {selectedSpo.panduan}
              </div>
            )}

            {/* Skor 0-4 */}
            <div className="space-y-2 text-xs">
              <label className="block font-bold text-slate-700">Pilih Skor (0 sampai 4):</label>
              {[0, 1, 2, 3, 4].map((val) => ({ val, label: `${val} - ${uraianSkor(selectedSpo, val)}` })).map((opt) => (
                <div
                  key={opt.val}
                  onClick={() => setEditPilihan(opt.val)}
                  className={`p-3 rounded-xl border cursor-pointer transition ${
                    editPilihan === opt.val
                      ? 'border-emerald-500 bg-emerald-50 font-bold text-emerald-950'
                      : 'border-slate-200 bg-slate-50 text-slate-700'
                  }`}
                >
                  {opt.label}
                </div>
              ))}
            </div>

            <div className="space-y-3 pt-2 text-xs">
              <div>
                <label className="block font-semibold text-slate-700 mb-1">
                  Link Tautan / Dokumen Pendukung
                </label>
                <p className="text-[11px] text-slate-500 mb-1">
                  Berkas di atas 1MB tidak bisa diunggah langsung — isi tautan Google Drive
                  atau sejenisnya di sini sebagai gantinya, skor tetap terhitung.
                </p>
                <input
                  type="url"
                  placeholder="https://..."
                  value={editTautan}
                  onChange={(e) => setEditTautan(e.target.value)}
                  className="w-full p-2.5 border border-slate-200 rounded-xl"
                />
              </div>

              <div>
                <label className="block font-semibold text-slate-700 mb-1">Keterangan</label>
                <input
                  type="text"
                  placeholder="Nomor SK / Perda / Laporan..."
                  value={editKeterangan}
                  onChange={(e) => setEditKeterangan(e.target.value)}
                  className="w-full p-2.5 border border-slate-200 rounded-xl"
                />
              </div>

              <div>
                <label className="block font-semibold text-slate-700 mb-1">
                  Berkas Bukti Dukung Terunggah
                </label>
                {selectedSpo.berkas.length > 0 ? (
                  <ul className="space-y-1 mb-2">
                    {selectedSpo.berkas.map((b) => (
                      <li
                        key={b.id}
                        className="flex items-center justify-between gap-2 bg-slate-50 border border-slate-200 rounded-lg px-2.5 py-1.5"
                      >
                        <a
                          href={b.url}
                          target="_blank"
                          rel="noreferrer"
                          className="inline-flex items-center space-x-1 text-emerald-600 font-semibold hover:underline min-w-0"
                        >
                          <ExternalLink className="w-3.5 h-3.5 shrink-0" />
                          <span className="truncate">{b.nama_asli}</span>
                        </a>
                        <button
                          type="button"
                          disabled={deletingId === b.id}
                          onClick={() => handleDeleteBerkas(b.id)}
                          className="text-rose-500 hover:text-rose-700 shrink-0 disabled:opacity-50"
                          title="Hapus berkas ini"
                        >
                          <Trash2 className="w-3.5 h-3.5" />
                        </button>
                      </li>
                    ))}
                  </ul>
                ) : (
                  <p className="text-slate-400 italic mb-2">Belum ada berkas diunggah.</p>
                )}
              </div>

              <div>
                <label className="block font-semibold text-slate-700 mb-1">
                  Tambah Berkas Baru (boleh lebih dari satu, maks 1MB per berkas, format PDF)
                </label>
                {editPilihan > 0 && selectedSpo.berkas.length === 0 && uploadingFiles.length === 0 && !editTautan && (
                  <p className="text-[11px] text-amber-600 font-semibold mb-1">
                    Skor baris ini tetap 0 sampai ada berkas atau tautan — skor saja tidak cukup.
                  </p>
                )}
                <input
                  type="file"
                  multiple
                  accept={acceptBerkas(EKSTENSI_SPD)}
                  onChange={(e) => setUploadingFiles(Array.from(e.target.files || []))}
                  className="w-full text-xs text-slate-500 file:mr-3 file:py-1.5 file:px-3 file:rounded-lg file:border-0 file:text-xs file:font-semibold file:bg-slate-100 file:text-slate-700 hover:file:bg-slate-200"
                />
                {uploadingFiles.length > 0 && (
                  <p className="text-[11px] text-slate-500 mt-1">
                    {uploadingFiles.length} berkas dipilih, akan diunggah saat disimpan.
                  </p>
                )}
              </div>
            </div>

            <div className="flex justify-end space-x-2 pt-3 border-t">
              <button onClick={() => setSelectedSpo(null)} className="px-4 py-2 text-xs font-semibold text-slate-600">
                Batal
              </button>
              <button
                disabled={saving}
                onClick={handleSaveSpd}
                className="px-5 py-2 bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-bold text-xs rounded-xl shadow"
              >
                {saving ? 'Menyimpan...' : 'Simpan SPD'}
              </button>
            </div>

          </div>
        </div>
      )}

    </div>
  );
};
