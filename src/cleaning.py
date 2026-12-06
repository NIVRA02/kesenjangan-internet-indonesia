from pathlib import Path

import numpy as np
import openpyxl
import pandas as pd

from src.analysis import titik_scatter_ipm, titik_scatter_miskin
from src.config import (
    CLEAN_DIR,
    DATA_DICTIONARY_ROWS,
    DATASET_DIR,
    DOB_PAPUA,
    GEOJSON_PATH,
    IPM_ALIAS,
    LONG_COLUMNS,
    NASIONAL_COLUMNS,
    PAPUA_INDUK,
    PROVINCE_META,
    PROVINCE_ORDER,
    PROVINCE_TO_GEO,
    PROVINCE_TO_REGION,
    TAHUN_LIST,
    TIPE_DAERAH_ORDER,
)
from src.validate import run_all


def _to_float_or_nan(val, context: str):
    if val is None:
        raise ValueError(f"Nilai None tidak terduga pada {context}")
    if isinstance(val, str):
        s = val.strip()
        if s == "-":
            return np.nan
        s_norm = s.replace(",", ".")
        try:
            return float(s_norm)
        except ValueError as exc:
            raise AssertionError(f"Nilai non-angka tidak terduga '{val}' pada {context}") from exc
    if isinstance(val, (int, float)):
        return float(val)
    raise AssertionError(f"Tipe sel tidak didukung {type(val)} pada {context}")


def detect_source_files(dataset_dir: Path) -> dict[str, Path]:
    files = sorted(dataset_dir.glob("Query Builder Result*.xlsx"))
    if len(files) != 2:
        raise FileNotFoundError(
            f"Harus ada tepat 2 file 'Query Builder Result*.xlsx' di {dataset_dir}, ditemukan {len(files)}"
        )
    internet_path = None
    ipm_miskin_path = None
    for path in files:
        wb = openpyxl.load_workbook(path, data_only=True, read_only=True)
        sheets = wb.sheetnames
        if len(sheets) == 1 and sheets[0] == "Data 1":
            b1 = str(wb["Data 1"]["B1"].value or "")
            if "Mengakses Internet" in b1:
                internet_path = path
        elif len(sheets) == 2 and sheets == ["Data 1", "Data 2"]:
            b1_ipm = str(wb["Data 1"]["B1"].value or "")
            a1_msk = str(wb["Data 2"]["A1"].value or "")
            b1_msk = str(wb["Data 2"]["B1"].value or "")
            if (
                "Indeks Pembangunan Manusia" in b1_ipm
                and a1_msk == "38 Provinsi"
                and "Persentase Penduduk Miskin" in b1_msk
            ):
                ipm_miskin_path = path
        wb.close()

    if internet_path is None or ipm_miskin_path is None:
        raise ValueError("Deteksi file sumber BPS berdasarkan isi gagal.")
    return {"internet": internet_path, "ipm_miskin": ipm_miskin_path}


def parse_internet(path: Path) -> tuple[pd.DataFrame, pd.DataFrame, int]:
    wb = openpyxl.load_workbook(path, data_only=True)
    ws = wb["Data 1"]
    assert ws["A1"].value == "38 Provinsi", f"Header A1 Internet berubah: {ws['A1'].value}"
    assert ws["B2"].value == "Perkotaan"
    assert ws["H2"].value == "Perdesaan"
    assert ws["N2"].value == "Perkotaan+Perdesaan"

    group_specs = [
        ("Perkotaan", range(2, 8)),
        ("Perdesaan", range(8, 14)),
        ("Perkotaan+Perdesaan", range(14, 20)),
    ]
    for tipe, col_range in group_specs:
        years = [int(ws.cell(3, c).value) for c in col_range]
        assert years == TAHUN_LIST, f"Urutan tahun Internet {tipe} tidak cocok: {years}"

    prov_rows = []
    nas_rows = []
    raw_row_count = 0
    for r in range(4, 43):
        name = str(ws.cell(r, 1).value or "").strip()
        assert name, f"Nama baris {r} kosong di file Internet"
        raw_row_count += 1
        target = nas_rows if name == "INDONESIA" else prov_rows
        for tipe, col_range in group_specs:
            for idx, c in enumerate(col_range):
                tahun = TAHUN_LIST[idx]
                val = _to_float_or_nan(ws.cell(r, c).value, f"Internet {name} {tipe} {tahun}")
                target.append(
                    {
                        "provinsi": name,
                        "tipe_daerah": tipe,
                        "tahun": tahun,
                        "persen_internet": val,
                    }
                )
    wb.close()
    df_prov = pd.DataFrame(prov_rows)
    df_nas = pd.DataFrame(nas_rows).drop(columns=["provinsi"])
    assert set(df_prov["provinsi"].unique()) == set(PROVINCE_ORDER), "Nama provinsi Internet tidak cocok"
    assert len(df_nas) == 18
    return df_prov, df_nas, raw_row_count


def parse_kemiskinan(path: Path) -> tuple[pd.DataFrame, pd.DataFrame, int]:
    wb = openpyxl.load_workbook(path, data_only=True)
    ws = wb["Data 2"]
    assert ws["A1"].value == "38 Provinsi", f"Header A1 Kemiskinan berubah: {ws['A1'].value}"
    assert ws["B2"].value == "Perkotaan"
    assert ws["H2"].value == "Perdesaan"
    assert ws["N2"].value == "Jumlah"

    group_specs = [
        ("Perkotaan", range(2, 8)),
        ("Perdesaan", range(8, 14)),
        ("Perkotaan+Perdesaan", range(14, 20)),
    ]
    for tipe, col_range in group_specs:
        years = [int(ws.cell(3, c).value) for c in col_range]
        assert years == TAHUN_LIST, f"Urutan tahun Kemiskinan {tipe} tidak cocok: {years}"
        for c in col_range:
            periode = str(ws.cell(4, c).value or "").strip()
            assert periode == "Semester 1 (Maret)", (
                f"Periode Kemiskinan kolom {c} bukan Semester 1 (Maret): {periode}"
            )

    prov_rows = []
    nas_rows = []
    raw_row_count = 0
    for r in range(5, 44):
        name = str(ws.cell(r, 1).value or "").strip()
        assert name, f"Nama baris {r} kosong di sheet Kemiskinan"
        raw_row_count += 1
        target = nas_rows if name == "INDONESIA" else prov_rows
        for tipe, col_range in group_specs:
            for idx, c in enumerate(col_range):
                tahun = TAHUN_LIST[idx]
                val = _to_float_or_nan(ws.cell(r, c).value, f"Kemiskinan {name} {tipe} {tahun}")
                target.append(
                    {
                        "provinsi": name,
                        "tipe_daerah": tipe,
                        "tahun": tahun,
                        "persen_miskin": val,
                    }
                )
    wb.close()
    df_prov = pd.DataFrame(prov_rows)
    df_nas = pd.DataFrame(nas_rows).drop(columns=["provinsi"])
    assert set(df_prov["provinsi"].unique()) == set(PROVINCE_ORDER), "Nama provinsi Kemiskinan tidak cocok"
    assert len(df_nas) == 18
    return df_prov, df_nas, raw_row_count


def parse_ipm(path: Path) -> tuple[pd.DataFrame, pd.DataFrame, int]:
    wb = openpyxl.load_workbook(path, data_only=True)
    ws = wb["Data 1"]
    years = [int(ws.cell(2, c).value) for c in range(2, 8)]
    assert years == TAHUN_LIST, f"Urutan tahun IPM tidak cocok: {years}"

    canonical_set = set(PROVINCE_ORDER)
    seen_provs = []
    prov_rows = []
    nas_rows = []
    raw_row_count = 0

    for r in range(3, ws.max_row + 1):
        raw_name = ws.cell(r, 1).value
        if raw_name is None:
            continue
        name_str = str(raw_name).strip()
        if name_str == "Catatan":
            break
        raw_row_count += 1

        # Pencocokan wajib case-sensitive agar kabupaten Title Case (mis. Gorontalo) tidak bentrok dengan provinsi KAPITAL.
        mapped_name = IPM_ALIAS.get(name_str, name_str)
        if mapped_name == "INDONESIA":
            for idx, c in enumerate(range(2, 8)):
                tahun = TAHUN_LIST[idx]
                val = _to_float_or_nan(ws.cell(r, c).value, f"IPM INDONESIA {tahun}")
                nas_rows.append({"tahun": tahun, "ipm": val})
        elif mapped_name in canonical_set:
            seen_provs.append(mapped_name)
            for idx, c in enumerate(range(2, 8)):
                tahun = TAHUN_LIST[idx]
                val = _to_float_or_nan(ws.cell(r, c).value, f"IPM {mapped_name} {tahun}")
                prov_rows.append({"provinsi": mapped_name, "tahun": tahun, "ipm": val})

    wb.close()
    assert len(seen_provs) == 38, f"IPM harus memuat tepat 38 provinsi unik, didapat {len(seen_provs)}"
    assert set(seen_provs) == canonical_set, f"Selisih nama IPM: {set(seen_provs) ^ canonical_set}"
    assert len(nas_rows) == 6, f"IPM INDONESIA harus 6 tahun, didapat {len(nas_rows)}"
    return pd.DataFrame(prov_rows), pd.DataFrame(nas_rows), raw_row_count


def _classify_ipm(val):
    if pd.isna(val):
        return np.nan
    if val >= 80.0:
        return "Sangat tinggi"
    if val >= 70.0:
        return "Tinggi"
    if val >= 60.0:
        return "Sedang"
    return "Rendah"


def _build_note(row) -> str:
    notes = []
    prov = row["provinsi"]
    thn = int(row["tahun"])
    tipe = row["tipe_daerah"]
    if prov == "KEP. RIAU" and thn == 2022:
        notes.append("KEP. RIAU 2022: anomali sumber")
    if prov == "DKI JAKARTA" and tipe == "Perdesaan":
        notes.append("DKI Jakarta: tidak ada daerah perdesaan")
    if prov in DOB_PAPUA and thn < 2024:
        if thn <= 2021:
            notes.append("DOB Papua: belum ada data Internet, Kemiskinan, dan IPM sebelum pemekaran")
        else:
            notes.append("DOB Papua: belum ada data Internet dan Kemiskinan sebelum 2024 (IPM terisi mulai 2022)")
    if prov in PAPUA_INDUK and thn in (2022, 2023):
        notes.append("Papua induk: Internet/Kemiskinan pra-pemekaran, IPM pasca-pemekaran")
    elif prov in PAPUA_INDUK and thn == 2024:
        notes.append("Papua induk: angka 2024 pasca-pemekaran tidak sebanding langsung dengan 2019-2023")
    return "; ".join(notes)


def _autosize_sheet(ws):
    for col in ws.columns:
        col_letter = col[0].column_letter
        max_len = 0
        for cell in col:
            val_str = "" if cell.value is None else str(cell.value)
            max_len = max(max_len, len(val_str))
        ws.column_dimensions[col_letter].width = min(max(max_len + 3, 12), 55)


def build_final(dataset_dir: Path = DATASET_DIR, out_dir: Path = CLEAN_DIR) -> dict:
    log_rows = []

    def log(bagian, langkah, masuk, keluar, keterangan):
        log_rows.append(
            {
                "bagian": bagian,
                "indikator": langkah,
                "baris_masuk": masuk,
                "baris_keluar": keluar,
                "keterangan": keterangan,
            }
        )

    sources = detect_source_files(dataset_dir)
    log(
        "pipeline",
        "1. Deteksi file sumber XLSX",
        2,
        2,
        f"Internet={sources['internet'].name}; IPM+Kemiskinan={sources['ipm_miskin'].name}",
    )

    df_int_prov, df_int_nas, raw_int_rows = parse_internet(sources["internet"])
    log(
        "pipeline",
        "2. Parse Internet (long)",
        raw_int_rows,
        len(df_int_prov),
        f"38 provinsi x 6 tahun x 3 tipe; 18 baris INDONESIA dipisah ke nasional",
    )

    df_msk_prov, df_msk_nas, raw_msk_rows = parse_kemiskinan(sources["ipm_miskin"])
    log(
        "pipeline",
        "3. Parse Kemiskinan P0 Maret (long)",
        raw_msk_rows,
        len(df_msk_prov),
        "Grup Jumlah disamakan ke Perkotaan+Perdesaan; 18 baris INDONESIA dipisah ke nasional",
    )

    df_ipm_prov, df_ipm_nas, raw_ipm_rows = parse_ipm(sources["ipm_miskin"])
    log(
        "pipeline",
        "4. Parse IPM (filter provinsi case-sensitive)",
        raw_ipm_rows,
        len(df_ipm_prov),
        "514 kab/kota dibuang; alias KEPULAUAN RIAU dan D I YOGYAKARTA diterapkan; 6 baris INDONESIA dipisah",
    )

    # Susun tabel nasional (18 baris: 6 tahun x 3 tipe).
    df_nasional = (
        df_int_nas.merge(df_msk_nas, on=["tahun", "tipe_daerah"], how="inner")
        .merge(df_ipm_nas, on="tahun", how="left")
    )
    nas_kota = df_nasional[df_nasional["tipe_daerah"] == "Perkotaan"][["tahun", "persen_internet"]].rename(
        columns={"persen_internet": "_k"}
    )
    nas_desa = df_nasional[df_nasional["tipe_daerah"] == "Perdesaan"][["tahun", "persen_internet"]].rename(
        columns={"persen_internet": "_d"}
    )
    nas_gap = nas_kota.merge(nas_desa, on="tahun")
    nas_gap["gap_kota_desa"] = (nas_gap["_k"] - nas_gap["_d"]).round(4)
    df_nasional = df_nasional.merge(nas_gap[["tahun", "gap_kota_desa"]], on="tahun", how="left")
    tipe_ord = {t: i for i, t in enumerate(TIPE_DAERAH_ORDER)}
    df_nasional["_tord"] = df_nasional["tipe_daerah"].map(tipe_ord)
    df_nasional = (
        df_nasional.sort_values(["tahun", "_tord"])
        .drop(columns=["_tord"])
        .reset_index(drop=True)[NASIONAL_COLUMNS]
    )

    # Kerangka lengkap 38 provinsi x 6 tahun x 3 tipe = 684 baris.
    grid = pd.MultiIndex.from_product(
        [TAHUN_LIST, PROVINCE_ORDER, TIPE_DAERAH_ORDER],
        names=["tahun", "provinsi", "tipe_daerah"],
    ).to_frame(index=False)

    df_long = (
        grid.merge(df_int_prov, on=["tahun", "provinsi", "tipe_daerah"], how="left")
        .merge(df_msk_prov, on=["tahun", "provinsi", "tipe_daerah"], how="left")
        .merge(df_ipm_prov, on=["tahun", "provinsi"], how="left")
    )
    assert len(df_long) == 684, f"Hasil merge harus 684 baris, didapat {len(df_long)}"
    assert not df_long.duplicated(subset=["tahun", "provinsi", "tipe_daerah"]).any()
    log("pipeline", "5-7. Kerangka lengkap dan left merge 3 tabel", len(grid), len(df_long), "0 duplikat kunci")

    df_long["provinsi_geo"] = df_long["provinsi"].map(PROVINCE_TO_GEO)
    df_long["wilayah_pulau"] = df_long["provinsi"].map(PROVINCE_TO_REGION)

    nas_ref = df_nasional[["tahun", "tipe_daerah", "persen_internet"]].rename(
        columns={"persen_internet": "persen_internet_nasional"}
    )
    df_long = df_long.merge(nas_ref, on=["tahun", "tipe_daerah"], how="left")
    df_long["selisih_dari_nasional"] = (
        df_long["persen_internet"] - df_long["persen_internet_nasional"]
    ).round(4)
    df_long["status_vs_nasional"] = np.where(
        df_long["selisih_dari_nasional"].isna(),
        None,
        np.where(df_long["selisih_dari_nasional"] > 0, "Di atas rata-rata", "Di bawah rata-rata"),
    )

    p_kota = df_long[df_long["tipe_daerah"] == "Perkotaan"][["tahun", "provinsi", "persen_internet"]].rename(
        columns={"persen_internet": "_k"}
    )
    p_desa = df_long[df_long["tipe_daerah"] == "Perdesaan"][["tahun", "provinsi", "persen_internet"]].rename(
        columns={"persen_internet": "_d"}
    )
    p_gap = p_kota.merge(p_desa, on=["tahun", "provinsi"])
    p_gap["gap_kota_desa"] = (p_gap["_k"] - p_gap["_d"]).round(4)
    df_long = df_long.merge(p_gap[["tahun", "provinsi", "gap_kota_desa"]], on=["tahun", "provinsi"], how="left")

    df_long["kategori_ipm"] = df_long["ipm"].apply(_classify_ipm)
    df_long["flag_anomali_internet"] = (df_long["provinsi"] == "KEP. RIAU") & (df_long["tahun"] == 2022)
    df_long["catatan_data"] = df_long.apply(_build_note, axis=1)

    prov_ord = {p: i for i, p in enumerate(PROVINCE_ORDER)}
    df_long["_pord"] = df_long["provinsi"].map(prov_ord)
    df_long["_tord"] = df_long["tipe_daerah"].map(tipe_ord)
    df_long = (
        df_long.sort_values(["tahun", "_pord", "_tord"])
        .drop(columns=["_pord", "_tord"])
        .reset_index(drop=True)[LONG_COLUMNS]
    )
    log("pipeline", "8-12. Kolom pemetaan, turunan, dan flag anomali", 684, len(df_long), "15 kolom final")

    # Ringkasan kualitas data yang disyaratkan Bagian 4.5.
    for col in ["persen_internet", "persen_miskin", "ipm", "gap_kota_desa", "status_vs_nasional"]:
        n_na = int(df_long[col].isna().sum())
        log("missing_value", f"NaN kolom {col}", len(df_long), n_na, f"{n_na / len(df_long) * 100:.2f}% kosong")

    lengkap_3 = int(df_long[["persen_internet", "persen_miskin", "ipm"]].notna().all(axis=1).sum())
    log("kelengkapan", "Baris dengan ketiga variabel (Internet, Miskin, IPM) terisi", len(df_long), lengkap_3, "Gabungan 3 tipe daerah")

    for thn in TAHUN_LIST:
        n_int = int(
            df_long[(df_long["tahun"] == thn) & (df_long["tipe_daerah"] == "Perkotaan+Perdesaan")][
                "persen_internet"
            ].notna().sum()
        )
        n_v5 = len(titik_scatter_ipm(df_long, thn, "Perkotaan+Perdesaan"))
        n_v6 = len(titik_scatter_miskin(df_long, thn, "Perkotaan+Perdesaan"))
        log(
            "cakupan_tahunan",
            f"Cakupan tahun {thn} (tipe Total)",
            38,
            n_int,
            f"Internet={n_int}; Scatter V5 IPM={n_v5}; Scatter V6 Kemiskinan={n_v6}",
        )

    # Validasi akhir wajib lolos sebelum menulis file keluaran.
    val_results = run_all(df_long, df_nasional, GEOJSON_PATH)
    log("validasi", "Uji otomatis src/validate.py", len(val_results), len(val_results), "Semua uji lolos")

    df_pemetaan = pd.DataFrame(PROVINCE_META, columns=["provinsi_bps", "provinsi_geo", "wilayah_pulau"])
    df_kamus = pd.DataFrame(DATA_DICTIONARY_ROWS, columns=["variabel", "tipe", "asal", "deskripsi", "aturan_nan"])
    df_kualitas = pd.DataFrame(log_rows)

    out_dir.mkdir(parents=True, exist_ok=True)
    df_long.to_csv(out_dir / "dataset_final_long.csv", index=False, encoding="utf-8")
    df_nasional.to_csv(out_dir / "dataset_nasional.csv", index=False, encoding="utf-8")
    df_pemetaan.to_csv(out_dir / "pemetaan_nama.csv", index=False, encoding="utf-8")
    df_kualitas.to_csv(out_dir / "kualitas_data.csv", index=False, encoding="utf-8")

    xlsx_path = out_dir / "dataset_final.xlsx"
    with pd.ExcelWriter(xlsx_path, engine="openpyxl") as writer:
        df_long.to_excel(writer, sheet_name="long", index=False)
        df_nasional.to_excel(writer, sheet_name="nasional", index=False)
        df_pemetaan.to_excel(writer, sheet_name="pemetaan_nama", index=False)
        df_kamus.to_excel(writer, sheet_name="kamus_data", index=False)
        df_kualitas.to_excel(writer, sheet_name="kualitas_data", index=False)
        for ws_name in writer.sheets:
            _autosize_sheet(writer.sheets[ws_name])

    summary = {
        "rows_long": len(df_long),
        "cols_long": len(df_long.columns),
        "rows_nasional": len(df_nasional),
        "nan_counts": df_long.isna().sum().to_dict(),
        "lengkap_3_variabel": lengkap_3,
        "anomali_rows": int(df_long["flag_anomali_internet"].sum()),
    }
    return {
        "df_long": df_long,
        "df_nasional": df_nasional,
        "df_pemetaan": df_pemetaan,
        "df_kamus": df_kamus,
        "df_kualitas": df_kualitas,
        "summary": summary,
    }


def main():
    res = build_final()
    s = res["summary"]
    print(f"Dataset final selesai: {s['rows_long']} baris, {s['cols_long']} kolom.")
    print(f"Dataset nasional: {s['rows_nasional']} baris.")
    print(f"Baris lengkap 3 variabel (Internet, IPM, Kemiskinan): {s['lengkap_3_variabel']}")
    print("Jumlah NaN per kolom:")
    for col, cnt in s["nan_counts"].items():
        if cnt > 0:
            print(f"  - {col}: {cnt}")
    print(f"Baris anomali ditandai (KEP. RIAU 2022): {s['anomali_rows']}")
    print("Cakupan provinsi Internet (tipe Perkotaan+Perdesaan) per tahun:")
    df_long = res["df_long"]
    for thn in TAHUN_LIST:
        n_int = int(
            df_long[(df_long["tahun"] == thn) & (df_long["tipe_daerah"] == "Perkotaan+Perdesaan")][
                "persen_internet"
            ].notna().sum()
        )
        print(f"  - {thn}: {n_int} provinsi")


if __name__ == "__main__":
    main()
