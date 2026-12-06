import streamlit as st

from app.components.charts import (
    PLOTLY_CONFIG,
    SUMBER_RINGKAS,
    chart_v2_ranking_provinsi,
    chart_v4_dumbbell_kota_desa,
    chart_v5_scatter_ipm,
    chart_v6_scatter_miskin,
    chart_v8_distribusi,
)
from app.components.layout import (
    get_data_or_stop,
    render_context_notices,
    render_empty_state,
    render_footer_expanders,
    render_insight_strip,
    render_page_header,
)
from app.components.nav import render_editorial_nav
from src.analysis import dumbbell_data, ranking
from src.config import CATATAN_KEPRIAU_2022, CATATAN_V5_2022_2023, TANGGAL_AKSES


def render():
    df_long, df_nasional, _ = get_data_or_stop()
    flt = st.session_state["active_filters"]
    tema = flt["tema"]
    tahun = flt["tahun"]
    tipe = flt["tipe_daerah"]
    wilayah = flt["wilayah_pulau"]
    sorotan = flt["provinsi_sorotan"]

    render_editorial_nav("analysis", df_long=df_long, on_hero=False)

    render_page_header(
        kicker=f"TAHUN {tahun} · {tipe.upper()}",
        title="ANALISIS KESENJANGAN",
        subtitle=(
            "IDENTIFIKASI PROVINSI PRIORITAS MELALUI PERINGKAT TERHADAP RATA-RATA NASIONAL, "
            "JARAK AKSES KOTA TERHADAP DESA, SERTA KORELASI DENGAN IPM DAN KEMISKINAN."
        ),
    )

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

    tab_rank, tab_corr, tab_dist = st.tabs([
        "1. Peringkat & Gap Kota-Desa",
        "2. Korelasi IPM & Kemiskinan",
        "3. Distribusi & Outlier",
    ])

    with tab_rank:
        col_rank, col_dumb = st.columns([1, 1], gap="large")
        with col_rank:
            rank_df = ranking(df_reg, tahun, tipe)
            if rank_df.empty:
                render_empty_state(
                    f"Tidak ada data peringkat untuk tahun {tahun} dan tipe {tipe}.",
                    "Perluas pilihan wilayah pulau atau ubah tipe daerah.",
                )
            else:
                with st.container(key="panel_v2"):
                    fig_v2 = chart_v2_ranking_provinsi(
                        df_reg,
                        nasional_val=nas_val,
                        tahun=tahun,
                        tipe=tipe,
                        sorotan=sorotan,
                        tema=tema,
                        show_footer=False,
                    )
                    st.plotly_chart(fig_v2, width="stretch", theme=None, config=PLOTLY_CONFIG)
                    cap_v2 = f"{SUMBER_RINGKAS} * {CATATAN_KEPRIAU_2022}" if bool(rank_df["flag_anomali_internet"].any()) else SUMBER_RINGKAS
                    st.caption(cap_v2)

        with col_dumb:
            dumb_df = dumbbell_data(df_reg, tahun)
            if dumb_df.empty:
                render_empty_state(
                    f"Tidak ada provinsi dengan pasangan data Perkotaan dan Perdesaan pada tahun {tahun}.",
                    "Perluas pilihan wilayah pulau di sidebar.",
                )
            else:
                with st.container(key="panel_v4"):
                    fig_v4 = chart_v4_dumbbell_kota_desa(
                        df_reg,
                        tahun=tahun,
                        sorotan=sorotan,
                        tema=tema,
                        show_footer=False,
                    )
                    st.plotly_chart(fig_v4, width="stretch", theme=None, config=PLOTLY_CONFIG)
                    cap_v4 = f"{SUMBER_RINGKAS} * {CATATAN_KEPRIAU_2022}" if bool(dumb_df["flag_anomali_internet"].any()) else SUMBER_RINGKAS
                    st.caption(cap_v4)

    with tab_corr:
        col_ipm, col_msk = st.columns([1, 1], gap="large")
        with col_ipm:
            with st.container(key="panel_v5"):
                fig_v5, stat_ipm = chart_v5_scatter_ipm(
                    df_reg,
                    tahun=tahun,
                    tipe=tipe,
                    sorotan=sorotan,
                    tema=tema,
                    show_footer=False,
                )
                st.plotly_chart(fig_v5, width="stretch", theme=None, config=PLOTLY_CONFIG)
                cap_v5 = f"{SUMBER_RINGKAS} * {CATATAN_KEPRIAU_2022}" if (tahun == 2022 and has_kepriau) else SUMBER_RINGKAS
                st.caption(cap_v5)
                if tahun in (2022, 2023):
                    st.caption(CATATAN_V5_2022_2023)
                if stat_ipm is None:
                    st.info("Data tidak cukup (n < 3) untuk menghitung korelasi IPM pada filter saat ini.")

        with col_msk:
            with st.container(key="panel_v6"):
                fig_v6, stat_msk = chart_v6_scatter_miskin(
                    df_reg,
                    tahun=tahun,
                    tipe=tipe,
                    sorotan=sorotan,
                    tema=tema,
                    show_footer=False,
                )
                st.plotly_chart(fig_v6, width="stretch", theme=None, config=PLOTLY_CONFIG)
                base_v6 = f"SUMBER: BPS (SUSENAS & KEMISKINAN P0 SEMESTER 1 MARET), DIAKSES {TANGGAL_AKSES.upper()}."
                cap_v6 = f"{base_v6} * {CATATAN_KEPRIAU_2022}" if (tahun == 2022 and has_kepriau) else base_v6
                st.caption(cap_v6)
                if stat_msk is None:
                    st.info("Data tidak cukup (n < 3) untuk menghitung korelasi Kemiskinan pada filter saat ini.")

        ipm_headline = f"r = {stat_ipm['r']:+.3f} (n={stat_ipm['n']})" if stat_ipm else "Data tidak cukup (n < 3)"
        msk_headline = f"r = {stat_msk['r']:+.3f} (n={stat_msk['n']})" if stat_msk else "Data tidak cukup (n < 3)"
        if not dumb_df.empty:
            widest = dumb_df.iloc[0]
            gap_headline = f"{widest['provinsi']} ({widest['gap_kota_desa']:+.2f} poin)"
            gap_detail = "Selisih tertinggi antara akses internet Perkotaan dan Perdesaan pada filter aktif."
        else:
            gap_headline = "Tidak ada pasangan kota-desa"
            gap_detail = "Perluas filter wilayah pulau untuk melihat perbandingan kota dan desa."

        render_insight_strip(
            f"RINGKASAN ANALISIS · {tahun}",
            [
                {
                    "tag": "GAP KOTA-DESA TERLEBAR",
                    "headline": gap_headline,
                    "detail": gap_detail,
                },
                {
                    "tag": "KORELASI IPM",
                    "headline": ipm_headline,
                    "detail": "Hubungan linear antara persentase akses internet dan Indeks Pembangunan Manusia.",
                },
                {
                    "tag": "KORELASI KEMISKINAN (P0)",
                    "headline": msk_headline,
                    "detail": "Hubungan linear antara persentase akses internet dan persentase penduduk miskin.",
                },
            ],
        )

    with tab_dist:
        sub_dist = df_reg[(df_reg["tipe_daerah"] == tipe) & df_reg["persen_internet"].notna()]
        if sub_dist.empty:
            render_empty_state(
                f"Tidak ada data sebaran untuk tipe {tipe} pada wilayah terpilih.",
                "Ubah filter wilayah pulau atau tipe daerah di sidebar.",
            )
        else:
            with st.container(key="panel_v8"):
                fig_v8 = chart_v8_distribusi(df_reg, tipe=tipe, tahun_aktif=tahun, tema=tema, show_footer=False)
                st.plotly_chart(fig_v8, width="stretch", theme=None, config=PLOTLY_CONFIG)
                st.caption(SUMBER_RINGKAS)

    render_footer_expanders()
