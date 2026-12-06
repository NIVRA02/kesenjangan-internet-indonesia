import html

import pandas as pd
import streamlit as st


@st.cache_data(show_spinner=False)
def _build_mini_trend_svg(nas_records: list[dict], tema: str) -> str:
    df = pd.DataFrame(nas_records)
    fg = "#F7F4EB"
    urban_c = "#60A5FA"
    muted = "#CBD5E1"
    accent = "#FF6B35" if tema == "Gelap" else "#FF7442"
    grid_c = "rgba(247, 244, 235, 0.16)"

    w, h = 400, 210
    pad_l, pad_r, pad_t, pad_b = 36, 50, 30, 26
    y_min, y_max = 0.0, 100.0

    def _xy(yr: int, val: float) -> tuple[float, float]:
        x = pad_l + ((yr - 2019) / 5.0) * (w - pad_l - pad_r)
        y = pad_t + (1.0 - (val - y_min) / (y_max - y_min)) * (h - pad_t - pad_b)
        return x, y

    grid_lines = []
    for yv in (0, 50, 100):
        _, gy = _xy(2019, float(yv))
        grid_lines.append(
            f'<line x1="{pad_l}" y1="{gy:.1f}" x2="{w - pad_r}" y2="{gy:.1f}" '
            f'stroke="{grid_c}" stroke-dasharray="3 3"/>'
        )
        grid_lines.append(
            f'<text x="{pad_l - 6}" y="{gy + 4:.1f}" fill="{muted}" font-size="10.5" text-anchor="end">{yv}%</text>'
        )

    sub_u = df[df["tipe_daerah"] == "Perkotaan"].sort_values("tahun")
    sub_r = df[df["tipe_daerah"] == "Perdesaan"].sort_values("tahun")
    gap_poly = ""
    if not sub_u.empty and not sub_r.empty:
        pts_u = [_xy(int(r["tahun"]), float(r["persen_internet"])) for _, r in sub_u.iterrows()]
        pts_r = [_xy(int(r["tahun"]), float(r["persen_internet"])) for _, r in sub_r.iterrows()]
        poly_pts = " ".join(f"{px:.1f},{py:.1f}" for px, py in pts_u + list(reversed(pts_r)))
        gap_poly = f'<polygon points="{poly_pts}" fill="rgba(255, 107, 53, 0.16)" />'

    series_cfg = [
        ("Perkotaan", urban_c, "2.6", "", True),
        ("Perkotaan+Perdesaan", muted, "1.8", "4 3", False),
        ("Perdesaan", accent, "2.6", "", True),
    ]
    lines_svg = []
    for tipe, clr, sw, dash, labelled in series_cfg:
        sub = df[df["tipe_daerah"] == tipe].sort_values("tahun")
        pts = [_xy(int(r["tahun"]), float(r["persen_internet"])) for _, r in sub.iterrows()]
        if pts:
            d = " ".join(f"{'M' if i == 0 else 'L'}{px:.1f},{py:.1f}" for i, (px, py) in enumerate(pts))
            dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
            lines_svg.append(
                f'<path class="ed-trend-line" pathLength="100" d="{d}" fill="none" '
                f'stroke="{clr}" stroke-width="{sw}"{dash_attr}/>'
            )
            lx, ly = pts[-1]
            lines_svg.append(f'<circle class="ed-trend-dot" cx="{lx:.1f}" cy="{ly:.1f}" r="4" fill="{clr}"/>')
            if labelled:
                v_first = float(sub.iloc[0]["persen_internet"])
                v_last = float(sub.iloc[-1]["persen_internet"])
                lines_svg.append(
                    f'<text x="{lx + 9:.1f}" y="{ly + 4:.1f}" fill="{clr}" font-size="12" font-weight="700">{v_last:.0f}%</text>'
                )
                fx, fy = pts[0]
                lines_svg.append(
                    f'<text x="{fx:.1f}" y="{fy + (16 if clr == accent else -9):.1f}" fill="{clr}" font-size="11" font-weight="600">{v_first:.0f}%</text>'
                )

    return (
        f'<svg class="ed-inset-svg" viewBox="0 0 {w} {h}" role="img" '
        f'aria-label="Grafik tren akses internet nasional 2019 sampai 2024, sumbu Y penuh 0 sampai 100 persen">'
        f'{"".join(grid_lines)}'
        f'{gap_poly}'
        f'{"".join(lines_svg)}'
        f'<text x="{pad_l}" y="16" fill="{fg}" font-size="12" font-weight="700" letter-spacing="0.04em">AKSES INTERNET NASIONAL, 2019-2024</text>'
        f'<text x="{pad_l}" y="{h - 6}" fill="{muted}" font-size="11">2019</text>'
        f'<text x="{w - pad_r}" y="{h - 6}" fill="{muted}" font-size="11" text-anchor="end">2024</text>'
        f"</svg>"
    )


def render_editorial_hero(df_nasional: pd.DataFrame, tema: str, lang: str = "ID"):
    pages_map = st.session_state.get("_pages_map", {})
    mini_svg = _build_mini_trend_svg(df_nasional.to_dict("records"), tema)

    if lang == "EN":
        kicker = "DATA VISUALIZATION · BPS SUSENAS 2019-2024"
        headline = "Indonesia's Digital Divide"
        body = (
            "Interactive analysis of internet access across 38 provinces, urban vs rural gaps, "
            "and links to HDI and poverty."
        )
        m1_val, m1_lbl = "38", "Provinces"
        m2_val, m2_lbl = "2019-2024", "Annual Series"
        m3_val, m3_lbl = "Urban vs Rural", "Disparity Gap"
        cta_txt = "OPEN RANKING & CORRELATION ANALYSIS"
        legend_html = (
            '<span><i class="ed-leg-dot ed-leg-dot--urban"></i>Urban</span>'
            '<span><i class="ed-leg-dot ed-leg-dot--nat"></i>National</span>'
            '<span><i class="ed-leg-dot ed-leg-dot--rural"></i>Rural</span>'
        )
    else:
        kicker = "VISUALISASI DATA · BPS SUSENAS 2019-2024"
        headline = "Kesenjangan Akses Internet Indonesia"
        body = (
            "Analisis interaktif disparitas akses internet di 38 provinsi, jarak kota terhadap desa, "
            "serta hubungannya dengan IPM dan kemiskinan."
        )
        m1_val, m1_lbl = "38", "Provinsi"
        m2_val, m2_lbl = "2019-2024", "Seri Tahunan"
        m3_val, m3_lbl = "Kota vs Desa", "Jarak Akses"
        cta_txt = "BUKA ANALISIS PERINGKAT & KORELASI"
        legend_html = (
            '<span><i class="ed-leg-dot ed-leg-dot--urban"></i>Perkotaan</span>'
            '<span><i class="ed-leg-dot ed-leg-dot--nat"></i>Nasional</span>'
            '<span><i class="ed-leg-dot ed-leg-dot--rural"></i>Perdesaan</span>'
        )

    with st.container(key="hero_canvas_wrap"):
        hero_html = (
            f'<section class="ed-hero-card" aria-label="Tajuk utama dashboard">'
            f'<div class="ed-hero-copy">'
            f'<div class="ed-hero-kicker">{html.escape(kicker)}</div>'
            f'<h1 class="ed-hero-title">{html.escape(headline)}</h1>'
            f'<p class="ed-hero-body">{html.escape(body)}</p>'
            f'<div class="ed-hero-meta">'
            f'<div class="ed-hero-meta-item"><span class="ed-hero-meta-val">{m1_val}</span><span class="ed-hero-meta-lbl">{m1_lbl}</span></div>'
            f'<div class="ed-hero-meta-item"><span class="ed-hero-meta-val">{m2_val}</span><span class="ed-hero-meta-lbl">{m2_lbl}</span></div>'
            f'<div class="ed-hero-meta-item"><span class="ed-hero-meta-val">{m3_val}</span><span class="ed-hero-meta-lbl">{m3_lbl}</span></div>'
            f'</div>'
            f'</div>'
            f'<div class="ed-hero-visual">'
            f'<div class="ed-hero-trend-wrap ed-hero-trend-wrap--solo">{mini_svg}<div class="ed-hero-legend">{legend_html}</div></div>'
            f'</div>'
            f'</section>'
        )
        st.markdown(hero_html, unsafe_allow_html=True)

        with st.container(key="hero_cta_slot"):
            if st.button(
                cta_txt,
                key="hero_cta_analysis",
                help="Buka halaman analisis peringkat, kesenjangan kota-desa, dan korelasi.",
            ):
                if "analysis" in pages_map:
                    st.switch_page(pages_map["analysis"])
