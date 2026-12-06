import importlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import streamlit as st

import src.config as _cfg

# Muat ulang src.config agar perubahan palet di luar folder app/ langsung aktif saat Streamlit rerun.
importlib.reload(_cfg)

from app.components.filters import render_sidebar_filters
from app.components.layout import inject_theme_css
from app.views import analysis, geographic, overview
from src.config import PROVINCE_ORDER

st.set_page_config(
    page_title="Kesenjangan Akses Internet Indonesia (2019-2024)",
    layout="wide",
    initial_sidebar_state="auto",
)

# Terapkan sinkronisasi tertunda sebelum widget sidebar dirender.
pending_tema = st.session_state.pop("_pending_tema", None)
if pending_tema in ("Terang", "Gelap"):
    st.session_state["tema"] = pending_tema

pending_sorotan = st.session_state.pop("_pending_sorotan", None)
if pending_sorotan in PROVINCE_ORDER:
    st.session_state["provinsi_sorotan"] = pending_sorotan

active_filters = render_sidebar_filters()
st.session_state["active_filters"] = active_filters
inject_theme_css(active_filters["tema"])

page_overview = st.Page(overview.render, title="Overview", url_path="overview", default=True)
page_analysis = st.Page(analysis.render, title="Analysis", url_path="analysis")
page_geographic = st.Page(geographic.render, title="Geographic dan Detail", url_path="geographic")

st.session_state["_pages_map"] = {
    "overview": page_overview,
    "analysis": page_analysis,
    "geographic": page_geographic,
}

# position="hidden" memindahkan navigasi utama ke bar editorial 2-kolom ala referensi.
nav = st.navigation([page_overview, page_analysis, page_geographic], position="hidden")
nav.run()
