from pathlib import Path

import pandas as pd

from src.analysis import (
    dumbbell_data,
    gap_nasional,
    komposisi_status,
    pearson,
    ranking,
    titik_scatter_ipm,
    titik_scatter_miskin,
)
from src.config import CLEAN_DIR, DOCS_DIR, TANGGAL_AKSES, WILAYAH_ORDER


def _fmt_p(p: float) -> str:
    return "< 0,001" if p < 0.001 else f"= {p:.4f}"


def _arah_kekuatan(r_awal: float, r_akhir: float) -> str:
    selisih = abs(r_akhir) - abs(r_awal)
    if selisih > 0.03:
        return f"menguat sebesar {selisih:.3f} (nilai |r| naik dari {abs(r_awal):.3f} menjadi {abs(r_akhir):.3f})"
    if selisih < -0.03:
        return f"melemah sebesar {abs(selisih):.3f} (nilai |r| turun dari {abs(r_awal):.3f} menjadi {abs(r_akhir):.3f})"
    return f"relatif stabil (nilai |r| bergerak dari {abs(r_awal):.3f} menjadi {abs(r_akhir):.3f})"


def generate_insights(clean_dir: Path = CLEAN_DIR, out_path: Path = DOCS_DIR / "insights_draft.md") -> str:
    df = pd.read_csv(clean_dir / "dataset_final_long.csv")
    nas = pd.read_csv(clean_dir / "dataset_nasional.csv")

    # 1. Kesenjangan antar provinsi 2024 (Total).
    rank_2024 = ranking(df, 2024, "Perkotaan+Perdesaan")
    top1 = rank_2024.iloc[0]
    top2 = rank_2024.iloc[1]
    bot1 = rank_2024.iloc[-1]
    bot2 = rank_2024.iloc[-2]
    nas_2024_tot = float(
        nas[(nas["tahun"] == 2024) & (nas["tipe_daerah"] == "Perkotaan+Perdesaan")]["persen_internet"].iloc[0]
    )
    spread_2024 = float(top1["persen_internet"] - bot1["persen_internet"])

    # 2. Kesenjangan kota vs desa.
    gap_nas_2019 = gap_nasional(nas, 2019)
    gap_nas_2024 = gap_nasional(nas, 2024)
    dumb_2024 = dumbbell_data(df, 2024)
    gap_top1 = dumb_2024.iloc[0]
    gap_top2 = dumb_2024.iloc[1]
    gap_top3 = dumb_2024.iloc[2]
    gap_bot1 = dumb_2024.iloc[-1]

    # 3. Tren nasional 2019 -> 2024.
    def _nas_val(thn, tipe):
        return float(nas[(nas["tahun"] == thn) & (nas["tipe_daerah"] == tipe)]["persen_internet"].iloc[0])

    n19_tot, n24_tot = _nas_val(2019, "Perkotaan+Perdesaan"), _nas_val(2024, "Perkotaan+Perdesaan")
    n19_kot, n24_kot = _nas_val(2019, "Perkotaan"), _nas_val(2024, "Perkotaan")
    n19_des, n24_des = _nas_val(2019, "Perdesaan"), _nas_val(2024, "Perdesaan")

    papua_2023 = float(
        df[(df["provinsi"] == "PAPUA") & (df["tahun"] == 2023) & (df["tipe_daerah"] == "Perkotaan+Perdesaan")][
            "persen_internet"
        ].iloc[0]
    )
    papua_2024 = float(
        df[(df["provinsi"] == "PAPUA") & (df["tahun"] == 2024) & (df["tipe_daerah"] == "Perkotaan+Perdesaan")][
            "persen_internet"
        ].iloc[0]
    )

    # 4. Korelasi IPM vs Akses Internet (2019 vs 2024).
    sc_ipm_2019 = titik_scatter_ipm(df, 2019, "Perkotaan+Perdesaan")
    sc_ipm_2024 = titik_scatter_ipm(df, 2024, "Perkotaan+Perdesaan")
    st_ipm_19 = pearson(sc_ipm_2019["ipm"], sc_ipm_2019["persen_internet"])
    st_ipm_24 = pearson(sc_ipm_2024["ipm"], sc_ipm_2024["persen_internet"])
    tren_ipm_txt = _arah_kekuatan(st_ipm_19["r"], st_ipm_24["r"])

    # 5. Pola di bawah rata-rata nasional per wilayah pulau (2024).
    comp_tot = komposisi_status(df, "Perkotaan+Perdesaan")
    bawah_2024 = rank_2024[rank_2024["status_vs_nasional"] == "Di bawah rata-rata"]
    atas_2024 = rank_2024[rank_2024["status_vs_nasional"] == "Di atas rata-rata"]
    bawah_2019_row = comp_tot[(comp_tot["tahun"] == 2019) & (comp_tot["status_vs_nasional"] == "Di bawah rata-rata")].iloc[0]

    dist_wilayah_rows = []
    dist_wilayah_lines = []
    for wil in WILAYAH_ORDER:
        tot_w = int((rank_2024["wilayah_pulau"] == wil).sum())
        bwh_w = int((bawah_2024["wilayah_pulau"] == wil).sum())
        pct_w = (bwh_w / tot_w * 100.0) if tot_w > 0 else 0.0
        dist_wilayah_rows.append((pct_w, bwh_w, wil))
        dist_wilayah_lines.append(f"{wil}: {bwh_w} dari {tot_w} provinsi ({pct_w:.1f}%)")
    dist_wilayah_str = "; ".join(dist_wilayah_lines)
    top3_wil = [w for _, _, w in sorted(dist_wilayah_rows, key=lambda x: (-x[0], -x[1]))[:3]]
    top3_wil_str = f"{top3_wil[0]}, {top3_wil[1]}, dan {top3_wil[2]}"
    daftar_bawah_2024 = ", ".join(bawah_2024["provinsi"].tolist())

    # 6. Cadangan: Korelasi Kemiskinan P0 Maret vs Akses Internet (2019 vs 2024).
    sc_msk_2019 = titik_scatter_miskin(df, 2019, "Perkotaan+Perdesaan")
    sc_msk_2024 = titik_scatter_miskin(df, 2024, "Perkotaan+Perdesaan")
    st_msk_19 = pearson(sc_msk_2019["persen_miskin"], sc_msk_2019["persen_internet"])
    st_msk_24 = pearson(sc_msk_2024["persen_miskin"], sc_msk_2024["persen_internet"])
    tren_msk_txt = _arah_kekuatan(st_msk_19["r"], st_msk_24["r"])

    md = f"""# Draf Data Storytelling (Insight dan Rekomendasi)

> **Draf. Angka dihitung otomatis dari `dataset_final_long.csv`. Verifikasi sebelum masuk laporan.**  
> Sumber data: BPS (Susenas, IPM Metode Baru SP2010, dan Kemiskinan P0 Semester 1 Maret), diakses {TANGGAL_AKSES}.

---

## Insight 1: Ketimpangan Akses Internet antar Provinsi Masih Lebar di Balik Rata-rata Nasional

- **Insight:** Pada tahun 2024, rata-rata nasional akses internet sebesar {nas_2024_tot:.2f}% menyembunyikan jarak {spread_2024:.2f} poin persentase antara provinsi tertinggi ({top1['provinsi']}) dan terendah ({bot1['provinsi']}).
- **Evidence:** Grafik **V2 (Bar Ranking Provinsi)** dan **V3 (Peta Choropleth 38 Provinsi)** tahun 2024 tipe `Perkotaan+Perdesaan`. {top1['provinsi']} menempati peringkat pertama sebesar {top1['persen_internet']:.2f}% ({top1['selisih_dari_nasional']:+.2f} poin dari nasional), diikuti {top2['provinsi']} sebesar {top2['persen_internet']:.2f}%. Di posisi terbawah terdapat {bot1['provinsi']} sebesar {bot1['persen_internet']:.2f}% ({bot1['selisih_dari_nasional']:+.2f} poin dari nasional) dan {bot2['provinsi']} sebesar {bot2['persen_internet']:.2f}%.
- **Interpretation:** Evaluasi berbasis angka nasional semata tidak menangkap ketertinggalan ekstrem pada provinsi terbawah, terutama wilayah baru hasil pemekaran di Papua yang baru terukur terpisah pada 2024.
- **Recommendation:** Pemerintah pusat dan daerah perlu memprioritaskan alokasi pembangunan jaringan telekomunikasi dan akses internet publik pada kelompok provinsi peringkat terbawah, dimulai dari {bot1['provinsi']} dan {bot2['provinsi']}.

---

## Insight 2: Kesenjangan Perkotaan dan Perdesaan Sangat Tajam di Wilayah Timur

- **Insight:** Meskipun selisih akses internet perkotaan dan perdesaan nasional menyempit menjadi {gap_nas_2024:.2f} poin pada 2024, kesenjangan di tingkat provinsi masih mencapai {gap_top1['gap_kota_desa']:.2f} poin pada {gap_top1['provinsi']}.
- **Evidence:** Grafik **V4 (Dumbbell Chart Kota vs Desa)** tahun 2024 (37 provinsi dengan data lengkap; DKI Jakarta tidak memiliki perdesaan) dan **V1 (Tren Nasional)**. Tiga provinsi dengan kesenjangan terbesar pada 2024 adalah {gap_top1['provinsi']} ({gap_top1['perkotaan']:.2f}% kota vs {gap_top1['perdesaan']:.2f}% desa, gap {gap_top1['gap_kota_desa']:.2f} poin), {gap_top2['provinsi']} ({gap_top2['perkotaan']:.2f}% vs {gap_top2['perdesaan']:.2f}%, gap {gap_top2['gap_kota_desa']:.2f} poin), dan {gap_top3['provinsi']} ({gap_top3['perkotaan']:.2f}% vs {gap_top3['perdesaan']:.2f}%, gap {gap_top3['gap_kota_desa']:.2f} poin). Sebagai pembanding, kesenjangan terkecil tercatat di {gap_bot1['provinsi']} sebesar {gap_bot1['gap_kota_desa']:.2f} poin. (Catatan kehati-hatian: angka 4 DOB Papua baru tersedia pada 2024 sehingga belum memiliki pembanding tren sebelum pemekaran, sedangkan data KEP. RIAU tahun 2022 memiliki anomali sumber BPS.)
- **Interpretation:** Hambatan akses di provinsi timur terkonsentrasi kuat pada kawasan perdesaan, sementara wilayah perkotaannya relatif jauh lebih tinggi. Kondisi ini menunjukkan persoalan infrastruktur menjangkau desa pedalaman yang bersifat struktural.
- **Recommendation:** Intervensi infrastruktur (BTS, jaringan serat optik, atau konektivitas satelit) dan literasi digital perlu diarahkan secara spesifik ke wilayah perdesaan pada provinsi dengan gap kota-desa di atas 30 poin, bukan hanya memusat di ibu kota provinsi.

---

## Insight 3: Akses Internet Nasional Konsisten Naik 2019-2024 dengan Penyempitan Gap Kota-Desa

- **Insight:** Selama 2019 sampai 2024, akses internet nasional naik {n24_tot - n19_tot:.2f} poin (dari {n19_tot:.2f}% menjadi {n24_tot:.2f}%) dan kesenjangan perkotaan terhadap perdesaan nasional menyempit sebesar {gap_nas_2019 - gap_nas_2024:.2f} poin.
- **Evidence:** Grafik **V1 (Line Chart Tren Nasional)** dan **V8 (Distribusi Boxplot 2019-2024)**. Pada 2019 sampai 2024, akses Perkotaan naik dari {n19_kot:.2f}% menjadi {n24_kot:.2f}% (+{n24_kot - n19_kot:.2f} poin), sedangkan Perdesaan tumbuh lebih cepat dari {n19_des:.2f}% menjadi {n24_des:.2f}% (+{n24_des - n19_des:.2f} poin). Gap nasional turun dari {gap_nas_2019:.2f} poin (2019) menjadi {gap_nas_2024:.2f} poin (2024). Pada tingkat provinsi, perlu kehati-hatian membaca lonjakan `PAPUA` dari {papua_2023:.2f}% (2023) menjadi {papua_2024:.2f}% (2024) karena perubahan tersebut merupakan efek pemekaran wilayah DOB, bukan pertumbuhan organik murni.
- **Interpretation:** Pertumbuhan perdesaan yang lebih cepat mendorong penyempitan ketimpangan nasional secara agregat, tetapi pemantauan per provinsi tetap wajib memisahkan pertumbuhan nyata dari perubahan batas administratif.
- **Recommendation:** Pertahankan akselerasi konektivitas perdesaan secara nasional sambil membangun pemantauan terpisah sejak basis 2024 untuk 4 provinsi DOB Papua agar progres tahun-tahun berikutnya dapat diukur secara sebanding.

---

## Insight 4: Provinsi dengan IPM Lebih Tinggi Berkorelasi Positif dengan Akses Internet

- **Insight:** Pada tahun 2024, IPM dan akses internet total memiliki hubungan linier positif yang kuat (r = {st_ipm_24['r']:.3f}, p {_fmt_p(st_ipm_24['p'])}, n = {st_ipm_24['n']}), dan dibandingkan tahun 2019 (r = {st_ipm_19['r']:.3f}, n = {st_ipm_19['n']}) kekuatannya {tren_ipm_txt}.
- **Evidence:** Grafik **V5 (Scatter Plot IPM vs Akses Internet)**. Nilai koefisien korelasi Pearson pada 2024 sebesar r = {st_ipm_24['r']:.3f} (p {_fmt_p(st_ipm_24['p'])}, n = {st_ipm_24['n']}), dibandingkan 2019 sebesar r = {st_ipm_19['r']:.3f} (p {_fmt_p(st_ipm_19['p'])}, n = {st_ipm_19['n']}). Pada 2022 dan 2023, perhitungan mengecualikan PAPUA dan PAPUA BARAT (n = 32) demi menjaga kesebandingan wilayah antar tabel BPS. Korelasi ini tidak membuktikan hubungan sebab akibat.
- **Interpretation:** Wilayah dengan capaian pendidikan, kesehatan, dan standar hidup lebih tinggi cenderung memiliki kesiapan dan tingkat adopsi internet yang lebih besar, sementara provinsi ber-IPM rendah menghadapi hambatan ganda pada pembangunan manusia dan akses digital.
- **Recommendation:** Integrasikan program pemerataan akses internet dengan program peningkatan kualitas pendidikan dan literasi digital pada provinsi kategori IPM Rendah dan Sedang, agar penyediaan infrastruktur diikuti pemanfaatan produktif.

---

## Insight 5: Provinsi di Bawah Rata-rata Nasional Terkonsentrasi di Luar Jawa dan Sumatera

- **Insight:** Pada 2024, sebanyak {len(bawah_2024)} dari {len(rank_2024)} provinsi ({len(bawah_2024) / len(rank_2024) * 100:.1f}%) masih berada di bawah rata-rata nasional ({nas_2024_tot:.2f}%), dengan konsentrasi tertinggi di wilayah {top3_wil_str}.
- **Evidence:** Grafik **V7 (100% Stacked Bar Proporsi Status Nasional)** dan **V3 (Peta Choropleth)**. Dibandingkan 2019 ({int(bawah_2019_row['jumlah_provinsi'])} dari {int(bawah_2019_row['n_provinsi'])} provinsi atau {bawah_2019_row['persen_provinsi']:.1f}% di bawah rata-rata nasional), sebaran provinsi di bawah rata-rata pada 2024 menurut wilayah pulau adalah: {dist_wilayah_str}. Daftar {len(bawah_2024)} provinsi di bawah rata-rata nasional 2024: {daftar_bawah_2024}. (Catatan etika: proporsi jumlah provinsi tidak sama dengan proporsi jumlah penduduk karena bobot penduduk tiap provinsi berbeda.)
- **Interpretation:** Ketertinggalan akses internet membentuk pola spasial regional yang jelas, sehingga strategi pemerataan perlu dirancang lintas provinsi per koridor wilayah pulau, bukan sekadar bantuan parsial.
- **Recommendation:** Gunakan pendekatan prioritas regional berbasis koridor wilayah (terutama {top3_wil_str}) untuk sinkronisasi proyek tulang punggung jaringan antarprovinsi.

---

## Insight 6 (Cadangan): Tingkat Kemiskinan Berkorelasi Negatif dengan Akses Internet

- **Insight:** Pada tahun 2024, persentase penduduk miskin (P0 Semester 1 Maret) berkorelasi negatif dengan akses internet total (r = {st_msk_24['r']:.3f}, p {_fmt_p(st_msk_24['p'])}, n = {st_msk_24['n']}), dan dibandingkan tahun 2019 (r = {st_msk_19['r']:.3f}, n = {st_msk_19['n']}) kekuatannya {tren_msk_txt}.
- **Evidence:** Grafik **V6 (Scatter Plot Kemiskinan P0 Maret vs Akses Internet)**. Kedua dataset memiliki cakupan wilayah seragam (34 provinsi pada 2019 sampai 2023 dan 38 provinsi pada 2024). Korelasi tidak membuktikan sebab akibat.
- **Interpretation:** Provinsi dengan tingkat kemiskinan tinggi cenderung memiliki persentase pengguna internet lebih rendah, yang mengindikasikan bahwa hambatan keterjangkauan perangkat dan biaya akses berpotensi ikut membatasi adopsi internet selain faktor ketersediaan sinyal.
- **Recommendation:** Lengkapi pembangunan infrastruktur fisik dengan skema akses internet publik gratis di fasilitas pendidikan dan desa pada provinsi berkemiskinan tinggi.
"""

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(md, encoding="utf-8")
    return md


def main():
    generate_insights()
    print(f"Draf insight ditulis ke {DOCS_DIR / 'insights_draft.md'}")


if __name__ == "__main__":
    main()
