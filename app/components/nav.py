import pandas as pd
import streamlit as st


def render_editorial_nav(active_page: str, df_long: pd.DataFrame, on_hero: bool = False):
    pages_map = st.session_state.get("_pages_map", {})
    tema_aktif = st.session_state.get("tema", "Terang")
    lang_aktif = st.session_state.get("lang", "ID")
    csv_bytes = df_long.to_csv(index=False).encode("utf-8")

    with st.container(key="ed_topbar"):
        col_logo, col_ov, col_an, col_geo, col_dl, col_lang, col_theme = st.columns(
            [22, 13, 13, 15, 21, 8, 8],
            gap="small",
            vertical_alignment="center",
        )

        with col_logo:
            st.markdown(
                '<div class="ed-brand">'
                '<span class="ed-brand-mark">Jejak Digital.</span>'
                '<span class="ed-brand-sub">BPS SUSENAS 2019-2024</span>'
                "</div>",
                unsafe_allow_html=True,
            )

        with col_ov:
            if "overview" in pages_map:
                st.page_link(pages_map["overview"], label="Overview", width="stretch")

        with col_an:
            if "analysis" in pages_map:
                st.page_link(pages_map["analysis"], label="Analysis", width="stretch")

        with col_geo:
            if "geographic" in pages_map:
                st.page_link(pages_map["geographic"], label="Geographic", width="stretch")

        with col_dl:
            st.download_button(
                label="UNDUH DATA",
                data=csv_bytes,
                file_name="dataset_final_long.csv",
                mime="text/csv",
                key=f"nav_dl_{active_page}",
                width="stretch",
                help="Unduh dataset bersih 38 provinsi (CSV).",
            )

        with col_lang:
            next_lang = "EN" if lang_aktif == "ID" else "ID"
            if st.button(
                lang_aktif,
                key=f"nav_lang_{active_page}",
                width="stretch",
                help=f"Ubah label tajuk ke mode {next_lang} (konten data tetap Bahasa Indonesia).",
            ):
                st.session_state["lang"] = next_lang
                st.rerun()

        with col_theme:
            icon_lbl = "◐" if tema_aktif == "Terang" else "◑"
            if st.button(
                icon_lbl,
                key=f"nav_theme_{active_page}",
                width="stretch",
                help="Ubah tema antara mode Terang dan Gelap.",
            ):
                st.session_state["_pending_tema"] = "Gelap" if tema_aktif == "Terang" else "Terang"
                st.rerun()
