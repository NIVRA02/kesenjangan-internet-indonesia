import pandas as pd
import streamlit as st

from app.components.charts import PLOTLY_CONFIG, SUMBER_RINGKAS, chart_v1_tren_nasional, chart_v7_komposisi_status
from app.components.hero import render_editorial_hero
from app.components.layout import (
    get_data_or_stop,
    render_context_notices,
    render_empty_state,
    render_footer_expanders,
    render_insight_strip,
    render_kpi_strip,
    render_regional_pulse,
    render_section_heading,
    render_top_bottom_board,
)
from app.components.nav import render_editorial_nav
from src.analysis import gap_nasional, ranking


def render():
    df_long, df_nasional, geojson = get_data_or_stop()
    flt = st.session_state["active_filters"]
    tema = flt["tema"]
    lang = flt.get("lang", "ID")
    tahun = flt["tahun"]
    tipe = flt["tipe_daerah"]
    wilayah = flt["wilayah_pulau"]

    render_editorial_nav("overview", df_long=df_long, on_hero=True)
    render_editorial_hero(df_nasional, geojson, tema=tema, lang=lang)

    render_section_heading("01", "RINGKASAN NASIONAL", anchor_id="bagian-ringkasan")

    if not wilayah:
        render_empty_state(
            "Tidak ada wilayah pulau yang dipilih pada filter.",
            "Pilih minimal satu wilayah pulau di sidebar atau klik 'ATUR ULANG FILTER'.",
        )
        render_footer_expanders()
        return

    df_reg = df_long[df_long["wilayah_pulau"].isin(wilayah)].copy()
    has_kepriau = "KEP. RIAU" in df_reg["provinsi"].values
    render_context_notices(tahun, tipe, has_kepriau=has_kepriau)

    nas_row = df_nasional[(df_nasional["tahun"] == tahun) & (df_nasional["tipe_daerah"] == tipe)]
    nas_val = float(nas_row["persen_internet"].iloc[0]) if not nas_row.empty else float("nan")
    if tahun > 2019:
        prev_row = df_nasional[(df_nasional["tahun"] == tahun - 1) & (df_nasional["tipe_daerah"] == tipe)]
        prev_val = float(prev_row["persen_internet"].iloc[0]) if not prev_row.empty else float("nan")
        delta_txt = f"{nas_val - prev_val:+.2f} poin dibanding {tahun - 1}"
    else:
        delta_txt = "Tahun awal seri 2019-2024"

    rank_df = ranking(df_reg, tahun, tipe)
    if rank_df.empty:
        render_empty_state(
            f"Tidak ada data provinsi untuk kombinasi tahun {tahun}, tipe {tipe}, dan wilayah terpilih.",
            "Ubah filter wilayah pulau atau tipe daerah di sidebar.",
        )
        render_footer_expanders()
        return

    top_row = rank_df.iloc[0]
    bot_row = rank_df.iloc[-1]
    spread = float(top_row["persen_internet"] - bot_row["persen_internet"])
    n_bawah = int((rank_df["status_vs_nasional"] == "Di bawah rata-rata").sum())
    n_total = len(rank_df)
    gap_2019 = gap_nasional(df_nasional, 2019)
    gap_2024 = gap_nasional(df_nasional, 2024)
    gap_now = gap_nasional(df_nasional, tahun)

    kpi_items = [
        {
            "label": f"Akses internet nasional ({tahun})",
            "value": f"{nas_val:.2f}%",
            "sub": delta_txt,
            "pct": nas_val,
        },
        {
            "label": f"Gap kota-desa nasional ({tahun})",
            "value": f"{gap_now:.2f} poin",
            "sub": f"Menyempit {gap_2019 - gap_2024:.2f} poin (2019-2024)",
        },
        {
            "label": "Provinsi tertinggi",
            "value": f"{top_row['persen_internet']:.2f}%",
            "sub": str(top_row["provinsi"]),
            "pct": float(top_row["persen_internet"]),
        },
        {
            "label": "Provinsi terendah",
            "value": f"{bot_row['persen_internet']:.2f}%",
            "sub": f"{bot_row['provinsi']} (rentang {spread:.2f} poin)",
            "accent": True,
            "pct": float(bot_row["persen_internet"]),
        },
        {
            "label": "Di bawah rata-rata nasional",
            "value": f"{n_bawah} / {n_total}",
            "sub": f"{(n_bawah / n_total * 100):.1f}% dari provinsi bernilai",
            "pct": (n_bawah / n_total * 100),
        },
    ]
    render_kpi_strip(kpi_items)
    render_regional_pulse(df_reg, tahun, tipe, nas_val)

    render_section_heading("02", "TREN NASIONAL DAN KOMPOSISI", anchor_id="bagian-tren")
    col_left, col_right = st.columns([3, 2], gap="large")
    with col_left:
        with st.container(key="panel_v1"):
            fig_v1 = chart_v1_tren_nasional(df_nasional, tahun_aktif=tahun, tema=tema, show_footer=False)
            st.plotly_chart(fig_v1, width="stretch", theme=None, config=PLOTLY_CONFIG)
            st.caption(SUMBER_RINGKAS)
    with col_right:
        with st.container(key="panel_v7"):
            fig_v7 = chart_v7_komposisi_status(df_reg, tipe=tipe, tahun_aktif=tahun, tema=tema, show_footer=False)
            st.plotly_chart(fig_v7, width="stretch", theme=None, config=PLOTLY_CONFIG)
            st.caption(SUMBER_RINGKAS)

    st.caption(
        f"Ringkasan kesenjangan kota-desa nasional (INDONESIA): {gap_2019:.2f} poin pada 2019, "
        f"{gap_2024:.2f} poin pada 2024. Pada tahun terpilih ({tahun}), selisih Perkotaan dan Perdesaan sebesar {gap_now:.2f} poin."
    )

    render_top_bottom_board(rank_df, nas_val)

    nas_2019_row = df_nasional[(df_nasional["tahun"] == 2019) & (df_nasional["tipe_daerah"] == tipe)]
    nas_2024_row = df_nasional[(df_nasional["tahun"] == 2024) & (df_nasional["tipe_daerah"] == tipe)]
    if not nas_2019_row.empty and not nas_2024_row.empty:
        naik_total = float(nas_2024_row["persen_internet"].iloc[0]) - float(nas_2019_row["persen_internet"].iloc[0])
        growth_headline = f"+{naik_total:.2f} poin persentase (2019-2024)"
    else:
        growth_headline = f"{nas_val:.2f}% pada {tahun}"

    render_insight_strip(
        f"TEMUAN UTAMA · {tahun}",
        [
            {
                "tag": "PERTUMBUHAN NASIONAL",
                "headline": growth_headline,
                "detail": f"Capaian {tipe} nasional pada {tahun} berada di angka {nas_val:.2f}%.",
            },
            {
                "tag": "DISPARITAS KOTA-DESA",
                "headline": f"Menyempit {gap_2019 - gap_2024:.2f} poin",
                "detail": f"Jarak Perkotaan dan Perdesaan turun dari {gap_2019:.2f} poin (2019) menjadi {gap_2024:.2f} poin (2024).",
            },
            {
                "tag": "RENTANG ANTAR PROVINSI",
                "headline": f"{spread:.2f} poin ({top_row['provinsi']} vs {bot_row['provinsi']})",
                "detail": f"Sebanyak {n_bawah} dari {n_total} provinsi pada filter aktif masih di bawah rata-rata nasional.",
            },
        ],
    )

    render_footer_expanders()
