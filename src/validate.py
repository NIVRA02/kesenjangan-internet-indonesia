import json
import math
from pathlib import Path

import pandas as pd

from src.analysis import titik_scatter_ipm, titik_scatter_miskin
from src.config import (
    CLEAN_DIR,
    DOB_PAPUA,
    EXPECTED_REGION_COUNTS,
    GEOJSON_PATH,
    LONG_COLUMNS,
    NASIONAL_COLUMNS,
    PROVINCE_ORDER,
    TAHUN_LIST,
    TIPE_DAERAH_ORDER,
)


def _assert_close(actual, expected, tol=0.01, label=""):
    if expected is None or (isinstance(expected, float) and math.isnan(expected)):
        assert pd.isna(actual), f"{label}: diharapkan NaN, didapat {actual}"
        return
    assert pd.notna(actual), f"{label}: diharapkan {expected}, didapat NaN"
    assert abs(float(actual) - float(expected)) <= tol, (
        f"{label}: diharapkan {expected}, didapat {actual}"
    )


def _get_prov_val(df_long, provinsi, tahun, tipe, col):
    rows = df_long[
        (df_long["provinsi"] == provinsi)
        & (df_long["tahun"] == tahun)
        & (df_long["tipe_daerah"] == tipe)
    ]
    assert len(rows) == 1, f"Baris tidak tunggal untuk {provinsi} {tahun} {tipe}: {len(rows)}"
    return rows[col].iloc[0]


def _get_nas_val(df_nasional, tahun, tipe, col):
    rows = df_nasional[(df_nasional["tahun"] == tahun) & (df_nasional["tipe_daerah"] == tipe)]
    assert len(rows) == 1, f"Baris nasional tidak tunggal untuk {tahun} {tipe}: {len(rows)}"
    return rows[col].iloc[0]


def run_all(
    df_long: pd.DataFrame,
    df_nasional: pd.DataFrame,
    geojson_path: Path = GEOJSON_PATH,
) -> list[dict]:
    results = []

    def check(name, fn):
        fn()
        results.append({"uji": name, "status": "LOLOS"})

    def check_struktur():
        assert len(df_long) == 684, f"Jumlah baris harus 684, didapat {len(df_long)}"
        assert list(df_long.columns) == LONG_COLUMNS, f"Kolom tidak cocok: {list(df_long.columns)}"
        assert not df_long.duplicated(subset=["tahun", "provinsi", "tipe_daerah"]).any(), "Ada duplikat kunci"
        assert df_long["provinsi"].nunique() == 38
        assert sorted(df_long["tahun"].unique().tolist()) == TAHUN_LIST
        assert sorted(df_long["tipe_daerah"].unique().tolist()) == sorted(TIPE_DAERAH_ORDER)
        assert len(df_nasional) == 18
        assert list(df_nasional.columns) == NASIONAL_COLUMNS

        prov_reg = df_long[["provinsi", "wilayah_pulau"]].drop_duplicates()
        counts = prov_reg["wilayah_pulau"].value_counts().to_dict()
        assert counts == EXPECTED_REGION_COUNTS, f"Distribusi wilayah_pulau salah: {counts}"

        with open(geojson_path, encoding="utf-8") as f:
            geo = json.load(f)
        geo_names = {feat["properties"]["PROVINSI"] for feat in geo["features"]}
        df_geo_names = set(df_long["provinsi_geo"].unique())
        assert geo_names == df_geo_names and len(geo_names) == 38, (
            f"Selisih GeoJSON: {geo_names ^ df_geo_names}"
        )

    def check_missing_dan_turunan():
        nan_int = int(df_long["persen_internet"].isna().sum())
        nan_msk = int(df_long["persen_miskin"].isna().sum())
        nan_ipm = int(df_long["ipm"].isna().sum())
        assert nan_int == 66, f"NaN persen_internet harus 66, didapat {nan_int}"
        assert nan_msk == 66, f"NaN persen_miskin harus 66, didapat {nan_msk}"
        assert nan_ipm == 36, f"NaN ipm harus 36, didapat {nan_ipm}"

        allowed_status = {"Di atas rata-rata", "Di bawah rata-rata"}
        non_null_status = set(df_long["status_vs_nasional"].dropna().unique())
        assert non_null_status.issubset(allowed_status), f"Status tidak valid: {non_null_status}"

        for (prov, thn), grp in df_long.groupby(["provinsi", "tahun"]):
            vals = grp["gap_kota_desa"].dropna().unique()
            assert len(vals) <= 1, f"gap_kota_desa tidak seragam pada {prov} {thn}: {vals}"
            if len(vals) == 1:
                assert grp["gap_kota_desa"].notna().all(), f"gap_kota_desa parsial NaN pada {prov} {thn}"

    def check_nasional():
        exp_tot = [47.69, 53.73, 62.10, 66.48, 69.21, 72.78]
        exp_kota = [58.59, 64.25, 71.81, 74.16, 76.30, 79.13]
        exp_desa = [33.84, 40.32, 49.30, 55.92, 59.33, 63.71]
        exp_ipm = [71.92, 71.94, 72.29, 72.91, 73.55, 74.20]
        exp_msk = [9.41, 9.78, 10.14, 9.54, 9.36, 9.03]

        for idx, thn in enumerate(TAHUN_LIST):
            _assert_close(_get_nas_val(df_nasional, thn, "Perkotaan+Perdesaan", "persen_internet"), exp_tot[idx], label=f"Internet nas total {thn}")
            _assert_close(_get_nas_val(df_nasional, thn, "Perkotaan", "persen_internet"), exp_kota[idx], label=f"Internet nas kota {thn}")
            _assert_close(_get_nas_val(df_nasional, thn, "Perdesaan", "persen_internet"), exp_desa[idx], label=f"Internet nas desa {thn}")
            _assert_close(_get_nas_val(df_nasional, thn, "Perkotaan+Perdesaan", "ipm"), exp_ipm[idx], label=f"IPM nas {thn}")
            _assert_close(_get_nas_val(df_nasional, thn, "Perkotaan+Perdesaan", "persen_miskin"), exp_msk[idx], label=f"Miskin nas total {thn}")

        _assert_close(_get_nas_val(df_nasional, 2019, "Perkotaan+Perdesaan", "gap_kota_desa"), 24.75, tol=0.01, label="Gap nas 2019")
        _assert_close(_get_nas_val(df_nasional, 2024, "Perkotaan+Perdesaan", "gap_kota_desa"), 15.42, tol=0.01, label="Gap nas 2024")

    def check_provinsi_spesifik():
        _assert_close(_get_prov_val(df_long, "KEP. RIAU", 2022, "Perkotaan", "persen_internet"), 85.00, label="KEP. RIAU 2022 kota")
        _assert_close(_get_prov_val(df_long, "KEP. RIAU", 2022, "Perdesaan", "persen_internet"), 94.95, label="KEP. RIAU 2022 desa")
        _assert_close(_get_prov_val(df_long, "KEP. RIAU", 2022, "Perkotaan+Perdesaan", "persen_internet"), 82.40, label="KEP. RIAU 2022 total")
        anom_rows = df_long[df_long["flag_anomali_internet"]]
        assert len(anom_rows) == 3, f"flag_anomali_internet harus tepat 3 baris, didapat {len(anom_rows)}"
        assert (anom_rows["provinsi"] == "KEP. RIAU").all() and (anom_rows["tahun"] == 2022).all()

        _assert_close(_get_prov_val(df_long, "KEP. RIAU", 2021, "Perkotaan+Perdesaan", "persen_internet"), 81.03, label="KEP. RIAU 2021 total")
        _assert_close(_get_prov_val(df_long, "ACEH", 2019, "Perkotaan", "persen_internet"), 49.43, label="ACEH 2019 kota")

        _assert_close(_get_prov_val(df_long, "PAPUA PEGUNUNGAN", 2024, "Perkotaan", "persen_internet"), 41.86, label="Pappeg 2024 int kota")
        _assert_close(_get_prov_val(df_long, "PAPUA PEGUNUNGAN", 2024, "Perdesaan", "persen_internet"), 4.15, label="Pappeg 2024 int desa")
        _assert_close(_get_prov_val(df_long, "PAPUA PEGUNUNGAN", 2024, "Perkotaan+Perdesaan", "persen_internet"), 6.76, label="Pappeg 2024 int total")

        _assert_close(_get_prov_val(df_long, "PAPUA PEGUNUNGAN", 2024, "Perkotaan", "persen_miskin"), 16.56, label="Pappeg 2024 msk kota")
        _assert_close(_get_prov_val(df_long, "PAPUA PEGUNUNGAN", 2024, "Perdesaan", "persen_miskin"), 34.21, label="Pappeg 2024 msk desa")
        _assert_close(_get_prov_val(df_long, "PAPUA PEGUNUNGAN", 2024, "Perkotaan+Perdesaan", "persen_miskin"), 32.97, label="Pappeg 2024 msk total")

        _assert_close(_get_prov_val(df_long, "PAPUA PEGUNUNGAN", 2021, "Perkotaan+Perdesaan", "ipm"), None, label="Pappeg 2021 IPM")
        _assert_close(_get_prov_val(df_long, "PAPUA PEGUNUNGAN", 2022, "Perkotaan+Perdesaan", "ipm"), 51.70, label="Pappeg 2022 IPM")
        _assert_close(_get_prov_val(df_long, "PAPUA PEGUNUNGAN", 2024, "Perkotaan+Perdesaan", "ipm"), 53.42, label="Pappeg 2024 IPM")

        _assert_close(_get_prov_val(df_long, "PAPUA", 2021, "Perkotaan+Perdesaan", "ipm"), 60.62, label="PAPUA 2021 IPM")
        _assert_close(_get_prov_val(df_long, "PAPUA", 2022, "Perkotaan+Perdesaan", "ipm"), 71.76, label="PAPUA 2022 IPM")
        _assert_close(_get_prov_val(df_long, "PAPUA", 2023, "Perkotaan+Perdesaan", "persen_internet"), 29.87, label="PAPUA 2023 int total")
        _assert_close(_get_prov_val(df_long, "PAPUA", 2024, "Perkotaan+Perdesaan", "persen_internet"), 62.24, label="PAPUA 2024 int total")
        _assert_close(_get_prov_val(df_long, "PAPUA", 2023, "Perkotaan+Perdesaan", "persen_miskin"), 26.03, label="PAPUA 2023 msk total")
        _assert_close(_get_prov_val(df_long, "PAPUA", 2024, "Perkotaan+Perdesaan", "persen_miskin"), 17.26, label="PAPUA 2024 msk total")

        for thn in TAHUN_LIST:
            _assert_close(_get_prov_val(df_long, "DKI JAKARTA", thn, "Perdesaan", "persen_internet"), None, label=f"DKI desa {thn}")
        _assert_close(_get_prov_val(df_long, "DKI JAKARTA", 2019, "Perkotaan", "persen_internet"), 73.46, label="DKI kota 2019")

        _assert_close(_get_prov_val(df_long, "KEP. RIAU", 2024, "Perkotaan+Perdesaan", "ipm"), 77.97, label="KEP. RIAU IPM 2024")
        _assert_close(_get_prov_val(df_long, "DI YOGYAKARTA", 2024, "Perkotaan+Perdesaan", "ipm"), 81.55, label="DI YOGYAKARTA IPM 2024")

    def check_dob_dan_scatter():
        for thn in [2019, 2020, 2021, 2022, 2023]:
            na_provs = set(
                df_long[
                    (df_long["tahun"] == thn)
                    & (df_long["tipe_daerah"] == "Perkotaan+Perdesaan")
                    & (df_long["persen_internet"].isna())
                ]["provinsi"]
            )
            assert na_provs == set(DOB_PAPUA), f"Internet total NaN {thn} tidak sesuai: {na_provs}"
        na_2024 = df_long[
            (df_long["tahun"] == 2024)
            & (df_long["tipe_daerah"] == "Perkotaan+Perdesaan")
            & (df_long["persen_internet"].isna())
        ]
        assert len(na_2024) == 0, f"Seharusnya tidak ada NaN Internet Total di 2024: {na_2024['provinsi'].tolist()}"

        exp_v5 = {2019: 34, 2020: 34, 2021: 34, 2022: 32, 2023: 32, 2024: 38}
        exp_v6 = {2019: 34, 2020: 34, 2021: 34, 2022: 34, 2023: 34, 2024: 38}
        for thn in TAHUN_LIST:
            n_v5 = len(titik_scatter_ipm(df_long, thn, "Perkotaan+Perdesaan"))
            n_v6 = len(titik_scatter_miskin(df_long, thn, "Perkotaan+Perdesaan"))
            assert n_v5 == exp_v5[thn], f"Scatter V5 {thn} harus {exp_v5[thn]}, didapat {n_v5}"
            assert n_v6 == exp_v6[thn], f"Scatter V6 {thn} harus {exp_v6[thn]}, didapat {n_v6}"

    check("Struktur tabel, wilayah, dan GeoJSON", check_struktur)
    check("Jumlah NaN dan konsistensi kolom turunan", check_missing_dan_turunan)
    check("Nilai pasti agregat nasional (INDONESIA)", check_nasional)
    check("Nilai pasti provinsi spesifik dan anomali KEP. RIAU 2022", check_provinsi_spesifik)
    check("Aturan DOB Papua dan jumlah titik scatter V5/V6", check_dob_dan_scatter)
    return results


def main():
    df_long = pd.read_csv(CLEAN_DIR / "dataset_final_long.csv")
    df_nasional = pd.read_csv(CLEAN_DIR / "dataset_nasional.csv")
    results = run_all(df_long, df_nasional)
    for item in results:
        print(f"[{item['status']}] {item['uji']}")
    print(f"Semua {len(results)} kelompok validasi lolos.")


if __name__ == "__main__":
    main()
