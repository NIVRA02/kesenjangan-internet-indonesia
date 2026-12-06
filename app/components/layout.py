import base64
import html
import json
from pathlib import Path

import pandas as pd
import streamlit as st

import src.config as _cfg
from src.config import (
    CATATAN_KEPRIAU_2022,
    CLEAN_DIR,
    GEOJSON_PATH,
    LONG_COLUMNS,
    NASIONAL_COLUMNS,
    SUMBER_DATA,
    TANGGAL_AKSES,
    WILAYAH_ORDER,
    sample_continuous_color,
)

ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets"
CSS_PATH = ASSETS_DIR / "styles.css"
FONTS_DIR = ASSETS_DIR / "fonts"


@st.cache_data(show_spinner=False)
def load_clean_data() -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    long_path = CLEAN_DIR / "dataset_final_long.csv"
    nas_path = CLEAN_DIR / "dataset_nasional.csv"
    if not long_path.is_file() or not nas_path.is_file():
        raise FileNotFoundError(
            f"File dataset bersih tidak ditemukan di {CLEAN_DIR}. Jalankan 'python -m src.cleaning' terlebih dahulu."
        )
    if not GEOJSON_PATH.is_file():
        raise FileNotFoundError(f"File GeoJSON tidak ditemukan di {GEOJSON_PATH}.")

    df_long = pd.read_csv(long_path)
    df_nasional = pd.read_csv(nas_path)

    missing_long = [c for c in LONG_COLUMNS if c not in df_long.columns]
    missing_nas = [c for c in NASIONAL_COLUMNS if c not in df_nasional.columns]
    if missing_long or missing_nas:
        raise ValueError(
            f"Skema dataset tidak sesuai. Kolom hilang long={missing_long}, nasional={missing_nas}."
        )

    with open(GEOJSON_PATH, encoding="utf-8") as f:
        geojson = json.load(f)
    return df_long, df_nasional, geojson


@st.cache_data(show_spinner=False)
def _build_font_faces_css() -> str:
    # Muat font lokal woff2 secara luring sebagai data-URI agar tipografi tetap konsisten tanpa internet.
    specs = [
        ("Archivo", 400, "archivo_400.woff2"),
        ("Archivo", 600, "archivo_600.woff2"),
        ("Archivo", 900, "archivo_900.woff2"),
        ("Instrument Serif", 400, "instrument_serif_400.woff2"),
    ]
    blocks = []
    for family, weight, filename in specs:
        fpath = FONTS_DIR / filename
        if fpath.is_file():
            b64 = base64.b64encode(fpath.read_bytes()).decode("ascii")
            blocks.append(
                f"@font-face {{ font-family: '{family}'; font-weight: {weight}; font-style: normal; "
                f"font-display: swap; src: url('data:font/woff2;base64,{b64}') format('woff2'); }}"
            )
    return "\n".join(blocks)


def get_data_or_stop() -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    try:
        with st.spinner("Memuat dataset bersih dan batas 38 provinsi..."):
            return load_clean_data()
    except Exception as exc:
        st.error(f"Gagal memuat data dashboard: {exc}")
        st.stop()


def inject_theme_css(tema: str):
    t = _cfg.THEMES.get(tema, _cfg.THEMES["Terang"])
    css_body = CSS_PATH.read_text(encoding="utf-8")
    fonts_css = _build_font_faces_css()
    color_scheme = "dark" if tema == "Gelap" else "light"
    grain_opacity = "0.065" if tema == "Terang" else "0.045"
    grain_blend = "multiply" if tema == "Terang" else "screen"
    hero_left_top = "#84857D" if tema == "Terang" else "#141412"
    vars_block = f"""
    {fonts_css}
    :root {{
      color-scheme: {color_scheme};
      --bone: {t["bg"]};
      --bone-2: {t["surface"]};
      --paper: {t["paper"]};
      --ink: {t["ink"]};
      --ink-2: {t["ink_2"]};
      --bg: {t["bg"]};
      --surface: {t["surface"]};
      --border: {t["border"]};
      --gray-hi: {t["gray_hi"]};
      --grid: {t["grid"]};
      --text: {t["text"]};
      --text-muted: {t["text_muted"]};
      --photo-top: {t["photo_top"]};
      --hero-left-top: {hero_left_top};
      --pos-color: {t["pos_color"]};
      --pos-text-ui: {t["pos_text_ui"]};
      --accent: {t["accent"]};
      --accent-text-ui: {t["accent_text_ui"]};
      --accent-text: {t["accent_text"]};
      --nb-highlight: {t.get("nb_highlight", "#FFD84D")};
      --nb-highlight-ink: #111111;
      --nb-shadow: {t.get("nb_shadow", "#111111")};
      --grain-opacity: {grain_opacity};
      --grain-blend: {grain_blend};
      --primary-color: {t["accent"]};
      --background-color: {t["bg"]};
      --secondary-background-color: {t["surface"]};
      --text-color: {t["text"]};
    }}
    """
    st.markdown(f"<style>\n{vars_block}\n{css_body}\n</style>", unsafe_allow_html=True)


def render_page_header(kicker: str, title: str, subtitle: str):
    k_esc = html.escape(kicker)
    t_esc = html.escape(title)
    s_esc = html.escape(subtitle)
    st.markdown(
        f'<header class="editorial-page-header">'
        f'<div class="ed-kicker-row"><span class="ed-bracket">( {k_esc} )</span></div>'
        f'<h1 class="ed-page-title">{t_esc}</h1>'
        f'<p class="ed-page-subtitle">{s_esc}</p>'
        f"</header>",
        unsafe_allow_html=True,
    )


def render_section_heading(num_str: str, title: str, anchor_id: str | None = None):
    n_esc = html.escape(num_str)
    t_esc = html.escape(title)
    id_attr = f' id="{html.escape(anchor_id)}"' if anchor_id else ""
    st.markdown(
        f'<div class="ed-section-head"{id_attr}>'
        f'<span class="ed-section-num">{{ {n_esc} }}</span>'
        f'<h2 class="ed-section-title">{t_esc}</h2>'
        f"</div>",
        unsafe_allow_html=True,
    )


def render_context_notices(tahun: int, tipe: str, has_kepriau: bool = False):
    notes = []
    if tahun < 2024:
        notes.append(
            f"Tahun {tahun}: 4 provinsi DOB Papua belum memiliki data Internet dan Kemiskinan terpisah, "
            "sedangkan PAPUA dan PAPUA BARAT masih menggunakan cakupan wilayah sebelum pemekaran."
        )
    if tipe == "Perdesaan":
        notes.append(
            "Tipe Perdesaan: DKI JAKARTA tidak memiliki wilayah perdesaan sehingga tidak tampil pada tampilan ini."
        )
    if tahun == 2022 and has_kepriau:
        notes.append(CATATAN_KEPRIAU_2022)

    if notes:
        joined = "<br>".join(html.escape(n) for n in notes)
        st.markdown(f'<div class="context-banner"><span class="context-tag">( CATATAN DATA )</span> {joined}</div>', unsafe_allow_html=True)


def render_active_filter_bar(flt: dict):
    tahun = int(flt.get("tahun", 2024))
    tipe = str(flt.get("tipe_daerah", "Perkotaan+Perdesaan"))
    wilayah = flt.get("wilayah_pulau", [])
    sorotan = str(flt.get("provinsi_sorotan", "Tidak ada"))

    wil_txt = "SEMUA PULAU (6/6)" if len(wilayah) == 6 else f"{len(wilayah)}/6 WILAYAH"
    chips = [
        f'<span class="ed-filter-chip">TAHUN: {tahun}</span>',
        f'<span class="ed-filter-chip">TIPE: {html.escape(tipe.upper())}</span>',
        f'<span class="ed-filter-chip">CAKUPAN: {html.escape(wil_txt)}</span>',
    ]
    if sorotan and sorotan != "Tidak ada":
        chips.append(f'<span class="ed-filter-chip ed-filter-chip--accent">SOROTAN: {html.escape(sorotan)}</span>')

    st.markdown(
        f'<div class="ed-filter-bar" role="status" aria-label="Ringkasan filter aktif">'
        f'<span class="ed-filter-label">( FILTER AKTIF )</span>{"".join(chips)}</div>',
        unsafe_allow_html=True,
    )


def render_insight_strip(title: str, items: list[dict]):
    if not items:
        return
    cards = []
    for item in items:
        tag = html.escape(str(item["tag"]).upper())
        val = html.escape(str(item["headline"]))
        detail = html.escape(str(item["detail"]))
        cards.append(
            f'<div class="ed-insight-item">'
            f'<div class="ed-insight-tag">{tag}</div>'
            f'<div class="ed-insight-val">{val}</div>'
            f'<div class="ed-insight-detail">{detail}</div>'
            f"</div>"
        )
    st.markdown(
        f'<section class="ed-insight-box" aria-label="{html.escape(title)}">'
        f'<div class="ed-insight-head">( {html.escape(title.upper())} )</div>'
        f'<div class="ed-insight-grid">{"".join(cards)}</div>'
        f"</section>",
        unsafe_allow_html=True,
    )


def render_kpi_strip(items: list[dict]):
    tema = st.session_state.get("tema", "Terang")
    cards = []
    for idx, item in enumerate(items):
        is_accent = bool(item.get("accent", False))
        cls = "ed-kpi-card ed-kpi-card--primary" if idx == 0 else (
            "ed-kpi-card ed-kpi-card--accent" if is_accent else "ed-kpi-card"
        )
        lbl = html.escape(str(item["label"]).upper())
        val = html.escape(str(item["value"]))
        if val.endswith(" poin"):
            val = f'{val[:-5]}<span class="ed-kpi-unit">poin</span>'
        sub = html.escape(str(item.get("sub", "")))
        pct = item.get("pct")
        bar_html = ""
        if pct is not None and pd.notna(pct):
            clamped = max(0.0, min(100.0, float(pct)))
            bar_clr = sample_continuous_color(clamped, tema)
            bar_html = (
                f'<div class="ed-kpi-bar-track" aria-hidden="true">'
                f'<div class="ed-kpi-bar-fill" style="width: {clamped:.1f}%; background-color: {bar_clr};"></div></div>'
            )
        cards.append(
            f'<div class="{cls}">'
            f'<div class="ed-kpi-label">( {lbl} )</div>'
            f'<div class="ed-kpi-value">{val}</div>'
            f'<div class="ed-kpi-sub">{sub}</div>'
            f"{bar_html}"
            f"</div>"
        )
    st.markdown(f'<section class="ed-kpi-strip">{"".join(cards)}</section>', unsafe_allow_html=True)


def render_regional_pulse(df_reg: pd.DataFrame, tahun: int, tipe: str, nas_val: float):
    tema = st.session_state.get("tema", "Terang")
    sub = df_reg[(df_reg["tahun"] == tahun) & (df_reg["tipe_daerah"] == tipe) & df_reg["persen_internet"].notna()]
    cards = []
    for reg in WILAYAH_ORDER:
        reg_df = sub[sub["wilayah_pulau"] == reg]
        if reg_df.empty:
            val_txt = "N/A"
            sub_txt = "Tidak terpilih"
            pct = 0.0
            bar_clr = "var(--gray-hi)"
        else:
            mean_val = float(reg_df["persen_internet"].mean())
            n_prov = len(reg_df)
            val_txt = f"{mean_val:.1f}%"
            sub_txt = f"{n_prov} prov"
            pct = max(0.0, min(100.0, mean_val))
            bar_clr = sample_continuous_color(pct, tema)
        cards.append(
            f'<div class="ed-region-card" style="border-top: 4px solid {bar_clr};">'
            f'<div class="ed-region-name">{html.escape(reg)}</div>'
            f'<div class="ed-region-val">{val_txt}</div>'
            f'<div class="ed-region-sub">{sub_txt}</div>'
            f'<div class="ed-kpi-bar-track" aria-hidden="true">'
            f'<div class="ed-kpi-bar-fill" style="width: {pct:.1f}%; background-color: {bar_clr};"></div></div>'
            f"</div>"
        )
    st.markdown(
        f'<div class="ed-mini-head">Rata-rata akses internet per wilayah pulau, {tahun} ({html.escape(tipe)}). '
        f'Warna bar mengikuti gradasi perseptual kontinu 0-100%.</div>'
        f'<section class="ed-region-grid" aria-label="Rata-rata akses internet per wilayah pulau">{"".join(cards)}</section>',
        unsafe_allow_html=True,
    )


def render_top_bottom_board(rank_df: pd.DataFrame, nas_val: float):
    if rank_df.empty:
        return
    tema = st.session_state.get("tema", "Terang")
    top_rows = rank_df.head(5)
    bot_rows = rank_df.tail(5).iloc[::-1]

    def _rows_html(df_slice: pd.DataFrame) -> str:
        out = []
        for _, r in df_slice.iterrows():
            rk = int(r["peringkat"])
            prov = html.escape(str(r["provinsi"]))
            val = float(r["persen_internet"])
            pct = max(0.0, min(100.0, val))
            bar_clr = sample_continuous_color(pct, tema)
            out.append(
                f'<div class="ed-board-row">'
                f'<div class="ed-board-meta"><span class="ed-board-rank">#{rk}</span>'
                f'<span class="ed-board-prov">{prov}</span>'
                f'<span class="ed-board-val">{val:.2f}%</span></div>'
                f'<div class="ed-board-bar-track" aria-hidden="true">'
                f'<div class="ed-board-bar-fill" style="width: {pct:.1f}%; background-color: {bar_clr};"></div></div>'
                f"</div>"
            )
        return "".join(out)

    st.markdown(
        f'<section class="ed-board-grid" aria-label="Peringkat 5 provinsi tertinggi dan terendah">'
        f'<div class="ed-board-card">'
        f'<div class="ed-board-head">TOP 5 PROVINSI TERTINGGI</div>'
        f'{_rows_html(top_rows)}'
        f"</div>"
        f'<div class="ed-board-card ed-board-card--accent">'
        f'<div class="ed-board-head">5 PROVINSI TERENDAH (PRIORITAS)</div>'
        f'{_rows_html(bot_rows)}'
        f"</div>"
        f"</section>",
        unsafe_allow_html=True,
    )


def render_empty_state(reason: str, action: str):
    st.info(f"{reason} {action}")


def render_footer_expanders():
    render_section_heading("REF", "DATA, METODOLOGI, DAN TENTANG", anchor_id="bagian-sumber")
    col1, col2 = st.columns(2, gap="large")
    with col1:
        with st.expander("SUMBER DATA DAN ATRIBUSI", expanded=False):
            for idx, src in enumerate(SUMBER_DATA, 1):
                st.markdown(
                    f"{idx}. **{src['nama']}** ({src['penerbit']}, diakses {src['tanggal_akses']}).  \n"
                    f"   {src['url']}"
                )
            st.markdown(
                f"Tanggal akses data BPS: {TANGGAL_AKSES}. "
                "Data diolah kelompok. Tidak menyiratkan dukungan resmi dari BPS."
            )
    with col2:
        with st.expander("CATATAN METODOLOGI DAN KETERBATASAN DATA", expanded=False):
            st.markdown(
                "- **Pemekaran 4 DOB Papua:** Data Internet dan Kemiskinan terpisah baru tersedia pada 2024, "
                "sedangkan IPM sudah terisi sejak 2022. Lonjakan PAPUA pada 2024 merupakan efek pemekaran wilayah, "
                "bukan kemajuan infrastruktur murni.\n"
                "- **Korelasi IPM 2022-2023:** PAPUA dan PAPUA BARAT dikecualikan sementara dari scatter IPM (n=32) "
                "karena cakupan wilayah kedua tabel berbeda pada tahun tersebut.\n"
                "- **Periode Kemiskinan (P0):** Seluruh tahun memakai Semester 1 (Maret) karena data September 2023 kosong di sumber BPS.\n"
                "- **Anomali KEP. RIAU 2022:** Nilai Perdesaan (94,95%) dan Total (82,40%) dipertahankan apa adanya dari sumber BPS dan diberi tanda bintang.\n"
                "- **DKI Jakarta:** Tidak memiliki wilayah perdesaan sehingga kolom Perdesaan dan gap kota-desa bernilai kosong.\n"
                "- **Interpretasi:** Korelasi tidak membuktikan sebab akibat; proporsi jumlah provinsi tidak sama dengan proporsi jumlah penduduk; luas wilayah di peta tidak sebanding dengan jumlah penduduk.\n"
                "- **Prinsip Visualisasi Data & Encoding Warna:**\n"
                "  - *Okabe-Ito Colorblind-Safe*: Biru Kobalt menandai Perkotaan / capaian di atas rata-rata nasional; Vermilion menandai Perdesaan / capaian di bawah rata-rata nasional (prioritas); Kuning hanya digunakan pada elemen antarmuka aktif.\n"
                "  - *Double Encoding Wilayah*: Scatter plot (V5 & V6) memadukan 6 warna kategorikal ramah buta warna dengan 6 bentuk marker berbeda.\n"
                "  - *Baseline Jujur 0%*: Seluruh grafik batang dan tren persentase dimulai dari sumbu 0% untuk menghindari distorsi magnitudo.\n"
                "  - *Skala Peta Perseptual*: Choropleth mendukung skala Sekuensial (0-100%) dan Divergen (selisih terhadap rata-rata nasional dengan titik tengah netral)."
            )

    st.markdown(
        f"""
        <footer id="bagian-tentang" class="ed-footer">
          <div class="ed-footer-left">
            <span class="ed-footer-mark">JEJAK DIGITAL.</span>
            <span>VISUALISASI KESENJANGAN AKSES INTERNET INDONESIA (2019-2024)</span>
          </div>
          <div class="ed-footer-right">
            SUMBER: BPS (SUSENAS), DIAKSES {html.escape(TANGGAL_AKSES.upper())} · PROYEK UAS DATA VISUALISASI UNIVERSITAS JEMBER
          </div>
        </footer>
        """,
        unsafe_allow_html=True,
    )
