import html

import pandas as pd
import streamlit as st

from app.components.charts import PLOTLY_CONFIG, SUMBER_RINGKAS, chart_detail_provinsi, chart_v3_choropleth
from app.components.layout import (
    get_data_or_stop,
    render_context_notices,
    render_empty_state,
    render_footer_expanders,
    render_page_header,
)
from app.components.nav import render_editorial_nav
from src.analysis import ranking
from src.config import (
    CATATAN_KEPRIAU_2022,
    DOB_PAPUA,
    GEO_TO_PROVINCE,
    PAPUA_INDUK,
    PROVINCE_ORDER,
    TANGGAL_AKSES,
    sample_continuous_color,
)


def _fmt_pct(val) -> str:
    return f"{val:.2f}%" if pd.notna(val) else "Tidak ada data"


def _fmt_num(val, suffix: str = "") -> str:
    return f"{val:.2f}{suffix}" if pd.notna(val) else "Tidak ada data"


def render():
    df_long, df_nasional, geojson = get_data_or_stop()
    flt = st.session_state["active_filters"]
    tema = flt["tema"]
    tahun = flt["tahun"]
    tipe = flt["tipe_daerah"]
    wilayah = flt["wilayah_pulau"]
    sorotan = flt["provinsi_sorotan"]

    pending_prov = st.session_state.pop("_map_clicked_prov", None)
    if pending_prov in PROVINCE_ORDER:
        st.session_state["provinsi_terpilih"] = pending_prov

    def _on_detail_prov_change():
        sel = st.session_state.get("provinsi_terpilih")
        cur_sorotan = st.session_state.get("provinsi_sorotan", "Tidak ada")
        if cur_sorotan != "Tidak ada" and sel in PROVINCE_ORDER and sel != cur_sorotan:
            st.session_state["_pending_sorotan"] = sel

    render_editorial_nav("geographic", df_long=df_long, on_hero=False)

    render_page_header(
        kicker=f"38 PROVINSI · TAHUN {tahun} · {tipe.upper()}",
        title="SEBARAN GEOGRAFIS",
        subtitle=(
            "EKSPLORASI POLA SPASIAL LINTAS PROVINSI, DETAIL INDIKATOR TIAP WILAYAH, "
            "DAN TABEL DATA TERSARING YANG SIAP DIUNDUH."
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

    tab_map, tab_tbl = st.tabs([
        "1. Peta Interaktif & Detail Provinsi",
        "2. Tabel Data & Unduh CSV",
    ])

    with tab_map:
        col_map, col_detail = st.columns([62, 38], gap="large")

        with col_detail:
            prov_terpilih = st.selectbox(
                "PILIH PROVINSI UNTUK PANEL DETAIL",
                options=PROVINCE_ORDER,
                key="provinsi_terpilih",
                on_change=_on_detail_prov_change,
                help="Tersinkron otomatis dengan Provinsi sorotan di sidebar atau klik langsung poligon peta.",
            )

        with col_map.container(key="panel_v3"):
            scale_mode = st.radio(
                "SKALA WARNA PETA",
                options=["Sekuensial (0-100%)", "Divergen vs Nasional (±poin)"],
                key="map_scale_mode",
                horizontal=True,
                help="Sekuensial menampilkan capaian absolut 0-100%; Divergen menonjolkan selisih di atas (Biru) atau di bawah (Vermilion) rata-rata nasional.",
            )
            fig_v3 = chart_v3_choropleth(
                df_full=df_long,
                geojson=geojson,
                tahun=tahun,
                tipe=tipe,
                wilayah_aktif=wilayah,
                provinsi_terpilih=prov_terpilih,
                sorotan=sorotan,
                tema=tema,
                show_footer=False,
                scale_mode=scale_mode,
            )
            event = st.plotly_chart(
                fig_v3,
                width="stretch",
                theme=None,
                config=PLOTLY_CONFIG,
                on_select="rerun",
                selection_mode="points",
                key="choropleth_v3",
            )
            if event and hasattr(event, "selection") and event.selection and event.selection.points:
                pt = event.selection.points[0]
                loc = pt.get("location")
                mapped = GEO_TO_PROVINCE.get(loc)
                if mapped and mapped != st.session_state.get("_last_map_loc"):
                    st.session_state["_last_map_loc"] = mapped
                    if mapped != prov_terpilih:
                        st.session_state["_map_clicked_prov"] = mapped
                        if sorotan != "Tidak ada":
                            st.session_state["_pending_sorotan"] = mapped
                        st.rerun()

            src_map = f"SUMBER: BPS (SUSENAS, DIAKSES {TANGGAL_AKSES.upper()}); PETA: DENYHERIANTO (CC BY 4.0)."
            if tahun == 2022 and has_kepriau:
                src_map = f"{src_map} * {CATATAN_KEPRIAU_2022}"
            st.caption(src_map)
            st.caption(
                "Catatan spasial: luas daratan di peta tidak sebanding dengan jumlah penduduk. "
                "Bandingkan dengan grafik peringkat pada halaman Analysis."
            )

        with col_detail:
            sub_p = df_long[(df_long["provinsi"] == prov_terpilih) & (df_long["tahun"] == tahun)]
            row_kota = sub_p[sub_p["tipe_daerah"] == "Perkotaan"].iloc[0]
            row_desa = sub_p[sub_p["tipe_daerah"] == "Perdesaan"].iloc[0]
            row_tot = sub_p[sub_p["tipe_daerah"] == "Perkotaan+Perdesaan"].iloc[0]
            row_act = sub_p[sub_p["tipe_daerah"] == tipe].iloc[0]

            rank_all = ranking(df_long, tahun, tipe)
            rank_match = rank_all[rank_all["provinsi"] == prov_terpilih]
            if not rank_match.empty:
                peringkat_txt = f"#{int(rank_match['peringkat'].iloc[0])} dari {len(rank_all)}"
            else:
                peringkat_txt = "Tidak ada data"

            kat_ipm = row_tot["kategori_ipm"] if pd.notna(row_tot["kategori_ipm"]) else "Tidak ada data"
            selisih_txt = (
                f"{row_act['selisih_dari_nasional']:+.2f} poin"
                if pd.notna(row_act["selisih_dari_nasional"])
                else "Tidak ada data"
            )
            gap_txt = (
                f"{row_tot['gap_kota_desa']:+.2f} poin"
                if pd.notna(row_tot["gap_kota_desa"])
                else "Tidak ada data"
            )

            above_nat = pd.notna(row_act["selisih_dari_nasional"]) and row_act["selisih_dari_nasional"] > 0
            selisih_cls = "ed-stat-main" if above_nat else "ed-stat-accent"
            val_prov = row_act["persen_internet"]
            val_nas = row_act["persen_internet_nasional"]
            bullet_html = ""
            if pd.notna(val_prov) and pd.notna(val_nas):
                p_pct = max(0.0, min(100.0, float(val_prov)))
                n_pct = max(0.0, min(100.0, float(val_nas)))
                bar_clr = sample_continuous_color(p_pct, tema)
                bullet_html = (
                    f'<div class="ed-bullet-wrap">'
                    f'<div class="detail-stat-label">POSISI TERHADAP RATA-RATA NASIONAL ({n_pct:.2f}%)</div>'
                    f'<div class="ed-bullet-track" aria-hidden="true">'
                    f'<div class="ed-bullet-fill" style="width: {p_pct:.1f}%; background-color: {bar_clr};"></div>'
                    f'<div class="ed-bullet-marker" style="left: {n_pct:.1f}%;" title="Nasional {n_pct:.2f}%"></div>'
                    f'</div>'
                    f'<div class="ed-bullet-legend"><span>0%</span><span>Nasional: {n_pct:.2f}%</span><span>100%</span></div>'
                    f'</div>'
                )
            st.markdown(
                f'<div class="detail-panel">'
                f'<div class="detail-kicker">( {html.escape(str(row_tot["wilayah_pulau"]).upper())} · IPM {html.escape(str(kat_ipm).upper())} )</div>'
                f'<div class="detail-title" role="heading" aria-level="2">{html.escape(prov_terpilih)} ({tahun})</div>'
                f'<div class="detail-hero-stat">'
                f'<div class="detail-stat-label">( TOTAL {html.escape(tipe.upper())} )</div>'
                f'<div class="detail-hero-val">{_fmt_pct(row_act["persen_internet"])}</div>'
                f"{bullet_html}"
                f"</div>"
                f'<div class="detail-grid">'
                f'<div><div class="detail-stat-label">Peringkat nasional</div><div class="detail-stat-val">{html.escape(peringkat_txt)}</div></div>'
                f'<div><div class="detail-stat-label">Selisih dari nasional</div><div class="detail-stat-val {selisih_cls}">{html.escape(selisih_txt)}</div></div>'
                f'<div><div class="detail-stat-label">Perkotaan</div><div class="detail-stat-val">{_fmt_pct(row_kota["persen_internet"])}</div></div>'
                f'<div><div class="detail-stat-label">Perdesaan</div><div class="detail-stat-val ed-stat-accent">{_fmt_pct(row_desa["persen_internet"])}</div></div>'
                f'<div><div class="detail-stat-label">Gap Kota - Desa</div><div class="detail-stat-val">{html.escape(gap_txt)}</div></div>'
                f'<div><div class="detail-stat-label">IPM (SP2010)</div><div class="detail-stat-val">{_fmt_num(row_tot["ipm"])}</div></div>'
                f'<div><div class="detail-stat-label">Kemiskinan P0 Maret</div><div class="detail-stat-val">{_fmt_pct(row_act["persen_miskin"])}</div></div>'
                f"</div></div>",
                unsafe_allow_html=True,
            )

            context_notes = []
            if prov_terpilih in DOB_PAPUA and tahun < 2024:
                context_notes.append(
                    f"{prov_terpilih} merupakan DOB Papua. Data Internet dan Kemiskinan baru tersedia mulai 2024."
                )
            if prov_terpilih in PAPUA_INDUK and tahun == 2024:
                context_notes.append(
                    f"Angka {prov_terpilih} tahun 2024 mencerminkan wilayah setelah pemekaran DOB, "
                    "sehingga lonjakan dibanding 2023 merupakan efek perubahan batas wilayah."
                )
            if prov_terpilih == "KEP. RIAU" and tahun == 2022:
                context_notes.append(CATATAN_KEPRIAU_2022)
            if prov_terpilih == "DKI JAKARTA":
                context_notes.append("DKI JAKARTA seluruhnya wilayah perkotaan sehingga data Perdesaan kosong.")

            for note in context_notes:
                st.caption(note)

        with st.container(key="panel_det"):
            fig_det = chart_detail_provinsi(df_long, df_nasional, prov_terpilih, tema=tema, show_footer=False)
            st.plotly_chart(fig_det, width="stretch", theme=None, config=PLOTLY_CONFIG)
            st.caption(SUMBER_RINGKAS)

    with tab_tbl:
        tbl = df_reg[(df_reg["tahun"] == tahun) & (df_reg["tipe_daerah"] == tipe)][
            [
                "provinsi",
                "wilayah_pulau",
                "persen_internet",
                "selisih_dari_nasional",
                "status_vs_nasional",
                "gap_kota_desa",
                "ipm",
                "persen_miskin",
            ]
        ].sort_values(by=["persen_internet", "provinsi"], ascending=[False, True], na_position="last")

        if tbl.empty:
            render_empty_state(
                "Tabel data kosong untuk filter aktif.",
                "Pilih minimal satu wilayah pulau di sidebar.",
            )
        else:
            st.dataframe(
                tbl,
                width="stretch",
                hide_index=True,
                column_config={
                    "provinsi": st.column_config.TextColumn("Provinsi"),
                    "wilayah_pulau": st.column_config.TextColumn("Wilayah pulau"),
                    "persen_internet": st.column_config.NumberColumn("Internet (%)", format="%.2f"),
                    "selisih_dari_nasional": st.column_config.NumberColumn("Selisih nasional (poin)", format="%+.2f"),
                    "status_vs_nasional": st.column_config.TextColumn("Status nasional"),
                    "gap_kota_desa": st.column_config.NumberColumn("Gap kota-desa (poin)", format="%+.2f"),
                    "ipm": st.column_config.NumberColumn("IPM", format="%.2f"),
                    "persen_miskin": st.column_config.NumberColumn("Kemiskinan P0 Maret (%)", format="%.2f"),
                },
            )
            csv_bytes = tbl.to_csv(index=False).encode("utf-8")
            safe_tipe = tipe.lower().replace("+", "_")
            st.download_button(
                label="UNDUH TABEL TERSARING (CSV)",
                data=csv_bytes,
                file_name=f"akses_internet_{tahun}_{safe_tipe}.csv",
                mime="text/csv",
            )

    render_footer_expanders()
