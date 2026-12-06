import copy

import numpy as np
import pandas as pd
import plotly.graph_objects as go

from src.analysis import (
    dumbbell_data,
    komposisi_status,
    pearson,
    ranking,
    titik_scatter_ipm,
    titik_scatter_miskin,
    tren_nasional,
)
import src.config as _cfg
from src.config import (
    CATATAN_KEPRIAU_2022,
    PROVINCE_ORDER,
    PROVINCE_TO_GEO,
    TAHUN_LIST,
    TANGGAL_AKSES,
    WILAYAH_ORDER,
)

FONT_FAMILY = "'Archivo', system-ui, -apple-system, 'Segoe UI', sans-serif"
SUMBER_RINGKAS = f"SUMBER: BPS (SUSENAS), DIAKSES {TANGGAL_AKSES.upper()}."
PLOTLY_CONFIG = {
    "displayModeBar": "hover",
    "displaylogo": False,
    "modeBarButtonsToRemove": [
        "lasso2d",
        "select2d",
        "autoScale2d",
        "hoverClosestCartesian",
        "hoverCompareCartesian",
        "toggleSpikelines",
    ],
}
_GEOJSON_CW_CACHE: dict[int, dict] = {}


def _signed_area_2d(ring: list) -> float:
    n = len(ring)
    return sum(
        ring[i][0] * ring[(i + 1) % n][1] - ring[(i + 1) % n][0] * ring[i][1]
        for i in range(n)
    ) / 2.0


def _rewind_geojson_cw(geojson: dict) -> dict:
    # File GeoJSON mentah berorientasi CCW (RFC 7946); Plotly d3-geo butuh ring luar CW agar poligon tergambar.
    cache_key = id(geojson)
    if cache_key in _GEOJSON_CW_CACHE:
        return _GEOJSON_CW_CACHE[cache_key]

    rewound = copy.deepcopy(geojson)

    def _fix_poly(poly: list) -> list:
        out = []
        for idx, ring in enumerate(poly):
            area = _signed_area_2d(ring)
            if (idx == 0 and area > 0) or (idx > 0 and area < 0):
                out.append(list(reversed(ring)))
            else:
                out.append(ring)
        return out

    for feat in rewound.get("features", []):
        geom = feat.get("geometry", {})
        gtype = geom.get("type")
        if gtype == "Polygon":
            geom["coordinates"] = _fix_poly(geom["coordinates"])
        elif gtype == "MultiPolygon":
            geom["coordinates"] = [_fix_poly(p) for p in geom["coordinates"]]

    _GEOJSON_CW_CACHE[cache_key] = rewound
    return rewound


def _theme(tema: str) -> dict:
    return _cfg.THEMES.get(tema, _cfg.THEMES["Terang"])


def _base_layout(
    fig: go.Figure,
    t: dict,
    title: str,
    subtitle: str = "",
    height: int = 460,
    footer: str = SUMBER_RINGKAS,
    legend_pos: str = "bottom",
    top_margin: int = 92,
    bottom_margin: int = 112,
    left_margin: int = 58,
    right_margin: int = 24,
    show_footer: bool = True,
    paper_bg: str | None = None,
) -> go.Figure:
    full_title = title.upper()
    if subtitle:
        full_title = (
            f"{title.upper()}<br>"
            f"<span style='font-size:11px;color:{t['text_muted']};font-weight:400'>{subtitle.upper()}</span>"
        )
    # Sisakan 44px paling atas khusus untuk toolbar/modebar hover agar tidak menimpa judul.
    title_y = max(0.84, 1.0 - (44.0 / max(height, 300)))
    eff_bottom = bottom_margin if show_footer else max(62, bottom_margin - 26)
    plot_h = max(120, height - top_margin - eff_bottom)
    bg_use = paper_bg if paper_bg is not None else t["surface"]

    if legend_pos == "top":
        legend_cfg = dict(
            bgcolor="rgba(0,0,0,0)",
            font=dict(color=t["text"], size=10.5),
            orientation="h",
            yanchor="bottom",
            y=1.0 + (28.0 / plot_h),
            xanchor="left",
            x=0.0,
            tracegroupgap=2,
        )
    elif legend_pos == "bottom":
        legend_cfg = dict(
            bgcolor="rgba(0,0,0,0)",
            font=dict(color=t["text"], size=10.5),
            orientation="h",
            yanchor="top",
            y=-(48.0 / plot_h),
            xanchor="left",
            x=0.0,
            tracegroupgap=2,
        )
    else:
        legend_cfg = dict(bgcolor="rgba(0,0,0,0)")

    fig.update_layout(
        title=dict(
            text=full_title,
            x=0.0,
            xanchor="left",
            y=title_y,
            yanchor="top",
            yref="container",
            font=dict(size=14, color=t["ink"], family=FONT_FAMILY),
        ),
        paper_bgcolor=bg_use,
        plot_bgcolor=bg_use,
        font=dict(family=FONT_FAMILY, color=t["text"], size=11),
        hoverlabel=dict(
            bgcolor=t["ink"],
            bordercolor=t["ink"],
            font=dict(color=t["bg"], family=FONT_FAMILY, size=11.5),
        ),
        modebar=dict(bgcolor="rgba(0,0,0,0)", color=t["text_muted"], activecolor=t["ink"]),
        height=height,
        margin=dict(l=left_margin, r=right_margin, t=top_margin, b=eff_bottom),
        legend=legend_cfg,
    )
    if show_footer and footer:
        fig.add_annotation(
            text=footer,
            xref="paper",
            yref="paper",
            x=0.0,
            y=-((eff_bottom - 6.0) / plot_h),
            xanchor="left",
            yanchor="bottom",
            showarrow=False,
            font=dict(size=10, color=t["text_muted"]),
        )
    return fig


def _style_axes(fig: go.Figure, t: dict, x_title: str = "", y_title: str = ""):
    fig.update_xaxes(
        title=dict(text=x_title.upper(), font=dict(size=10.5, color=t["text_muted"])),
        gridcolor=t["grid"],
        griddash="dot",
        linecolor=t["ink"],
        linewidth=1.5,
        mirror=False,
        tickfont=dict(color=t["text_muted"], size=10.5),
        zeroline=False,
    )
    fig.update_yaxes(
        title=dict(text=y_title.upper(), font=dict(size=10.5, color=t["text_muted"])),
        gridcolor=t["grid"],
        griddash="dot",
        linecolor=t["ink"],
        linewidth=1.5,
        mirror=False,
        tickfont=dict(color=t["text_muted"], size=10.5),
        zeroline=False,
    )


def chart_v1_tren_nasional(
    nasional: pd.DataFrame,
    tahun_aktif: int = 2024,
    tema: str = "Terang",
    show_footer: bool = True,
) -> go.Figure:
    t = _theme(tema)
    df = tren_nasional(nasional)
    fig = go.Figure()

    styles = {
        "Perkotaan": {"color": t["pos_color"], "width": 3.0, "dash": "solid", "txt_c": t["pos_text_ui"], "fill": None},
        "Perdesaan": {
            "color": t["accent"],
            "width": 3.0,
            "dash": "solid",
            "txt_c": t["accent_text_ui"],
            "fill": "tonexty",
            "fillcolor": "rgba(213, 94, 0, 0.10)" if tema == "Terang" else "rgba(255, 107, 53, 0.14)",
        },
        "Perkotaan+Perdesaan": {"color": t["series_comp"], "width": 2.2, "dash": "dot", "txt_c": t["text_muted"], "fill": None},
    }

    for tipe, st_cfg in styles.items():
        sub = df[df["tipe_daerah"] == tipe]
        trace_kw = dict(
            x=sub["tahun"],
            y=sub["persen_internet"],
            mode="lines+markers",
            name=tipe,
            line=dict(color=st_cfg["color"], width=st_cfg["width"], dash=st_cfg["dash"]),
            marker=dict(size=7, color=st_cfg["color"], line=dict(color=t["surface"], width=1)),
            hovertemplate=(
                f"<b>{tipe}</b><br>"
                "Tahun: %{x}<br>"
                "Akses internet: %{y:.2f}%<extra></extra>"
            ),
        )
        if st_cfg.get("fill"):
            trace_kw["fill"] = st_cfg["fill"]
            trace_kw["fillcolor"] = st_cfg["fillcolor"]
        fig.add_trace(go.Scatter(**trace_kw))

        if not sub.empty:
            y_first = float(sub.iloc[0]["persen_internet"])
            y_last = float(sub.iloc[-1]["persen_internet"])
            fig.add_annotation(
                x=2018.88,
                y=y_first,
                text=f"{y_first:.1f}%",
                showarrow=False,
                xanchor="right",
                yanchor="middle",
                font=dict(size=10, color=st_cfg["txt_c"], family=FONT_FAMILY),
            )
            fig.add_annotation(
                x=2024.12,
                y=y_last,
                text=f"<b>{y_last:.1f}%</b>",
                showarrow=False,
                xanchor="left",
                yanchor="middle",
                font=dict(size=10.5, color=st_cfg["txt_c"], family=FONT_FAMILY),
            )

    ann_pos = "top left" if int(tahun_aktif) >= 2023 else ("top right" if int(tahun_aktif) <= 2020 else "top")
    fig.add_vline(
        x=tahun_aktif,
        line_width=1.4,
        line_dash="dash",
        line_color=t["border"],
        layer="below",
        annotation_text=f"Terpilih: {tahun_aktif}",
        annotation_position=ann_pos,
        annotation_font=dict(size=10.5, color=t["text_muted"]),
    )

    _base_layout(
        fig,
        t,
        title="Tren Akses Internet Nasional (2019-2024)",
        subtitle="Agregat INDONESIA (Susenas) · area arsir = jarak kota-desa · sumbu Y dari 0%",
        height=495,
        legend_pos="bottom",
        top_margin=108,
        bottom_margin=152,
        left_margin=58,
        right_margin=34,
        show_footer=show_footer,
    )
    _style_axes(fig, t, x_title="Tahun", y_title="Akses internet (persen)")
    fig.update_xaxes(dtick=1, range=[2018.2, 2024.85])
    fig.update_yaxes(range=[0, 100])
    return fig


def chart_v7_komposisi_status(
    df_long: pd.DataFrame,
    tipe: str,
    tahun_aktif: int = 2024,
    tema: str = "Terang",
    show_footer: bool = True,
) -> go.Figure:
    t = _theme(tema)
    comp = komposisi_status(df_long, tipe)
    fig = go.Figure()

    bar_styles = {
        "Di atas rata-rata": {"fill": t["pos_color"], "txt": t["main_bar_text"]},
        "Di bawah rata-rata": {"fill": t["muted_bar"], "txt": t["muted_bar_text"]},
    }

    for status in ["Di atas rata-rata", "Di bawah rata-rata"]:
        sub = comp[comp["status_vs_nasional"] == status]
        opacities = [1.0 if int(y) == int(tahun_aktif) else 0.72 for y in sub["tahun"]]
        line_w = [1.8 if int(y) == int(tahun_aktif) else 0.6 for y in sub["tahun"]]
        st_bar = bar_styles[status]
        fig.add_trace(
            go.Bar(
                x=sub["tahun"],
                y=sub["persen_provinsi"],
                name=status,
                marker=dict(
                    color=st_bar["fill"],
                    opacity=opacities,
                    line=dict(color=t["ink"], width=line_w),
                ),
                text=[f"{p:.0f}%" if p >= 12 else "" for p in sub["persen_provinsi"]],
                textposition="inside",
                textfont=dict(color=st_bar["txt"], size=11),
                customdata=np.stack(
                    [sub["jumlah_provinsi"], sub["n_provinsi"], sub["daftar_provinsi"]],
                    axis=-1,
                ),
                hovertemplate=(
                    f"<b>{status}</b> (Tahun %{{x}})<br>"
                    "Jumlah: %{customdata[0]} dari %{customdata[1]} provinsi (%{y:.1f}%)<br>"
                    "Daftar: %{customdata[2]}<extra></extra>"
                ),
            )
        )

    n_per_year = comp[["tahun", "n_provinsi"]].drop_duplicates()
    for _, row in n_per_year.iterrows():
        fig.add_annotation(
            x=int(row["tahun"]),
            y=103,
            text=f"n={int(row['n_provinsi'])}",
            showarrow=False,
            font=dict(size=10.5, color=t["text_muted"]),
        )

    fig.add_hline(
        y=50,
        line_width=1.2,
        line_dash="dot",
        line_color=t["border"],
        layer="below",
    )
    _base_layout(
        fig,
        t,
        title="Proporsi Provinsi vs Rata-rata Nasional",
        subtitle=f"{tipe} · n=34 (2019-2023), n=38 (2024)",
        height=495,
        legend_pos="bottom",
        top_margin=108,
        bottom_margin=142,
        show_footer=show_footer,
    )
    fig.update_layout(barmode="stack")
    _style_axes(fig, t, x_title="Tahun", y_title="Proporsi provinsi (persen)")
    fig.update_xaxes(dtick=1)
    fig.update_yaxes(range=[0, 112], tickvals=[0, 25, 50, 75, 100])
    return fig


def chart_v2_ranking_provinsi(
    df_filtered: pd.DataFrame,
    nasional_val: float,
    tahun: int,
    tipe: str,
    sorotan: str | None = None,
    tema: str = "Terang",
    show_footer: bool = True,
) -> go.Figure:
    t = _theme(tema)
    sub = ranking(df_filtered, tahun, tipe)
    fig = go.Figure()

    has_anom = bool(sub["flag_anomali_internet"].any())
    y_labels = [
        f"{p} *" if flag else p
        for p, flag in zip(sub["provinsi"], sub["flag_anomali_internet"])
    ]
    has_hl = bool(sorotan and sorotan != "Tidak ada" and sorotan in sub["provinsi"].values)
    colors = [
        t["accent"] if (has_hl and p == sorotan) else (t["pos_color"] if s == "Di atas rata-rata" else t["muted_bar"])
        for p, s in zip(sub["provinsi"], sub["status_vs_nasional"])
    ]
    if has_hl:
        opacities = [1.0 if p == sorotan else 0.45 for p in sub["provinsi"]]
        line_widths = [2.2 if p == sorotan else 0.0 for p in sub["provinsi"]]
        line_colors = [t["ink"] if p == sorotan else "rgba(0,0,0,0)" for p in sub["provinsi"]]
    else:
        opacities = [0.94] * len(sub)
        line_widths = [0.0] * len(sub)
        line_colors = ["rgba(0,0,0,0)"] * len(sub)

    fig.add_trace(
        go.Bar(
            x=sub["persen_internet"],
            y=y_labels,
            orientation="h",
            marker=dict(
                color=colors,
                opacity=opacities,
                line=dict(color=line_colors, width=line_widths),
            ),
            text=[f"{v:.2f}%" for v in sub["persen_internet"]],
            textposition="outside",
            cliponaxis=False,
            textfont=dict(size=10, color=t["text_muted"]),
            customdata=np.stack(
                [
                    sub["peringkat"],
                    sub["wilayah_pulau"],
                    sub["selisih_dari_nasional"],
                    sub["status_vs_nasional"],
                ],
                axis=-1,
            ),
            hovertemplate=(
                "<b>%{y}</b> (Peringkat #%{customdata[0]})<br>"
                "Wilayah: %{customdata[1]}<br>"
                "Akses internet: %{x:.2f}%<br>"
                "Selisih dari nasional: %{customdata[2]:+.2f} poin (%{customdata[3]})<extra></extra>"
            ),
            showlegend=False,
        )
    )

    # Trace legenda semu agar kontras biru vs vermilion-pasir terbaca jelas.
    for lbl, clr in [("Di atas rata-rata nasional", t["pos_color"]), ("Di bawah rata-rata nasional", t["muted_bar"])]:
        fig.add_trace(
            go.Bar(
                x=[None],
                y=[None],
                orientation="h",
                name=lbl,
                marker=dict(color=clr),
            )
        )

    footer = f"{SUMBER_RINGKAS} * {CATATAN_KEPRIAU_2022}" if has_anom else SUMBER_RINGKAS
    height = max(515, len(sub) * 23 + 240)
    top_m = 182
    bot_m = 82
    plot_h = max(120, height - top_m - bot_m)

    if pd.notna(nasional_val):
        fig.add_vline(
            x=float(nasional_val),
            line_width=1.8,
            line_dash="dash",
            line_color=t["neutral"],
            layer="below",
        )
        fig.add_annotation(
            x=float(nasional_val),
            y=1.0 + (6.0 / plot_h),
            xref="x",
            yref="paper",
            text=f"INDONESIA: {nasional_val:.2f}%",
            showarrow=False,
            xanchor="center",
            yanchor="bottom",
            font=dict(size=10.5, color=t["text"]),
        )

    _base_layout(
        fig,
        t,
        title=f"Peringkat Provinsi {tahun} ({tipe})",
        subtitle=f"{len(sub)} provinsi bernilai; sumbu X mulai dari 0%",
        height=height,
        footer=footer,
        legend_pos="top",
        top_margin=top_m,
        bottom_margin=bot_m,
        left_margin=12,
        right_margin=36,
        show_footer=show_footer,
    )
    _style_axes(fig, t, x_title="Akses internet (persen)", y_title="")
    fig.update_xaxes(range=[0, 122])
    fig.update_yaxes(
        autorange="reversed",
        automargin=True,
        tickfont=dict(size=10, color=t["text"]),
    )
    return fig


def chart_v4_dumbbell_kota_desa(
    df_filtered: pd.DataFrame,
    tahun: int,
    sorotan: str | None = None,
    tema: str = "Terang",
    show_footer: bool = True,
) -> go.Figure:
    t = _theme(tema)
    sub = dumbbell_data(df_filtered, tahun)
    fig = go.Figure()

    has_anom = bool(sub["flag_anomali_internet"].any())
    y_labels = [
        f"{p} *" if flag else p
        for p, flag in zip(sub["provinsi"], sub["flag_anomali_internet"])
    ]
    active_hl = bool(sorotan and sorotan != "Tidak ada" and sorotan in sub["provinsi"].values)

    for idx, row in sub.iterrows():
        is_hl = active_hl and row["provinsi"] == sorotan
        seg_color = t["accent"] if is_hl else t["border"]
        seg_width = 2.8 if is_hl else 1.5
        seg_opacity = 1.0 if (not active_hl or is_hl) else 0.35
        fig.add_trace(
            go.Scatter(
                x=[row["perdesaan"], row["perkotaan"]],
                y=[y_labels[idx], y_labels[idx]],
                mode="lines",
                line=dict(color=seg_color, width=seg_width),
                opacity=seg_opacity,
                showlegend=False,
                hoverinfo="skip",
            )
        )

    for col_name, lbl, clr in [
        ("perkotaan", "Perkotaan", t["pos_color"]),
        ("perdesaan", "Perdesaan", t["accent"]),
    ]:
        symbols = ["diamond" if fl else "circle" for fl in sub["flag_anomali_internet"]]
        sizes = [
            12 if (active_hl and p == sorotan) else (10 if fl else 8.5)
            for p, fl in zip(sub["provinsi"], sub["flag_anomali_internet"])
        ]
        opacities = [
            1.0 if (not active_hl or p == sorotan) else 0.35 for p in sub["provinsi"]
        ]
        fig.add_trace(
            go.Scatter(
                x=sub[col_name],
                y=y_labels,
                mode="markers",
                name=lbl,
                marker=dict(
                    color=clr,
                    size=sizes,
                    symbol=symbols,
                    opacity=opacities,
                    line=dict(
                        color=[t["ink"] if (active_hl and p == sorotan) else t["surface"] for p in sub["provinsi"]],
                        width=[2 if (active_hl and p == sorotan) else 0.8 for p in sub["provinsi"]],
                    ),
                ),
                customdata=np.stack(
                    [sub["perkotaan"], sub["perdesaan"], sub["gap_kota_desa"], sub["wilayah_pulau"]],
                    axis=-1,
                ),
                hovertemplate=(
                    f"<b>%{{y}}</b> ({lbl})<br>"
                    "Wilayah: %{customdata[3]}<br>"
                    "Perkotaan: %{customdata[0]:.2f}%<br>"
                    "Perdesaan: %{customdata[1]:.2f}%<br>"
                    "Kesenjangan (Kota - Desa): %{customdata[2]:+.2f} poin<extra></extra>"
                ),
            )
        )

    for idx, row in sub.head(5).iterrows():
        x_right = max(float(row["perkotaan"]), float(row["perdesaan"]))
        fig.add_annotation(
            x=min(104.5, x_right + 2.2),
            y=y_labels[idx],
            text=f"{row['gap_kota_desa']:+.1f}",
            showarrow=False,
            xanchor="left",
            yanchor="middle",
            font=dict(size=9.5, color=t["accent_text_ui"], family=FONT_FAMILY),
        )

    footer = f"{SUMBER_RINGKAS} * {CATATAN_KEPRIAU_2022}" if has_anom else SUMBER_RINGKAS
    height = max(515, len(sub) * 23 + 240)
    _base_layout(
        fig,
        t,
        title=f"Kesenjangan Kota vs Desa ({tahun})",
        subtitle=f"Urut selisih terbesar ({len(sub)} prov.; DKI tanpa desa)",
        height=height,
        footer=footer,
        legend_pos="top",
        top_margin=182,
        bottom_margin=82,
        left_margin=12,
        right_margin=24,
        show_footer=show_footer,
    )
    _style_axes(fig, t, x_title="Akses internet (persen)", y_title="")
    fig.update_xaxes(range=[0, 106])
    fig.update_yaxes(
        autorange="reversed",
        automargin=True,
        tickfont=dict(size=10, color=t["text"]),
    )
    return fig


def _scatter_common(
    sub: pd.DataFrame,
    x_col: str,
    x_label: str,
    title: str,
    extra_subtitle: str,
    sorotan: str | None,
    tema: str,
    footer_extra: str = "",
    show_footer: bool = True,
) -> tuple[go.Figure, dict | None]:
    t = _theme(tema)
    fig = go.Figure()
    stat = pearson(sub[x_col], sub["persen_internet"])
    has_anom = bool(sub["flag_anomali_internet"].any())
    active_hl = bool(sorotan and sorotan != "Tidak ada" and sorotan in sub["provinsi"].values)

    region_styles = t.get("region_styles", {})
    for wilayah in WILAYAH_ORDER:
        grp = sub[sub["wilayah_pulau"] == wilayah]
        if grp.empty:
            continue
        rstyle = region_styles.get(wilayah, {"color": t["ink"], "symbol": "circle"})
        clr = rstyle["color"]
        base_sym = rstyle["symbol"]
        symbols = ["diamond-open" if fl else base_sym for fl in grp["flag_anomali_internet"]]
        sizes = [
            15 if (active_hl and p == sorotan) else (12 if fl else 9.5)
            for p, fl in zip(grp["provinsi"], grp["flag_anomali_internet"])
        ]
        opacities = [
            1.0 if (not active_hl or p == sorotan) else 0.32 for p in grp["provinsi"]
        ]
        texts = [
            p if (active_hl and p == sorotan) else ("KEP. RIAU *" if fl else "")
            for p, fl in zip(grp["provinsi"], grp["flag_anomali_internet"])
        ]
        fig.add_trace(
            go.Scatter(
                x=grp[x_col],
                y=grp["persen_internet"],
                mode="markers+text",
                name=wilayah,
                text=texts,
                textposition="top center",
                textfont=dict(size=10, color=t["text"]),
                marker=dict(
                    color=[t["accent"] if (active_hl and p == sorotan) else clr for p in grp["provinsi"]],
                    size=sizes,
                    symbol=symbols,
                    opacity=opacities,
                    line=dict(
                        color=[t["ink"] if (active_hl and p == sorotan) else t["surface"] for p in grp["provinsi"]],
                        width=[2.0 if (active_hl and p == sorotan) else 0.9 for p in grp["provinsi"]],
                    ),
                ),
                customdata=np.stack([grp["provinsi"], grp["wilayah_pulau"]], axis=-1),
                hovertemplate=(
                    "<b>%{customdata[0]}</b> (%{customdata[1]})<br>"
                    f"{x_label}: %{{x:.2f}}<br>"
                    "Akses internet: %{y:.2f}%<extra></extra>"
                ),
            )
        )

    if not sub.empty:
        mean_x = float(sub[x_col].mean())
        mean_y = float(sub["persen_internet"].mean())
        fig.add_vline(
            x=mean_x,
            line_width=1.1,
            line_dash="dot",
            line_color=t["border"],
            layer="below",
            annotation_text=f"Rata-rata X: {mean_x:.1f}",
            annotation_position="top left",
            annotation_font=dict(size=9.5, color=t["text_muted"]),
        )
        fig.add_hline(
            y=mean_y,
            line_width=1.1,
            line_dash="dot",
            line_color=t["border"],
            layer="below",
            annotation_text=f"Rata-rata Y: {mean_y:.1f}%",
            annotation_position="bottom right",
            annotation_font=dict(size=9.5, color=t["text_muted"]),
        )

    if stat is not None:
        xs = np.linspace(float(sub[x_col].min()), float(sub[x_col].max()), 50)
        ys = stat["slope"] * xs + stat["intercept"]
        fig.add_trace(
            go.Scatter(
                x=xs,
                y=ys,
                mode="lines",
                name="Garis tren OLS",
                line=dict(color=t["accent"], width=2.0, dash="dash"),
                hoverinfo="skip",
            )
        )
        p_txt = "< 0,001" if stat["p"] < 0.001 else f"= {stat['p']:.3f}"
        stat_str = f"r = {stat['r']:.3f}, p {p_txt}, n = {stat['n']} · Korelasi bukan sebab akibat."
    else:
        stat_str = f"Data tidak cukup (n = {len(sub)}) · Korelasi bukan sebab akibat."

    subtitle = f"{stat_str} {extra_subtitle}".strip()
    if footer_extra:
        parts = [footer_extra]
    else:
        parts = [SUMBER_RINGKAS]
    if has_anom:
        parts.append(f"* {CATATAN_KEPRIAU_2022}")
    footer = " ".join(parts)

    _base_layout(
        fig,
        t,
        title=title,
        subtitle=subtitle,
        height=630,
        footer=footer,
        legend_pos="bottom",
        top_margin=112,
        bottom_margin=242,
        left_margin=58,
        right_margin=20,
        show_footer=show_footer,
    )
    _style_axes(fig, t, x_title=x_label, y_title="Akses internet (persen)")
    return fig, stat


def chart_v5_scatter_ipm(
    df_filtered: pd.DataFrame,
    tahun: int,
    tipe: str,
    sorotan: str | None = None,
    tema: str = "Terang",
    show_footer: bool = True,
) -> tuple[go.Figure, dict | None]:
    sub = titik_scatter_ipm(df_filtered, tahun, tipe)
    extra = "(Papua & Papua Barat dikecualikan 2022-2023)" if tahun in (2022, 2023) else ""
    return _scatter_common(
        sub=sub,
        x_col="ipm",
        x_label="IPM (indeks)",
        title=f"IPM vs Akses Internet ({tahun})",
        extra_subtitle=extra,
        sorotan=sorotan,
        tema=tema,
        show_footer=show_footer,
    )


def chart_v6_scatter_miskin(
    df_filtered: pd.DataFrame,
    tahun: int,
    tipe: str,
    sorotan: str | None = None,
    tema: str = "Terang",
    show_footer: bool = True,
) -> tuple[go.Figure, dict | None]:
    sub = titik_scatter_miskin(df_filtered, tahun, tipe)
    return _scatter_common(
        sub=sub,
        x_col="persen_miskin",
        x_label="Penduduk miskin P0 Maret (persen)",
        title=f"Kemiskinan P0 Maret vs Internet ({tahun})",
        extra_subtitle="",
        sorotan=sorotan,
        tema=tema,
        footer_extra=f"SUMBER: BPS (SUSENAS & P0 MARET), DIAKSES {TANGGAL_AKSES.upper()}.",
        show_footer=show_footer,
    )


def chart_v8_distribusi(
    df_filtered: pd.DataFrame,
    tipe: str,
    tahun_aktif: int = 2024,
    tema: str = "Terang",
    show_footer: bool = True,
) -> go.Figure:
    t = _theme(tema)
    sub = df_filtered[(df_filtered["tipe_daerah"] == tipe) & df_filtered["persen_internet"].notna()].copy()
    fig = go.Figure()

    med_x, med_y = [], []
    for thn in TAHUN_LIST:
        grp = sub[sub["tahun"] == thn]
        if grp.empty:
            continue
        is_act = int(thn) == int(tahun_aktif)
        clr = t["accent"] if is_act else t["pos_color"]
        med_x.append(str(thn))
        med_y.append(float(grp["persen_internet"].median()))
        fig.add_trace(
            go.Box(
                x=[str(thn)] * len(grp),
                y=grp["persen_internet"],
                name=str(thn),
                boxpoints="all",
                jitter=0.28,
                pointpos=-1.55,
                marker=dict(color=clr, size=6 if is_act else 4.8, opacity=0.92 if is_act else 0.58),
                line=dict(color=clr, width=2.2 if is_act else 1.4),
                fillcolor="rgba(213, 94, 0, 0.16)" if (is_act and tema == "Terang") else (
                    "rgba(255, 107, 53, 0.20)" if is_act else (
                        "rgba(0, 90, 181, 0.10)" if tema == "Terang" else "rgba(86, 180, 233, 0.12)"
                    )
                ),
                text=grp["provinsi"],
                hovertemplate="<b>%{text}</b> (Tahun %{x})<br>Akses internet: %{y:.2f}%<extra></extra>",
                showlegend=False,
            )
        )

    if med_x:
        fig.add_trace(
            go.Scatter(
                x=med_x,
                y=med_y,
                mode="lines+markers",
                name="Median provinsi",
                line=dict(color=t["ink"], width=2.0, dash="dash"),
                marker=dict(size=7, color=t["ink"], symbol="diamond"),
                hovertemplate="<b>Median %{x}</b>: %{y:.2f}%<extra></extra>",
            )
        )

    sub_2024 = sub[sub["tahun"] == 2024]
    if not sub_2024.empty:
        min_row = sub_2024.loc[sub_2024["persen_internet"].idxmin()]
        if float(min_row["persen_internet"]) < 25.0:
            fig.add_annotation(
                x="2024",
                y=float(min_row["persen_internet"]),
                text=f"{min_row['provinsi']}: {float(min_row['persen_internet']):.2f}%",
                showarrow=True,
                arrowhead=2,
                ax=-45,
                ay=-18,
                font=dict(size=9.5, color=t["accent_text_ui"]),
                arrowcolor=t["accent"],
            )

    _base_layout(
        fig,
        t,
        title=f"Distribusi Akses Internet antar Provinsi 2019-2024 ({tipe})",
        subtitle="Boxplot, sebaran titik provinsi, dan garis median; outlier ekstrem dipertahankan",
        height=445,
        legend_pos="top",
        top_margin=124,
        bottom_margin=82,
        show_footer=show_footer,
    )
    _style_axes(fig, t, x_title="Tahun", y_title="Akses internet (persen)")
    fig.update_yaxes(range=[0, 102])
    return fig


def chart_v3_choropleth(
    df_full: pd.DataFrame,
    geojson: dict,
    tahun: int,
    tipe: str,
    wilayah_aktif: list[str],
    provinsi_terpilih: str | None = None,
    sorotan: str | None = None,
    tema: str = "Terang",
    show_footer: bool = True,
    scale_mode: str = "Sekuensial (0-100%)",
) -> go.Figure:
    t = _theme(tema)
    gj_cw = _rewind_geojson_cw(geojson)
    sub_all = df_full[(df_full["tahun"] == tahun) & (df_full["tipe_daerah"] == tipe)].copy()
    rank_df = ranking(df_full, tahun, tipe)[["provinsi", "peringkat"]]
    sub_all = sub_all.merge(rank_df, on="provinsi", how="left")

    all_geo = [PROVINCE_TO_GEO[p] for p in PROVINCE_ORDER]
    fig = go.Figure()

    # Trace dasar abu netral agar provinsi tanpa data atau di luar filter wilayah tidak tampil sebagai 0.
    fig.add_trace(
        go.Choropleth(
            geojson=gj_cw,
            locations=all_geo,
            z=[0] * len(all_geo),
            featureidkey="properties.PROVINSI",
            colorscale=[[0, t["no_data"]], [1, t["no_data"]]],
            showscale=False,
            marker=dict(line=dict(color=t["border"], width=0.6)),
            hovertemplate="<b>%{location}</b><br>Tidak ada data atau di luar filter wilayah<extra></extra>",
            name="Tanpa data",
        )
    )

    valid = sub_all[
        sub_all["persen_internet"].notna() & sub_all["wilayah_pulau"].isin(wilayah_aktif)
    ].copy()

    if not valid.empty:
        ipm_str = valid["ipm"].apply(lambda v: f"{v:.2f}" if pd.notna(v) else "Tidak ada data")
        msk_str = valid["persen_miskin"].apply(lambda v: f"{v:.2f}%" if pd.notna(v) else "Tidak ada data")
        rank_str = valid["peringkat"].apply(lambda v: f"#{int(v)}" if pd.notna(v) else "-")
        note_str = valid["flag_anomali_internet"].apply(
            lambda fl: "<br>Catatan: Anomali sumber BPS 2022" if fl else ""
        )
        custom = np.stack(
            [
                valid["provinsi"],
                rank_str,
                valid["selisih_dari_nasional"],
                ipm_str,
                msk_str,
                note_str,
                valid["persen_internet"],
            ],
            axis=-1,
        )
        is_diverging = scale_mode.startswith("Divergen")
        if is_diverging:
            z_vals = valid["selisih_dari_nasional"]
            max_abs = float(valid["selisih_dari_nasional"].abs().max()) if valid["selisih_dari_nasional"].notna().any() else 25.0
            bound = max(25.0, float(np.ceil(max_abs / 5.0) * 5.0))
            zmin_v, zmax_v, zmid_v = -bound, bound, 0.0
            cscale = t["map_scale_diverging"]
            cb_title = "SELISIH DARI NASIONAL (POIN)"
            sub_txt = f"{tipe} · skala divergen (merah = di bawah nasional, biru = di atas); abu = kosong"
        else:
            z_vals = valid["persen_internet"]
            zmin_v, zmax_v, zmid_v = 0.0, 100.0, None
            cscale = t["map_scale"]
            cb_title = "AKSES INTERNET (%)"
            sub_txt = f"{tipe} · skala sekuensial biru 0-100%; abu = kosong / terfilter"

        chor_kw = dict(
            geojson=gj_cw,
            locations=valid["provinsi_geo"],
            z=z_vals,
            featureidkey="properties.PROVINSI",
            colorscale=cscale,
            zmin=zmin_v,
            zmax=zmax_v,
            colorbar=dict(
                title=dict(
                    text=cb_title,
                    side="top",
                    font=dict(color=t["text_muted"], size=10.5),
                ),
                orientation="h",
                x=0.5,
                xanchor="center",
                y=-0.04,
                yanchor="top",
                tickfont=dict(color=t["text_muted"], size=10.5),
                thickness=11,
                len=0.72,
                bgcolor="rgba(0,0,0,0)",
            ),
            marker=dict(line=dict(color=t["border"], width=0.7)),
            customdata=custom,
            hovertemplate=(
                "<b>%{customdata[0]}</b> (Peringkat %{customdata[1]})<br>"
                "Akses internet: %{customdata[6]:.2f}%<br>"
                "Selisih dari nasional: %{customdata[2]:+.2f} poin<br>"
                "IPM: %{customdata[3]} | Kemiskinan P0 Maret: %{customdata[4]}"
                "%{customdata[5]}<extra></extra>"
            ),
            name="Akses internet",
        )
        if zmid_v is not None:
            chor_kw["zmid"] = zmid_v
        fig.add_trace(go.Choropleth(**chor_kw))
    else:
        sub_txt = f"{tipe} · skala sekuensial biru 0-100%; abu = kosong / terfilter"

    focus_provs = []
    if provinsi_terpilih and provinsi_terpilih in PROVINCE_TO_GEO:
        focus_provs.append(PROVINCE_TO_GEO[provinsi_terpilih])
    if sorotan and sorotan != "Tidak ada" and sorotan in PROVINCE_TO_GEO:
        g = PROVINCE_TO_GEO[sorotan]
        if g not in focus_provs:
            focus_provs.append(g)

    if focus_provs:
        fig.add_trace(
            go.Choropleth(
                geojson=gj_cw,
                locations=focus_provs,
                z=[1] * len(focus_provs),
                featureidkey="properties.PROVINSI",
                colorscale=[[0, "rgba(0,0,0,0)"], [1, "rgba(0,0,0,0)"]],
                showscale=False,
                marker=dict(line=dict(color=t["accent"], width=2.8)),
                hoverinfo="skip",
                name="Terpilih",
            )
        )

    has_anom = bool(valid["flag_anomali_internet"].any()) if not valid.empty else False
    footer = (
        f"Sumber: BPS (Susenas, diakses {TANGGAL_AKSES}); Peta: denyherianto (CC BY 4.0). * {CATATAN_KEPRIAU_2022}"
        if has_anom
        else f"Sumber: BPS (Susenas, diakses {TANGGAL_AKSES}); Peta: denyherianto (CC BY 4.0)."
    )
    _base_layout(
        fig,
        t,
        title=f"Sebaran Akses Internet 38 Provinsi ({tahun})",
        subtitle=sub_txt,
        height=470,
        footer=footer,
        legend_pos="none",
        top_margin=96,
        bottom_margin=96,
        left_margin=4,
        right_margin=4,
        show_footer=show_footer,
        paper_bg=t["surface"],
    )
    fig.update_geos(
        projection_type="mercator",
        lonaxis=dict(range=[94.0, 142.6]),
        lataxis=dict(range=[-11.8, 6.8]),
        visible=False,
        bgcolor=t["surface"],
    )
    return fig


def chart_detail_provinsi(
    df_full: pd.DataFrame,
    nasional: pd.DataFrame,
    provinsi: str,
    tema: str = "Terang",
    show_footer: bool = True,
) -> go.Figure:
    t = _theme(tema)
    sub = df_full[df_full["provinsi"] == provinsi].sort_values("tahun")
    nas_tot = nasional[nasional["tipe_daerah"] == "Perkotaan+Perdesaan"].sort_values("tahun")
    fig = go.Figure()

    styles = {
        "Perkotaan": {"label": "Perkotaan", "color": t["pos_color"], "width": 2.6, "dash": "solid"},
        "Perdesaan": {"label": "Perdesaan", "color": t["accent"], "width": 2.6, "dash": "solid"},
        "Perkotaan+Perdesaan": {"label": "Total", "color": t["ink"], "width": 2.4, "dash": "solid"},
    }
    for tipe, st in styles.items():
        grp = sub[sub["tipe_daerah"] == tipe]
        fig.add_trace(
            go.Scatter(
                x=grp["tahun"],
                y=grp["persen_internet"],
                mode="lines+markers",
                name=st["label"],
                connectgaps=False,
                line=dict(color=st["color"], width=st["width"], dash=st["dash"]),
                marker=dict(size=6.5, color=st["color"]),
                hovertemplate=f"<b>{provinsi} ({tipe})</b><br>Tahun: %{{x}}<br>Akses internet: %{{y:.2f}}%<extra></extra>",
            )
        )

    fig.add_trace(
        go.Scatter(
            x=nas_tot["tahun"],
            y=nas_tot["persen_internet"],
            mode="lines",
            name="INDONESIA",
            line=dict(color=t["neutral"], width=1.6, dash="dash"),
            hovertemplate="<b>INDONESIA (Total)</b><br>Tahun: %{x}<br>Akses internet: %{y:.2f}%<extra></extra>",
        )
    )

    _base_layout(
        fig,
        t,
        title=f"Tren {provinsi} (2019-2024)",
        subtitle="Nilai kosong terputus; garis putus = nasional",
        height=475,
        legend_pos="bottom",
        top_margin=108,
        bottom_margin=178,
        left_margin=52,
        right_margin=16,
        show_footer=show_footer,
    )
    _style_axes(fig, t, x_title="Tahun", y_title="Akses internet (%)")
    fig.update_xaxes(dtick=1)
    fig.update_yaxes(range=[0, 102])
    return fig
