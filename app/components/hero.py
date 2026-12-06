import html
import json

import pandas as pd
import streamlit as st


@st.cache_data(show_spinner=False)
def _build_indonesia_map_svg(geojson_dump: str, tema: str) -> str:
    geojson = json.loads(geojson_dump)
    # Proyeksi Equirectangular terpusat ke bagian bawah panel kiri sehingga peta terasa dramatis dan memotong tepi frame.
    lon_min, lon_max = 94.0, 141.5
    lat_min, lat_max = -11.5, 6.8
    svg_w, svg_h = 560.0, 700.0
    map_top = 300.0
    map_h = 330.0

    def _proj(lon: float, lat: float) -> tuple[float, float]:
        x = ((lon - lon_min) / (lon_max - lon_min)) * (svg_w + 35.0) - 18.0
        y = map_top + (1.0 - (lat - lat_min) / (lat_max - lat_min)) * map_h
        return x, y

    shades_light = ["#3A3A36", "#4D4D48", "#2B2B28", "#5E5E58", "#44443F"]
    shades_dark = ["#7C7D74", "#919288", "#686960", "#A5A69C", "#85867C"]
    shades = shades_light if tema == "Terang" else shades_dark
    stroke_clr = "#B5B6AC" if tema == "Terang" else "#1E1E1C"

    paths = []
    for idx, feat in enumerate(geojson.get("features", [])):
        geom = feat.get("geometry", {})
        gtype = geom.get("type")
        polys = geom.get("coordinates", []) if gtype == "MultiPolygon" else [geom.get("coordinates", [])]
        d_parts = []
        for poly in polys:
            for ring in poly:
                if len(ring) < 3:
                    continue
                pts = [_proj(pt[0], pt[1]) for pt in ring[::2]]
                if not pts:
                    continue
                segs = [f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"] + [f"L{x:.1f},{y:.1f}" for x, y in pts[1:]] + ["Z"]
                d_parts.append("".join(segs))
        if d_parts:
            fill = shades[idx % len(shades)]
            paths.append(f'<path d="{" ".join(d_parts)}" fill="{fill}" stroke="{stroke_clr}" stroke-width="0.9"/>')

    top_c = "#84857D" if tema == "Terang" else "#141412"
    mid_c = "#A4A59B" if tema == "Terang" else "#20201D"
    bot_c = "#BEBFB5" if tema == "Terang" else "#282824"

    return (
        f'<svg class="ed-hero-map-svg" viewBox="0 0 {int(svg_w)} {int(svg_h)}" '
        f'preserveAspectRatio="xMidYMid slice" aria-hidden="true">'
        f"<defs>"
        f'<linearGradient id="edMapBg_{tema}" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{top_c}"/>'
        f'<stop offset="48%" stop-color="{mid_c}"/>'
        f'<stop offset="100%" stop-color="{bot_c}"/>'
        f"</linearGradient>"
        f"</defs>"
        f'<rect width="{int(svg_w)}" height="{int(svg_h)}" fill="url(#edMapBg_{tema})"/>'
        f'<g opacity="0.92">{"".join(paths)}</g>'
        f"</svg>"
    )


@st.cache_data(show_spinner=False)
def _build_mini_trend_svg(nas_records: list[dict], tema: str) -> str:
    df = pd.DataFrame(nas_records)
    bg = "#2A2A27" if tema == "Terang" else "#161614"
    fg = "#DEDFD3"
    muted = "#9B9C92"
    accent = "#C4561A" if tema == "Terang" else "#EA7A3C"
    grid_c = "rgba(222,223,211,0.18)"

    w, h = 236, 128
    pad_l, pad_r, pad_t, pad_b = 20, 14, 24, 20

    def _xy(yr: int, val: float) -> tuple[float, float]:
        x = pad_l + ((yr - 2019) / 5.0) * (w - pad_l - pad_r)
        y = pad_t + (1.0 - (val / 100.0)) * (h - pad_t - pad_b)
        return x, y

    grid_lines = []
    for yv in (25, 50, 75):
        _, gy = _xy(2019, float(yv))
        grid_lines.append(f'<line x1="{pad_l}" y1="{gy:.1f}" x2="{w - pad_r}" y2="{gy:.1f}" stroke="{grid_c}" stroke-dasharray="3 3"/>')

    series_cfg = [
        ("Perkotaan", fg, "2.2", ""),
        ("Perkotaan+Perdesaan", muted, "1.6", "4 3"),
        ("Perdesaan", accent, "2.2", ""),
    ]
    lines_svg = []
    for tipe, clr, sw, dash in series_cfg:
        sub = df[df["tipe_daerah"] == tipe].sort_values("tahun")
        pts = [_xy(int(r["tahun"]), float(r["persen_internet"])) for _, r in sub.iterrows()]
        if pts:
            d = " ".join(f"{'M' if i == 0 else 'L'}{px:.1f},{py:.1f}" for i, (px, py) in enumerate(pts))
            dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
            lines_svg.append(f'<path d="{d}" fill="none" stroke="{clr}" stroke-width="{sw}"{dash_attr}/>')
            lx, ly = pts[-1]
            lines_svg.append(f'<circle cx="{lx:.1f}" cy="{ly:.1f}" r="3" fill="{clr}"/>')

    return (
        f'<svg class="ed-inset-svg" viewBox="0 0 {w} {h}" role="img" '
        f'aria-label="Grafik mini tren akses internet nasional 2019 sampai 2024">'
        f'<rect width="{w}" height="{h}" fill="{bg}"/>'
        f'{"".join(grid_lines)}'
        f'{"".join(lines_svg)}'
        f'<text x="{pad_l}" y="14" fill="{fg}" font-size="8.5" font-weight="600" letter-spacing="0.08em">TREN NASIONAL 2019-2024</text>'
        f'<text x="{pad_l}" y="{h - 6}" fill="{muted}" font-size="8">2019</text>'
        f'<text x="{w - pad_r}" y="{h - 6}" fill="{muted}" font-size="8" text-anchor="end">2024</text>'
        f"</svg>"
    )


def _star_o_svg() -> str:
    return (
        '<svg class="ed-star-o" viewBox="0 0 100 100" aria-hidden="true">'
        '<circle cx="50" cy="50" r="46" fill="currentColor"/>'
        '<path d="M50 14 Q52 46 86 50 Q52 54 50 86 Q48 54 14 50 Q48 46 50 14 Z" fill="var(--bone)"/>'
        "</svg>"
    )


def _mouse_scroll_svg() -> str:
    return (
        '<svg class="ed-scroll-ico" viewBox="0 0 24 24" aria-hidden="true">'
        '<rect x="7" y="3" width="10" height="18" rx="5" fill="none" stroke="currentColor" stroke-width="1.6"/>'
        '<line x1="12" y1="7" x2="12" y2="11" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>'
        "</svg>"
    )


def render_editorial_hero(df_nasional: pd.DataFrame, geojson: dict, tema: str, lang: str = "ID"):
    pages_map = st.session_state.get("_pages_map", {})
    map_svg = _build_indonesia_map_svg(json.dumps(geojson), tema)
    mini_svg = _build_mini_trend_svg(df_nasional.to_dict("records"), tema)
    star_o = _star_o_svg()
    scroll_ico = _mouse_scroll_svg()

    if lang == "EN":
        line1_pre, line1_post = "DIGITAL ", "NLINE"
        line2 = "UNEVEN ACCESS"
        cta_txt = "OPEN ANALYSIS"
        dock_txt = "EXPLORE THE DATA"
        stmt_html = (
            '<span class="ed-word">WE DO NOT JUST DISPLAY NUMBERS.</span> '
            '<span class="ed-word ed-gap">WE READ</span> '
            '<span class="ed-word">PROVINCIAL GAPS,</span> '
            '<span class="ed-word ed-gap">URBAN AND RURAL,</span> '
            '<span class="ed-word">AND THEIR LINKS TO</span> '
            '<span class="ed-word ed-gap">HDI AND POVERTY.</span>'
        )
        cap_txt = (
            "INTERACTIVE DASHBOARD BUILT FROM BPS SUSENAS DATA COMPARING INTERNET ACCESS ACROSS "
            "38 PROVINCES, URBAN AND RURAL AREAS, FROM 2019 TO 2024 TO GUIDE TELECOM INFRASTRUCTURE PRIORITIES."
        )
    else:
        line1_pre, line1_post = "AKSES ", "NLINE"
        line2 = "TIDAK MERATA"
        cta_txt = "LIHAT ANALISIS"
        dock_txt = "JELAJAHI DATA"
        stmt_html = (
            '<span class="ed-word">KAMI TIDAK HANYA MENYAJIKAN ANGKA.</span> '
            '<span class="ed-word ed-gap">KAMI MEMBACA</span> '
            '<span class="ed-word">KESENJANGAN ANTAR PROVINSI,</span> '
            '<span class="ed-word ed-gap">KOTA DAN DESA,</span> '
            '<span class="ed-word">SERTA HUBUNGANNYA DENGAN</span> '
            '<span class="ed-word ed-gap">IPM DAN KEMISKINAN.</span>'
        )
        cap_txt = (
            "DASHBOARD INTERAKTIF BERBASIS DATA BPS (SUSENAS) YANG MEMBANDINGKAN AKSES INTERNET 38 PROVINSI, "
            "PERKOTAAN DAN PERDESAAN, PADA 2019 SAMPAI 2024 UNTUK MENDUKUNG PRIORITAS PEMERATAAN TELEKOMUNIKASI."
        )

    with st.container(key="hero_canvas_wrap"):
        hero_html = "".join([
            '<section class="ed-hero" aria-label="Tajuk utama dashboard">',
            f'<div class="ed-hero-left">{map_svg}<div class="ed-hero-braces" aria-hidden="true">{{ &nbsp; }}</div><span class="ed-slash-mark ed-slash-left" aria-hidden="true">\\\\</span></div>',
            f'<div class="ed-hero-right"><div class="ed-hero-year">( 2019-2024 )</div><div class="ed-hero-inset" title="Tren akses internet nasional 2019-2024">{mini_svg}</div><p class="ed-hero-statement">{stmt_html}</p><p class="ed-hero-microcap">{html.escape(cap_txt)}</p><span class="ed-slash-mark ed-slash-r1" aria-hidden="true">\\\\</span></div>',
            f'<div class="ed-hero-headline-layer" aria-label="{html.escape(line1_pre)}O{html.escape(line1_post)} {html.escape(line2)}"><div class="ed-hl-line ed-hl-1"><span>{html.escape(line1_pre)}</span><span class="ed-hl-group"><span class="ed-hl-o">{star_o}</span>{html.escape(line1_post)}</span></div><div class="ed-hl-line ed-hl-2">{html.escape(line2)}</div></div>',
            f'<a href="#bagian-ringkasan" target="_self" class="ed-hero-bottom-tab">{scroll_ico}<span>{html.escape(dock_txt)}</span></a>',
            "</section>",
        ])
        st.markdown(hero_html, unsafe_allow_html=True)

        with st.container(key="hero_cta_slot"):
            if st.button(cta_txt, key="hero_cta_analysis", help="Buka halaman analisis peringkat, kesenjangan kota-desa, dan korelasi."):
                if "analysis" in pages_map:
                    st.switch_page(pages_map["analysis"])
