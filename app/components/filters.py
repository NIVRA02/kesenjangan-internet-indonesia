import streamlit as st

from src.config import PROVINCE_ORDER, TAHUN_LIST, TIPE_DAERAH_ORDER, WILAYAH_ORDER


def init_filter_state():
    defaults = {
        "tema": "Terang",
        "lang": "ID",
        "tahun": 2024,
        "tipe_daerah": "Perkotaan+Perdesaan",
        "wilayah_pulau": list(WILAYAH_ORDER),
        "provinsi_sorotan": "Tidak ada",
        "provinsi_terpilih": "PAPUA PEGUNUNGAN",
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


def _sync_sorotan_to_detail():
    sorotan = st.session_state.get("provinsi_sorotan", "Tidak ada")
    if sorotan in PROVINCE_ORDER:
        st.session_state["provinsi_terpilih"] = sorotan


def _reset_data_filters():
    st.session_state["tahun"] = 2024
    st.session_state["tipe_daerah"] = "Perkotaan+Perdesaan"
    st.session_state["wilayah_pulau"] = list(WILAYAH_ORDER)
    st.session_state["provinsi_sorotan"] = "Tidak ada"


def render_sidebar_filters() -> dict:
    init_filter_state()
    with st.sidebar:
        st.markdown('<div class="sb-section-label">( PENGATURAN TAMPILAN )</div>', unsafe_allow_html=True)
        st.radio(
            "TEMA TAMPILAN",
            options=["Terang", "Gelap"],
            key="tema",
            horizontal=True,
            help="Mode Terang (Editorial Bone #DEDFD3) atau Gelap (Inversi Ink #1E1E1C).",
        )

        st.markdown('<div class="sb-section-label">( FILTER GLOBAL )</div>', unsafe_allow_html=True)
        st.select_slider(
            "Tahun",
            options=TAHUN_LIST,
            key="tahun",
        )
        st.radio(
            "Tipe daerah",
            options=TIPE_DAERAH_ORDER,
            key="tipe_daerah",
        )
        st.multiselect(
            "Wilayah pulau",
            options=WILAYAH_ORDER,
            key="wilayah_pulau",
            placeholder="Pilih minimal satu wilayah pulau",
        )
        st.selectbox(
            "Provinsi sorotan",
            options=["Tidak ada"] + PROVINCE_ORDER,
            key="provinsi_sorotan",
            on_change=_sync_sorotan_to_detail,
            help="Menyorot provinsi di Analysis dan menyinkronkan panel detail Geographic saat dipilih.",
        )
        st.button(
            "ATUR ULANG FILTER",
            on_click=_reset_data_filters,
            width="stretch",
            help="Mengembalikan tahun, tipe daerah, wilayah pulau, dan sorotan ke nilai awal.",
        )

    return {
        "tema": st.session_state["tema"],
        "lang": st.session_state["lang"],
        "tahun": int(st.session_state["tahun"]),
        "tipe_daerah": st.session_state["tipe_daerah"],
        "wilayah_pulau": list(st.session_state["wilayah_pulau"]),
        "provinsi_sorotan": st.session_state["provinsi_sorotan"],
    }
