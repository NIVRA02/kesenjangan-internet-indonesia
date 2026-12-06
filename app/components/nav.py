import pandas as pd
import streamlit as st


def render_editorial_nav(active_page: str, df_long: pd.DataFrame, on_hero: bool = False):
    pages_map = st.session_state.get("_pages_map", {})
    tema_aktif = st.session_state.get("tema", "Terang")
    lang_aktif = st.session_state.get("lang", "ID")
    container_key = "ed_nav_hero" if on_hero else "ed_nav_plain"

    csv_bytes = df_long.to_csv(index=False).encode("utf-8")

    with st.container(key=container_key):
        col_logo, col_nav1, col_nav2, col_actions = st.columns([17, 19, 22, 42], gap="small")

        with col_logo:
            st.markdown(
                '<div class="ed-logo-box"><span class="ed-logo-line">Jejak</span><span class="ed-logo-line">Digital.</span></div>',
                unsafe_allow_html=True,
            )

        with col_nav1:
            if "overview" in pages_map:
                lbl_ov = "( OVERVIEW )" if active_page == "overview" else "OVERVIEW"
                st.page_link(pages_map["overview"], label=lbl_ov, width="stretch")
            if "analysis" in pages_map:
                lbl_an = "( ANALYSIS )" if active_page == "analysis" else "ANALYSIS"
                st.page_link(pages_map["analysis"], label=lbl_an, width="stretch")
            if "geographic" in pages_map:
                lbl_geo = "( GEOGRAPHIC )" if active_page == "geographic" else "GEOGRAPHIC"
                st.page_link(pages_map["geographic"], label=lbl_geo, width="stretch")

        with col_nav2:
            st.markdown(
                '<nav class="ed-anchor-col" aria-label="Navigasi informasi halaman">'
                '<a href="#bagian-sumber" target="_self" class="ed-nav-anchor">DATA DAN SUMBER</a>'
                '<a href="#bagian-metodologi" target="_self" class="ed-nav-anchor">METODOLOGI</a>'
                '<a href="#bagian-tentang" target="_self" class="ed-nav-anchor">TENTANG</a>'
                "</nav>",
                unsafe_allow_html=True,
            )

        with col_actions:
            c_dl, c_lang, c_theme = st.columns([64, 18, 18], gap="small")
            with c_dl:
                st.download_button(
                    label="UNDUH DATA",
                    data=csv_bytes,
                    file_name="dataset_final_long.csv",
                    mime="text/csv",
                    key=f"nav_dl_{active_page}",
                    width="stretch",
                    help="Unduh dataset bersih 38 provinsi (CSV).",
                )
            with c_lang:
                next_lang = "EN" if lang_aktif == "ID" else "ID"
                if st.button(
                    lang_aktif,
                    key=f"nav_lang_{active_page}",
                    width="stretch",
                    help=f"Ubah label tajuk ke mode {next_lang} (konten data tetap Bahasa Indonesia).",
                ):
                    st.session_state["lang"] = next_lang
                    st.rerun()
            with c_theme:
                # Simbol kontras monokrom (lingkaran setengah) untuk toggle Terang/Gelap lewat staging key aman.
                icon_lbl = "◐" if tema_aktif == "Terang" else "◑"
                if st.button(
                    icon_lbl,
                    key=f"nav_theme_{active_page}",
                    width="stretch",
                    help="Ubah tema antara mode Terang (Bone) dan Gelap (Ink).",
                ):
                    st.session_state["_pending_tema"] = "Gelap" if tema_aktif == "Terang" else "Terang"
                    st.rerun()
