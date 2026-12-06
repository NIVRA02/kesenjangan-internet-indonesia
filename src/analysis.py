import numpy as np
import pandas as pd
from scipy import stats

from src.config import PAPUA_INDUK, TIPE_DAERAH_ORDER


def pearson(x, y):
    valid = pd.DataFrame({"x": x, "y": y}).dropna()
    n = len(valid)
    if n < 3:
        return None
    xv = valid["x"].to_numpy(dtype=float)
    yv = valid["y"].to_numpy(dtype=float)
    if np.std(xv) == 0 or np.std(yv) == 0:
        return None
    r, p = stats.pearsonr(xv, yv)
    slope, intercept = np.polyfit(xv, yv, 1)
    return {
        "r": float(r),
        "p": float(p),
        "n": int(n),
        "slope": float(slope),
        "intercept": float(intercept),
    }


def ranking(df: pd.DataFrame, tahun: int, tipe: str) -> pd.DataFrame:
    sub = df[(df["tahun"] == tahun) & (df["tipe_daerah"] == tipe)].copy()
    sub = sub.dropna(subset=["persen_internet"])
    sub = sub.sort_values(
        by=["persen_internet", "provinsi"],
        ascending=[False, True],
    ).reset_index(drop=True)
    sub["peringkat"] = np.arange(1, len(sub) + 1)
    return sub


def komposisi_status(df: pd.DataFrame, tipe: str) -> pd.DataFrame:
    sub = df[(df["tipe_daerah"] == tipe) & df["status_vs_nasional"].notna()].copy()
    rows = []
    for tahun, grp in sub.groupby("tahun", sort=True):
        n_total = len(grp)
        for status in ["Di atas rata-rata", "Di bawah rata-rata"]:
            provs = grp.loc[grp["status_vs_nasional"] == status, "provinsi"].tolist()
            jumlah = len(provs)
            persen = (jumlah / n_total * 100.0) if n_total > 0 else 0.0
            if len(provs) > 12:
                daftar = ", ".join(provs[:12]) + f", dan {len(provs) - 12} lainnya"
            elif provs:
                daftar = ", ".join(provs)
            else:
                daftar = "Tidak ada"
            rows.append(
                {
                    "tahun": int(tahun),
                    "status_vs_nasional": status,
                    "jumlah_provinsi": int(jumlah),
                    "n_provinsi": int(n_total),
                    "persen_provinsi": round(persen, 2),
                    "daftar_provinsi": daftar,
                }
            )
    return pd.DataFrame(rows)


def titik_scatter_ipm(df: pd.DataFrame, tahun: int, tipe: str) -> pd.DataFrame:
    sub = df[(df["tahun"] == tahun) & (df["tipe_daerah"] == tipe)].copy()
    sub = sub.dropna(subset=["ipm", "persen_internet"])
    # Pada 2022-2023, IPM Papua induk sudah pasca-pemekaran sedangkan Internet masih pra-pemekaran.
    if tahun in (2022, 2023):
        sub = sub[~sub["provinsi"].isin(PAPUA_INDUK)]
    return sub.reset_index(drop=True)


def titik_scatter_miskin(df: pd.DataFrame, tahun: int, tipe: str) -> pd.DataFrame:
    sub = df[(df["tahun"] == tahun) & (df["tipe_daerah"] == tipe)].copy()
    sub = sub.dropna(subset=["persen_miskin", "persen_internet"])
    return sub.reset_index(drop=True)


def tren_nasional(nasional: pd.DataFrame) -> pd.DataFrame:
    out = nasional.copy()
    order_map = {t: i for i, t in enumerate(TIPE_DAERAH_ORDER)}
    out["_ord"] = out["tipe_daerah"].map(order_map)
    out = out.sort_values(["_ord", "tahun"]).drop(columns=["_ord"]).reset_index(drop=True)
    return out


def gap_nasional(nasional: pd.DataFrame, tahun: int) -> float:
    sub = nasional[nasional["tahun"] == tahun]
    if sub.empty:
        return float("nan")
    return float(sub["gap_kota_desa"].iloc[0])


def dumbbell_data(df: pd.DataFrame, tahun: int) -> pd.DataFrame:
    sub = df[df["tahun"] == tahun]
    kota = sub[sub["tipe_daerah"] == "Perkotaan"][
        ["provinsi", "provinsi_geo", "wilayah_pulau", "persen_internet", "flag_anomali_internet"]
    ].rename(columns={"persen_internet": "perkotaan"})
    desa = sub[sub["tipe_daerah"] == "Perdesaan"][["provinsi", "persen_internet"]].rename(
        columns={"persen_internet": "perdesaan"}
    )
    merged = kota.merge(desa, on="provinsi", how="inner")
    merged = merged.dropna(subset=["perkotaan", "perdesaan"]).copy()
    merged["gap_kota_desa"] = (merged["perkotaan"] - merged["perdesaan"]).round(2)
    merged = merged.sort_values(
        by=["gap_kota_desa", "provinsi"],
        ascending=[False, True],
    ).reset_index(drop=True)
    return merged
