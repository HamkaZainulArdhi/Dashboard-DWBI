# -*- coding: utf-8 -*-
"""Menu 4 — Modeling & Prediksi: dua model 2026–2027 dari MySQL."""
from __future__ import annotations

import html

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from core import charts, theme, ui
from core.fmt import (fmt_dec, fmt_int, fmt_pct, fmt_rp, fmt_rp_axis,
                      fmt_rp_short, nice_ticks)
from core.loader import (
    DatabaseUnavailable,
    load_actual_monthly,
    load_model_evaluation,
    load_model_feature_importance,
    load_model_metadata,
    load_model_predictions_daily,
    load_model_predictions_monthly,
    load_model_summary,
    stop_model_error,
)

MODEL_COLORS = {
    "LightGBM Poisson": theme.PRIMARY,
    "Ridge (kalender + lag)": theme.PRIMARY,
    "Seasonal naive 7 hari": theme.AMBER,
    "Seasonal naive 12 bulan": theme.AMBER,
    "Prophet": theme.SLATE_LIGHT,
    "ETS/Holt-Winters": theme.TEAL,
}
MODEL_SHORT = {
    "LightGBM Poisson": "LightGBM",
    "Seasonal naive 7 hari": "Naive 7 hari",
    "Ridge (kalender + lag)": "Ridge",
    "Seasonal naive 12 bulan": "Naive 12 bulan",
    "Prophet": "Prophet",
    "ETS/Holt-Winters": "ETS/HW",
}
META_LABELS = [
    ("waktu_training", "Waktu training"),
    ("sumber_data", "Sumber data"),
    ("sumber_kalender", "Kalender sekunder"),
    ("periode_latih", "Periode latih"),
    ("periode_uji_harian", "Uji harian"),
    ("periode_uji_bulanan", "Uji bulanan"),
    ("horizon_prediksi", "Horizon prediksi"),
    ("model_utama_harian", "Model harian"),
    ("model_utama_bulanan", "Model bulanan"),
    ("interval_pendapatan", "Interval pendapatan"),
    ("database_hasil", "Database hasil"),
    ("catatan", "Catatan"),
]
FITUR_LABEL = {
    "total_lintas_jalur_h1": "Total lintas jalur H-1",
    "hari_ke_minggu": "Hari dalam minggu",
    "hari_ke_bulan": "Tanggal dalam bulan",
    "hari_ke_tahun": "Hari ke-tahun",
    "minggu_ke_tahun": "Minggu ke-tahun",
    "bulan": "Bulan",
    "bulan_num": "Bulan (angka)",
    "kuartal": "Kuartal",
    "tahun": "Tahun",
    "akhir_pekan": "Akhir pekan",
    "libur_nasional": "Libur nasional",
    "cuti_bersama": "Cuti bersama",
    "libur": "Hari libur",
    "long_weekend": "Long weekend",
    "jarak_libur": "Jarak ke libur",
    "awal_bulan": "Awal bulan",
    "akhir_bulan": "Akhir bulan",
    "jumlah_hari": "Jumlah hari",
    "jumlah_akhir_pekan": "Jumlah akhir pekan",
    "jumlah_libur_nasional": "Jumlah libur nasional",
    "jumlah_cuti_bersama": "Jumlah cuti bersama",
    "jumlah_libur": "Jumlah hari libur",
    "jumlah_long_weekend": "Hari long weekend",
    "jumlah_hari_kerja": "Jumlah hari kerja",
    "lag12_tersedia": "Penanda lag 12",
}


def _month_label(d: pd.Timestamp) -> str:
    return f"{theme.BULAN_PANJANG[d.month - 1]} {d.year}"


def _rgba(hex_color: str, alpha: float) -> str:
    h = hex_color.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return f"rgba({r}, {g}, {b}, {alpha})"


def _label_fitur(model: str, nama: str) -> str:
    if nama.startswith("lag_"):
        n = nama.split("_", 1)[1]
        return f"Lag {n} {'bulan' if model == 'pendapatan_bulanan' else 'hari'}"
    if nama.startswith("rolling_"):
        n = nama.split("_", 1)[1]
        return f"Rata-rata {n} {'bulan' if model == 'pendapatan_bulanan' else 'hari'}"
    if nama.startswith("bulan_"):
        m = int(nama.split("_", 1)[1])
        return f"Bulan {theme.BULAN_PANJANG[m - 1]}"
    if nama.startswith("jalur_"):
        return "Jalur " + nama.split("_", 1)[1].replace("_", " ")
    return FITUR_LABEL.get(nama, nama)


def _fmt_waktu(s: str) -> tuple[str, str]:
    try:
        dt = pd.Timestamp(s)
        return (f"{dt.day} {theme.BULAN_PANDEK[dt.month - 1]} {dt.year}",
                f"pukul {dt.strftime('%H.%M')} · MySQL model")
    except Exception:
        return s[:16], "waktu lokal"


# ------------------------------------------------------------------ grafik
def _demand_fig(actual: pd.DataFrame, daily: pd.DataFrame) -> go.Figure:
    act = actual[["bulan", "nama_jalur", "rombongan"]].rename(
        columns={"bulan": "bulan_awal", "rombongan": "nilai"}
    )
    pred = (daily.groupby(["bulan_awal", "nama_jalur"], as_index=False)["prediksi_rombongan"]
            .sum().rename(columns={"prediksi_rombongan": "nilai"}))
    fig = go.Figure()
    ymax = 0.0
    all_months = []
    for j in theme.JALUR_ORDER:
        color = theme.JALUR_COLORS.get(j, theme.SLATE)
        a = act[act["nama_jalur"] == j].sort_values("bulan_awal")
        p = pred[pred["nama_jalur"] == j].sort_values("bulan_awal")
        if len(a):
            all_months.extend(a["bulan_awal"])
            ymax = max(ymax, float(a["nilai"].max()))
        if len(p):
            # Sambungkan garis prediksi dari titik aktual terakhir (Des 2025).
            xs = pd.concat([a["bulan_awal"].tail(1), p["bulan_awal"]], ignore_index=True)
            ys = pd.concat([a["nilai"].tail(1), p["nilai"]], ignore_index=True)
            flags = ["aktual"] * min(1, len(a)) + ["prediksi"] * len(p)
            all_months.extend(p["bulan_awal"])
            ymax = max(ymax, float(p["nilai"].max()))
            custom = [
                [_month_label(pd.Timestamp(d)), fmt_int(v), fl]
                for d, v, fl in zip(xs, ys, flags)
            ]
        else:
            xs, ys, custom = [], [], []
        fig.add_trace(go.Scatter(
            x=a["bulan_awal"], y=a["nilai"], mode="lines", name=j,
            line=dict(color=color, width=2.1),
            customdata=[[_month_label(d), fmt_int(v), "aktual"]
                        for d, v in zip(a["bulan_awal"], a["nilai"])],
            hovertemplate="%{customdata[0]} · %{customdata[2]}<br>" +
                          html.escape(j) + ": <b>%{customdata[1]}</b> rombongan<extra></extra>",
        ))
        fig.add_trace(go.Scatter(
            x=xs, y=ys, mode="lines", name=j, showlegend=False,
            line=dict(color=color, width=2.0, dash="dot"),
            customdata=custom,
            hovertemplate="%{customdata[0]} · %{customdata[2]}<br>" +
                          html.escape(j) + ": <b>%{customdata[1]}</b> rombongan<extra></extra>",
        ))
    charts.style_fig(fig, height=330, legend=True, top=34)
    months = pd.Series(pd.to_datetime(pd.Series(all_months)).dropna().unique()).sort_values()
    charts.month_ticks(fig, months)
    ticks = nice_ticks(ymax * 1.12, 4)
    fig.update_yaxes(tickmode="array", tickvals=ticks,
                     ticktext=[fmt_int(v) for v in ticks],
                     range=[0, ticks[-1] if ticks else 1])
    if len(months):
        fig.update_xaxes(range=[months.min() - pd.Timedelta(days=8),
                                months.max() + pd.Timedelta(days=12)])
    return fig


def _annual_demand_fig(ring_d: pd.DataFrame) -> go.Figure:
    piv = ring_d.pivot_table(index="nama_jalur", columns="tahun",
                             values="total", aggfunc="sum").reindex(theme.JALUR_ORDER)
    fig = go.Figure()
    for tahun, color in ((2026, theme.PRIMARY), (2027, theme.STEEL)):
        if tahun not in piv.columns:
            continue
        vals = piv[tahun].fillna(0.0)
        fig.add_trace(go.Bar(
            x=list(piv.index), y=vals.values, name=str(tahun),
            marker=dict(color=color),
            text=[fmt_int(v) for v in vals.values], textposition="outside",
            cliponaxis=False,
            textfont=dict(size=9.5, color=theme.INK_SOFT, family="Inter, sans-serif"),
            customdata=[[fmt_int(v)] for v in vals.values],
            hovertemplate="%{x} · " + str(tahun) +
                          "<br><b>%{customdata[0]}</b> rombongan<extra></extra>",
        ))
    charts.style_fig(fig, height=300, legend=True, top=34)
    fig.update_layout(barmode="group")
    top = float(piv.max().max()) if piv.size else 0.0
    charts.count_ticks(fig, top * 1.24 if top > 0 else 1, axis="y", n=4)
    fig.update_yaxes(range=[0, (top * 1.25) if top > 0 else 1])
    fig.update_xaxes(tickfont=dict(size=10.8, color=theme.INK_SOFT))
    return fig


def _eval_daily_fig(ev: pd.DataFrame) -> go.Figure:
    d = ev[(ev["granularitas"] == "harian") & (ev["metrik"] == "MAE")].copy()
    utama = d.loc[d["peran"] == "utama", "nama_model"].unique().tolist()
    pemb = [m for m in d["nama_model"].unique().tolist() if m not in utama]
    models = utama + pemb
    jalur = [j for j in theme.JALUR_ORDER if j in set(d["nama_jalur"])]
    fig = go.Figure()
    top = 0.0
    for model in models:
        sub = d[d["nama_model"] == model].set_index("nama_jalur").reindex(jalur)
        vals = sub["nilai"].fillna(0.0).to_numpy(dtype=float)
        top = max(top, float(vals.max()) if len(vals) else 0.0)
        short = MODEL_SHORT.get(model, model)
        fig.add_trace(go.Bar(
            x=jalur, y=vals, name=short,
            marker=dict(color=MODEL_COLORS.get(model, theme.SLATE)),
            text=[fmt_dec(v, 2) for v in vals], textposition="outside",
            cliponaxis=False,
            textfont=dict(size=9.0, color=theme.INK_SOFT, family="Inter, sans-serif"),
            customdata=[[fmt_dec(v, 2)] for v in vals],
            hovertemplate=html.escape(model) + " · %{x}<br>MAE <b>%{customdata[0]}</b>"
                          " rombongan/hari<extra></extra>",
        ))
    charts.style_fig(fig, height=305, legend=True, top=38)
    fig.update_layout(barmode="group")
    ticks = nice_ticks(top * 1.24 if top > 0 else 1, 4)
    fig.update_yaxes(tickmode="array", tickvals=ticks,
                     ticktext=[fmt_dec(v, 1).replace(",0", "") for v in ticks],
                     range=[0, ticks[-1] if ticks else 1])
    fig.update_xaxes(tickfont=dict(size=10.8, color=theme.INK_SOFT))
    return fig


def _eval_monthly_fig(ev: pd.DataFrame) -> go.Figure:
    d = ev[(ev["granularitas"] == "bulanan") & (ev["metrik"] == "MAPE")].copy()
    utama = d.loc[d["peran"] == "utama", "nama_model"].unique().tolist()
    pemb = [m for m in d["nama_model"].unique().tolist() if m not in utama]
    models = utama + pemb
    jalur = [j for j in theme.JALUR_ORDER if j in set(d["nama_jalur"])]
    fig = go.Figure()
    top = 0.0
    for model in models:
        sub = d[d["nama_model"] == model].set_index("nama_jalur").reindex(jalur)
        vals = sub["nilai"].fillna(0.0).to_numpy(dtype=float)
        top = max(top, float(vals.max()) if len(vals) else 0.0)
        short = MODEL_SHORT.get(model, model)
        fig.add_trace(go.Bar(
            y=jalur, x=vals, orientation="h", name=short,
            marker=dict(color=MODEL_COLORS.get(model, theme.SLATE)),
            customdata=[[fmt_dec(v, 2) + "%"] for v in vals],
            hovertemplate=html.escape(model) + " · %{y}<br>MAPE <b>%{customdata[0]}</b>"
                          "<extra></extra>",
        ))
    charts.style_fig(fig, height=330, legend=True, x_grid=True, y_grid=False,
                     y_show=False, top=38, right=14)
    fig.update_layout(barmode="group", bargap=0.34, bargroupgap=0.08)
    ticks = nice_ticks(top * 1.08 if top > 0 else 1, 4)
    fig.update_xaxes(tickmode="array", tickvals=ticks,
                     ticktext=[fmt_dec(v, 1) + "%" for v in ticks],
                     range=[0, ticks[-1] if ticks else 1])
    fig.update_yaxes(tickfont=dict(size=10.5, color=theme.INK_SOFT))
    return fig


def _revenue_fig(actual: pd.DataFrame, monthly: pd.DataFrame, pilihan: str) -> go.Figure:
    fig = go.Figure()
    jalur_list = theme.JALUR_ORDER if pilihan == "Semua jalur" else [pilihan]
    ymax = 0.0
    months_all = []
    for j in jalur_list:
        color = theme.JALUR_COLORS.get(j, theme.SLATE)
        a = actual[actual["nama_jalur"] == j].sort_values("bulan")
        m = monthly[monthly["nama_jalur"] == j].sort_values("bulan")
        if len(a):
            months_all.extend(a["bulan"])
            ymax = max(ymax, float(a["pendapatan"].max()))
        if len(m):
            months_all.extend(m["bulan"])
            ymax = max(ymax, float(m["upper_pendapatan"].max()))
        fig.add_trace(go.Scatter(
            x=a["bulan"], y=a["pendapatan"], mode="lines", name=j,
            line=dict(color=color, width=2.1),
            customdata=[[_month_label(d), fmt_rp(v), "aktual"]
                        for d, v in zip(a["bulan"], a["pendapatan"])],
            hovertemplate="%{customdata[0]} · %{customdata[2]}<br>" +
                          html.escape(j) + ": <b>%{customdata[1]}</b><extra></extra>",
        ))
        if pilihan != "Semua jalur" and len(m):
            fig.add_trace(go.Scatter(
                x=m["bulan"], y=m["upper_pendapatan"], mode="lines",
                line=dict(width=0), hoverinfo="skip", showlegend=False,
            ))
            fig.add_trace(go.Scatter(
                x=m["bulan"], y=m["lower_pendapatan"], mode="lines",
                line=dict(width=0), fill="tonexty",
                fillcolor=_rgba(color, 0.15), hoverinfo="skip", showlegend=False,
            ))
        if len(m):
            xs = pd.concat([a["bulan"].tail(1), m["bulan"]], ignore_index=True)
            ys = pd.concat([a["pendapatan"].tail(1), m["prediksi_pendapatan"]], ignore_index=True)
            n_last = min(1, len(a))
            customs = []
            if n_last:
                customs.append([_month_label(pd.Timestamp(a["bulan"].iloc[-1])),
                                fmt_rp(a["pendapatan"].iloc[-1]), "aktual", "", ""])
            for d, p, lo, hi in zip(m["bulan"], m["prediksi_pendapatan"],
                                    m["lower_pendapatan"], m["upper_pendapatan"]):
                customs.append([_month_label(d), fmt_rp(p), "prediksi", fmt_rp(lo), fmt_rp(hi)])
            fig.add_trace(go.Scatter(
                x=xs, y=ys, mode="lines", name=j, showlegend=False,
                line=dict(color=color, width=2.0, dash="dot"),
                customdata=customs,
                hovertemplate="%{customdata[0]} · %{customdata[2]}<br>" +
                              html.escape(j) + ": <b>%{customdata[1]}</b>" +
                              "<br>80%: %{customdata[3]} – %{customdata[4]}<extra></extra>",
            ))
    charts.style_fig(fig, height=340, legend=True, top=34)
    months = pd.Series(pd.to_datetime(pd.Series(months_all)).dropna().unique()).sort_values()
    charts.month_ticks(fig, months)
    ticks = nice_ticks(ymax * 1.08 if ymax > 0 else 1, 4)
    fig.update_yaxes(tickmode="array", tickvals=ticks,
                     ticktext=[fmt_rp_axis(v) for v in ticks],
                     range=[0, ticks[-1] if ticks else 1])
    if len(months):
        fig.update_xaxes(range=[months.min() - pd.Timedelta(days=8),
                                months.max() + pd.Timedelta(days=12)])
    return fig


def _annual_revenue_fig(ring_m: pd.DataFrame) -> go.Figure:
    fig = go.Figure()
    top = 0.0
    for tahun, color in ((2026, theme.PRIMARY), (2027, theme.TEAL)):
        sub = ring_m[ring_m["tahun"] == tahun].set_index("nama_jalur").reindex(theme.JALUR_ORDER)
        if sub["total"].isna().all():
            continue
        total = sub["total"].fillna(0.0)
        lo = sub["batas_bawah"].fillna(0.0)
        hi = sub["batas_atas"].fillna(0.0)
        top = max(top, float(hi.max()) if len(hi) else 0.0)
        fig.add_trace(go.Bar(
            x=list(sub.index), y=total.values, name=str(tahun),
            marker=dict(color=color),
            error_y=dict(type="data", symmetric=False,
                         array=(hi - total).clip(lower=0).values,
                         arrayminus=(total - lo).clip(lower=0).values,
                         color=theme.MUTED, thickness=1.2, width=4),
            customdata=[[fmt_rp(t), fmt_rp(l), fmt_rp(h)]
                        for t, l, h in zip(total, lo, hi)],
            hovertemplate="%{x} · " + str(tahun) +
                          "<br><b>%{customdata[0]}</b><br>80%: %{customdata[1]} – "
                          "%{customdata[2]}<extra></extra>",
        ))
    charts.style_fig(fig, height=330, legend=True, top=38)
    fig.update_layout(barmode="group")
    ticks = nice_ticks(top * 1.12 if top > 0 else 1, 4)
    fig.update_yaxes(tickmode="array", tickvals=ticks,
                     ticktext=[fmt_rp_axis(v) for v in ticks],
                     range=[0, ticks[-1] if ticks else 1])
    fig.update_xaxes(tickfont=dict(size=10.5, color=theme.INK_SOFT))
    return fig


def _fitur_fig(fitur: pd.DataFrame, model: str) -> go.Figure | None:
    d = fitur[fitur["model"] == model].sort_values("urutan").head(12)
    if d.empty:
        return None
    labels = [_label_fitur(model, n) for n in reversed(d["nama_fitur"].tolist())]
    vals = list(reversed(d["importance"].astype(float).tolist()))
    digits = 0 if model == "demand_harian" else 2
    color = theme.PRIMARY if model == "demand_harian" else theme.TEAL
    fig = go.Figure(go.Bar(
        y=labels, x=vals, orientation="h",
        marker=dict(color=color),
        width=0.58,
        text=[fmt_dec(v, digits) for v in vals], textposition="outside",
        cliponaxis=False,
        textfont=dict(size=9.5, color=theme.INK_SOFT, family="Inter, sans-serif"),
        customdata=[[fmt_dec(v, digits)] for v in vals],
        hovertemplate="%{y}<br><b>%{customdata[0]}</b><extra></extra>",
    ))
    charts.style_fig(fig, height=390, x_show=False, y_grid=False, left=2, right=64)
    top = max(vals) if vals else 1.0
    fig.update_xaxes(range=[0, top * 1.35])
    fig.update_yaxes(tickfont=dict(size=10.4, color=theme.INK_SOFT))
    return fig


def _metadata_card(meta: pd.DataFrame) -> None:
    meta_map = dict(zip(meta["kunci"], meta["nilai"]))
    specs = []
    for key, label in META_LABELS:
        if key in meta_map:
            specs.append(
                f'<div><span class="spec-label">{html.escape(label.upper())}</span>'
                f'<span class="spec-value">{html.escape(str(meta_map[key]))}</span></div>'
            )
    st.markdown(
        '<div class="model-row">'
        '<div class="model-main">'
        '<span class="model-kicker"><span class="model-dot"></span>Terlatih · MySQL</span>'
        '<h3>Metadata pelatihan</h3>'
        f'<p>Dibaca dari tabel MODEL_METADATA di database MySQL '
        f'<b>pendakian_gn_slamet_model</b>. Parameter lengkap dan simpangan residual '
        f'tersimpan di tabel yang sama.</p>'
        '</div>'
        f'<div class="model-specs">{"".join(specs)}</div>'
        '</div>',
        unsafe_allow_html=True,
    )


# ------------------------------------------------------------------ halaman
def render() -> None:
    actual = load_actual_monthly()
    try:
        meta = load_model_metadata()
        daily = load_model_predictions_daily()
        monthly = load_model_predictions_monthly()
        ev = load_model_evaluation()
        summary = load_model_summary()
        fitur = load_model_feature_importance()
    except DatabaseUnavailable as exc:
        stop_model_error(exc)

    ui.page_head(
        "Modeling & prediksi 2026–2027",
        "permintaan harian dan pendapatan bulanan per jalur."
        "2026–2027 · 2 Predisksi",
    )

    if daily.empty or monthly.empty or ev.empty or summary.empty:
        ui.card_empty(
            "Database hasil modeling sudah ada, tetapi tabel prediksi masih kosong. "
            "Jalankan modeling/run_modeling.py untuk melatih kedua model."
        )
        return

    meta_map = dict(zip(meta["kunci"], meta["nilai"])) if len(meta) else {}
    ring_d = summary[summary["granularitas"] == "harian"]
    ring_m = summary[summary["granularitas"] == "bulanan"]
    tot_d = ring_d.groupby("tahun")["total"].sum()
    tot_m = ring_m.groupby("tahun")["total"].sum()
    lo_m = ring_m.groupby("tahun")["batas_bawah"].sum()
    hi_m = ring_m.groupby("tahun")["batas_atas"].sum()
    waktu_nilai, waktu_note = _fmt_waktu(str(meta_map.get("waktu_training", "")))

    ui.stat_band([
        {"label": "Model terlatih", "value": "2", "tone": "primary",
         "note": "LightGBM Poisson · Ridge"},
        {"label": "Rombongan 2026", "value": fmt_int(tot_d.get(2026)),
         "note": "prediksi permintaan harian"},
        {"label": "Rombongan 2027", "value": fmt_int(tot_d.get(2027)),
         "note": "prediksi permintaan harian"},
        {"label": "Pendapatan 2026", "value": fmt_rp_short(tot_m.get(2026)), "tone": "primary",
         "note": f"80%: {fmt_rp_short(lo_m.get(2026))} – {fmt_rp_short(hi_m.get(2026))}"},
        {"label": "Pendapatan 2027", "value": fmt_rp_short(tot_m.get(2027)), "tone": "primary",
         "note": f"80%: {fmt_rp_short(lo_m.get(2027))} – {fmt_rp_short(hi_m.get(2027))}"},
        {"label": "Waktu latih", "value": waktu_nilai, "text": True, "note": waktu_note},
    ], cols=6)

    tab_d, tab_m, tab_f = st.tabs([
        "Permintaan harian", "Pendapatan bulanan", "Fitur & metadata",
    ])

    # ---------------------------------------------------------- tab harian
    with tab_d:
        with st.container(border=True):
            ui.chart_head(
                "Prediksi permintaan bulanan per jalur",
                "Total rombongan per bulan: aktual 2024–2025 (garis penuh) dan prediksi "
                "2026–2027 (garis putus-putus), agregasi dari 2.920 prediksi harian.",
            )
            charts.render(_demand_fig(actual, daily))

        c1, c2 = st.columns([1.25, 1], gap="small")
        with c1:
            with st.container(border=True):
                ui.chart_head(
                    "Evaluasi 2025: MAE per jalur",
                    "Latih 2024 lalu prediksi rekursif 2025; makin kecil makin baik.",
                )
                charts.render(_eval_daily_fig(ev))
        with c2:
            with st.container(border=True):
                ui.chart_head(
                    "Prediksi rombongan per jalur",
                    "Total rombongan per tahun menurut jalur, 2026 dan 2027.",
                )
                charts.render(_annual_demand_fig(ring_d))

        evd = ev[(ev["granularitas"] == "harian") & (ev["metrik"] == "MAE")]
        piv = evd.pivot_table(index="nama_jalur", columns="nama_model", values="nilai")
        utama_d = evd.loc[evd["peran"] == "utama", "nama_model"].iloc[0]
        pemb_d = [m for m in piv.columns if m != utama_d]
        wins = int((piv[utama_d] < piv[pemb_d].min(axis=1)).sum()) if pemb_d else 0
        growth = (tot_d.get(2027, 0) / tot_d.get(2026, 1) - 1) * 100 if tot_d.get(2026) else 0.0
        lines = [
            f"<b>{utama_d}</b> unggul MAE di <b>{wins} dari {len(piv)}</b> jalur pada uji 2025; "
            f"pembanding terdekat adalah {html.escape(str(piv[pemb_d].mean().idxmin()))}."
            if pemb_d else f"Model utama: <b>{utama_d}</b>.",
            f"MAE utama terkecil di <b>{piv[utama_d].idxmin()}</b> "
            f"({fmt_dec(piv[utama_d].min(), 2)} rombongan/hari) dan terbesar di "
            f"<b>{piv[utama_d].idxmax()}</b> ({fmt_dec(piv[utama_d].max(), 2)}).",
            f"Total prediksi <b>{fmt_int(tot_d.get(2026))}</b> rombongan (2026) dan "
            f"<b>{fmt_int(tot_d.get(2027))}</b> rombongan (2027), "
            f"perubahan {fmt_pct(growth, 1)}.",
        ]

    # ------------------------------------------------------ tab pendapatan
    with tab_m:
        pilihan = st.pills(
            "Jalur yang disorot (interval 80%)",
            ["Semua jalur"] + theme.JALUR_ORDER,
            default="Semua jalur",
            key="md_jalur",
        ) or "Semua jalur"
        with st.container(border=True):
            sub_band = ("Pita arsir adalah interval ketidakpastian 80% untuk jalur terpilih."
                        if pilihan != "Semua jalur" else
                        "Pilih salah satu jalur untuk menampilkan pita interval 80%.")
            ui.chart_head(
                "Prediksi pendapatan bulanan per jalur",
                "Total nilai tagihan per bulan: aktual 2024–2025 (garis penuh) dan prediksi "
                "2026–2027 (garis putus-putus). " + sub_band,
            )
            charts.render(_revenue_fig(actual, monthly, pilihan))

        c1, c2 = st.columns([1.15, 1], gap="small")
        with c1:
            with st.container(border=True):
                ui.chart_head(
                    "Evaluasi 2025: MAPE per jalur",
                    "Rolling-origin Jan–Des 2025; makin kecil makin baik.",
                )
                charts.render(_eval_monthly_fig(ev))
        with c2:
            with st.container(border=True):
                ui.chart_head(
                    "Pendapatan tahunan per jalur",
                    "Total prediksi 2026–2027 dengan batang galat interval 80%.",
                )
                charts.render(_annual_revenue_fig(ring_m))

        evm = ev[(ev["granularitas"] == "bulanan") & (ev["metrik"] == "MAPE")]
        pivm = evm.pivot_table(index="nama_jalur", columns="nama_model", values="nilai")
        utama_m = evm.loc[evm["peran"] == "utama", "nama_model"].iloc[0]
        pemb_m = [m for m in pivm.columns if m != utama_m]
        wins_m = int((pivm[utama_m] < pivm[pemb_m].min(axis=1)).sum()) if pemb_m else 0
        avg_mape = pivm.mean()
        naive_col = next((m for m in pivm.columns if "naive" in m.lower()), None)
        best_naive = pivm[naive_col] if naive_col else None
        if best_naive is not None:
            better_naive = [j for j in pivm.index if best_naive[j] < pivm.loc[j, utama_m]]
        else:
            better_naive = []
        change = (tot_m.get(2027, 0) / tot_m.get(2026, 1) - 1) * 100 if tot_m.get(2026) else 0.0
        lines_m = [
            f"MAPE rata-rata 4 jalur: <b>{utama_m}</b> {fmt_dec(avg_mape[utama_m], 1)}%, "
            f"{html.escape(str(naive_col or 'naive'))} {fmt_dec(avg_mape[naive_col], 1) if naive_col else '—'}%, "
            f"Prophet {fmt_dec(avg_mape.get('Prophet', float('nan')), 1)}%, "
            f"ETS/HW {fmt_dec(avg_mape.get('ETS/Holt-Winters', float('nan')), 1)}%.",
            f"Ridge unggul MAPE di <b>{wins_m} dari {len(pivm)}</b> jalur; seasonal naive 12 bulan "
            f"lebih rendah di <b>{', '.join(better_naive) if better_naive else 'tidak ada'}</b>."
            if pemb_m else f"Model utama: <b>{utama_m}</b>.",
            f"Pendapatan diprediksi <b>{fmt_rp_short(tot_m.get(2026))}</b> (2026) dan "
            f"<b>{fmt_rp_short(tot_m.get(2027))}</b> (2027), perubahan {fmt_pct(change, 1)}.",
            f"Interval 80%: {fmt_rp_short(lo_m.get(2026))}–{fmt_rp_short(hi_m.get(2026))} (2026) dan "
            f"{fmt_rp_short(lo_m.get(2027))}–{fmt_rp_short(hi_m.get(2027))} (2027).",
        ]
        ui.insight("Ringkasan", lines_m)

    # --------------------------------------------------- tab fitur & metadata
    with tab_f:
        c1, c2 = st.columns([1, 1], gap="small")
        with c1:
            with st.container(border=True):
                ui.chart_head(
                    "Fitur penting — permintaan harian",
                    "12 fitur teratas menurut gain LightGBM (skala gain).",
                )
                fig_d = _fitur_fig(fitur, "demand_harian")
                if fig_d is not None:
                    charts.render(fig_d)
                else:
                    ui.card_empty("Fitur penting model harian belum tersedia.")
        with c2:
            with st.container(border=True):
                ui.chart_head(
                    "Fitur penting — pendapatan bulanan",
                    "12 fitur teratas menurut |koefisien| Ridge pada target juta rupiah.",
                )
                fig_m = _fitur_fig(fitur, "pendapatan_bulanan")
                if fig_m is not None:
                    charts.render(fig_m)
                else:
                    ui.card_empty("Fitur penting model bulanan belum tersedia.")

        if len(meta):
            _metadata_card(meta)

        top_h = fitur[fitur["model"] == "demand_harian"].sort_values("urutan").head(3)
        top_m = fitur[fitur["model"] == "pendapatan_bulanan"].sort_values("urutan").head(3)
        lines_f = [
            "Fitur <b>lag dan rolling</b> mendominasi kedua model, diikuti penanda kalender "
            "(hari libur, akhir pekan, long weekend) dan one-hot jalur.",
            ("Tiga fitur teratas harian: "
             + ", ".join(f"<b>{html.escape(_label_fitur('demand_harian', r.nama_fitur))}</b>"
                         for r in top_h.itertuples()) + ".")
            if len(top_h) else "Fitur penting harian belum tersedia.",
            ("Tiga fitur teratas bulanan: "
             + ", ".join(f"<b>{html.escape(_label_fitur('pendapatan_bulanan', r.nama_fitur))}</b>"
                         for r in top_m.itertuples()) + ".")
            if len(top_m) else "Fitur penting bulanan belum tersedia.",
        ]
        ui.insight("Ringkasan", lines_f)
