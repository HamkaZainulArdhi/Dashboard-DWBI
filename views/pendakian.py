# -*- coding: utf-8 -*-
"""Menu 2 — KPI Pendakian (dataset aktivitas, 57.167 rombongan)."""
from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from core import charts, theme, ui
from core.fmt import (fmt_dec, fmt_int, fmt_pct, fmt_rp, fmt_rp_axis, fmt_rp_short,
                      nice_ticks)
from core.loader import load_activities, load_calendar, load_joined, safe_div

TAHUN_ORDER = [2024, 2025]
JENIS_ORDER = ["tektok", "camping", "trail run", "observasi"]


def tgl_label(ts: pd.Timestamp) -> str:
    return f"{ts.day} {theme.BULAN_PENDEK[ts.month - 1]} {ts.year}"


def _signed_pct(v: float) -> str:
    sign = "+" if v >= 0 else "−"
    return f"{sign}{fmt_dec(abs(v), 1)}%"


# ------------------------------------------------------------------ tab 1
def _monthly_dual_fig(a: pd.DataFrame) -> go.Figure:
    g = a.groupby("bulan_awal").agg(trips=("pendakian_key", "size"),
                                    pendaki=("jumlah_anggota", "sum"))
    rng = pd.date_range(g.index.min(), g.index.max(), freq="MS")
    g = g.reindex(rng, fill_value=0)
    labels = [f"{theme.BULAN_PANJANG[d.month - 1]} {d.year}" for d in g.index]
    fig = go.Figure()
    fig.add_bar(
        x=g.index, y=g["trips"], name="Rombongan",
        marker=dict(color=theme.PRIMARY), width=1000 * 3600 * 24 * 17,
        customdata=[[lab, fmt_int(v)] for lab, v in zip(labels, g["trips"])],
        hovertemplate="%{customdata[0]}<br><b>%{customdata[1]}</b> rombongan<extra></extra>",
    )
    fig.add_scatter(
        x=g.index, y=g["pendaki"], name="Pendaki", mode="lines",
        line=dict(color=theme.TEAL, width=2.2, shape="linear"),
        customdata=[[lab, fmt_int(v)] for lab, v in zip(labels, g["pendaki"])],
        hovertemplate="%{customdata[0]}<br><b>%{customdata[1]}</b> pendaki<extra></extra>",
    )
    charts.style_fig(fig, height=320, legend=True, y_grid=True, top=32)
    charts.month_ticks(fig, g.index)
    charts.count_ticks(fig, float(g["pendaki"].max()) * 1.12, axis="y", n=4)
    fig.update_xaxes(range=[g.index.min() - pd.Timedelta(days=10),
                            g.index.max() + pd.Timedelta(days=14)])
    return fig


def _yoy_fig(a: pd.DataFrame) -> go.Figure | None:
    g = a.groupby("tahun").agg(trips=("pendakian_key", "size"),
                               pendaki=("jumlah_anggota", "sum")).sort_index()
    years = list(g.index)
    if len(years) < 2:
        return None
    periods, gt, gp = [], [], []
    for y in years[1:]:
        prev = g.loc[years[years.index(y) - 1]]
        cur = g.loc[y]
        periods.append(f"{y} vs {years[years.index(y) - 1]}")
        gt.append(safe_div(cur["trips"] - prev["trips"], prev["trips"]) * 100)
        gp.append(safe_div(cur["pendaki"] - prev["pendaki"], prev["pendaki"]) * 100)
    fig = go.Figure()
    for vals, nm, col, pos in ((gt, "Rombongan", theme.PRIMARY, "outside"),
                               (gp, "Pendaki", theme.TEAL, "outside")):
        fig.add_bar(
            x=periods, y=vals, name=nm, marker=dict(color=col), width=0.28,
            text=[_signed_pct(v) for v in vals], textposition="outside",
            textfont=dict(size=10.5, color=theme.INK_SOFT, family="Inter, sans-serif"),
            cliponaxis=False,
            customdata=[[_signed_pct(v)] for v in vals],
            hovertemplate=f"{nm}: <b>%{{customdata[0]}}</b><extra></extra>",
        )
    charts.style_fig(fig, height=320, legend=True, y_grid=True, top=32)
    lo = min(min(gt), min(gp), 0)
    hi = max(max(gt), max(gp), 0)
    pad = max(1.5, (hi - lo) * 0.35)
    fig.update_yaxes(range=[lo - pad * (0.6 if lo < 0 else 0), hi + pad],
                     ticksuffix="%", tickfont=dict(size=11))
    return fig


def _seasonality_fig(a: pd.DataFrame) -> go.Figure:
    counts = a.groupby("bulan").size().reindex(range(1, 13), fill_value=0)
    peak = counts.idxmax()
    colors = [theme.PRIMARY if m == peak else "#B6C7DB" for m in counts.index]
    total = counts.sum()
    fig = go.Figure(
        go.Bar(
            x=theme.BULAN_PENDEK, y=counts.values, marker=dict(color=colors), width=0.62,
            text=[fmt_int(v) for v in counts.values], textposition="outside",
            textfont=dict(size=10, color=theme.INK_SOFT, family="Inter, sans-serif"),
            cliponaxis=False,
            customdata=[[fmt_int(v), fmt_pct(v / total * 100 if total else 0, 1)]
                        for v in counts.values],
            hovertemplate="Bulan %{x}<br><b>%{customdata[0]}</b> rombongan · %{customdata[1]}<extra></extra>",
        )
    )
    charts.style_fig(fig, height=300, y_grid=True)
    charts.count_ticks(fig, float(counts.max()) * 1.2 if total else 1, axis="y", n=4)
    fig.update_yaxes(range=[0, float(counts.max()) * 1.24 if total else 1])
    return fig


def _duration_fig(a: pd.DataFrame) -> go.Figure:
    counts = a["jumlah_hari"].value_counts().sort_index()
    total = counts.sum()
    order = list(counts.sort_values(ascending=True).index)
    vals = counts.reindex(order)
    labels = [f"{fmt_int(v)} · {fmt_pct(v / total * 100 if total else 0, 1)}" for v in vals.values]
    fig = go.Figure(
        go.Bar(
            x=vals.values, y=[f"{int(d)} hari" for d in order], orientation="h",
            marker=dict(color=theme.PRIMARY), width=0.5, text=labels, textposition="outside",
            textfont=dict(size=10.8, color=theme.INK_SOFT, family="Inter, sans-serif"),
            cliponaxis=False,
            customdata=[[fmt_int(v)] for v in vals.values],
            hovertemplate="%{y}<br><b>%{customdata[0]}</b> rombongan<extra></extra>",
        )
    )
    charts.style_fig(fig, height=300, x_show=False, y_grid=False, left=2, right=12)
    fig.update_xaxes(range=[0, float(vals.max()) * 1.42 if len(vals) else 1])
    fig.update_yaxes(tickfont=dict(size=11.2, color=theme.INK_SOFT))
    return fig


def _tab_volume(a: pd.DataFrame) -> None:
    ui.stat_band([
        {"label": "Total pendakian", "value": fmt_int(len(a)), "note": "rombongan/aktivitas"},
        {"label": "Total pendaki", "value": fmt_int(a["jumlah_anggota"].sum()), "note": "jumlah anggota rombongan"},
        {"label": "Rata-rata durasi", "value": f"{fmt_dec(a['jumlah_hari'].mean(), 1)} hari", "note": "rencana jumlah_hari"},
        {"label": "Rata-rata rombongan", "value": f"{fmt_dec(a['jumlah_anggota'].mean(), 1)} orang", "note": "anggota per pendakian"},
    ], cols=4)

    c1, c2 = st.columns([1.55, 1], gap="small")
    with c1:
        with st.container(border=True):
            ui.chart_head("Tren bulanan pendakian & pendaki",
                          "Jumlah rombongan (batang) dan total pendaki (garis) per bulan.")
            charts.render(_monthly_dual_fig(a))
    with c2:
        with st.container(border=True):
            ui.chart_head("Pertumbuhan tahunan (YoY)",
                          "Perubahan jumlah rombongan dan pendaki dibanding tahun sebelumnya.")
            yoy = _yoy_fig(a)
            if yoy is not None:
                charts.render(yoy)
            else:
                ui.card_empty("Pilih minimal dua tahun di filter untuk melihat pertumbuhan tahunan.")

    c1, c2 = st.columns([1.45, 1], gap="small")
    with c1:
        with st.container(border=True):
            ui.chart_head("Musiman sepanjang tahun",
                          "Total rombongan per bulan, gabungan tahun yang dipilih.")
            charts.render(_seasonality_fig(a))
    with c2:
        with st.container(border=True):
            ui.chart_head("Durasi rencana pendakian",
                          "Sebaran rombongan menurut jumlah hari pendakian.")
            charts.render(_duration_fig(a))


# ------------------------------------------------------------------ tab 2
def _revenue_monthly_fig(a: pd.DataFrame) -> go.Figure:
    g = a.groupby("bulan_awal")["total_bayar"].sum()
    rng = pd.date_range(g.index.min(), g.index.max(), freq="MS")
    g = g.reindex(rng, fill_value=0.0)
    labels = [f"{theme.BULAN_PANJANG[d.month - 1]} {d.year}" for d in g.index]
    fig = go.Figure(
        go.Scatter(
            x=g.index, y=g.values, mode="lines",
            line=dict(color=theme.TEAL, width=2.3),
            fill="tozeroy", fillcolor="rgba(42, 157, 143, 0.09)",
            customdata=[[lab, fmt_rp(v)] for lab, v in zip(labels, g.values)],
            hovertemplate="%{customdata[0]}<br><b>%{customdata[1]}</b><extra></extra>",
        )
    )
    charts.style_fig(fig, height=310, y_grid=True)
    charts.month_ticks(fig, g.index)
    ticks = nice_ticks(float(g.max()) * 1.08, 4)
    fig.update_yaxes(tickmode="array", tickvals=ticks, ticktext=[fmt_rp_axis(v) for v in ticks],
                     range=[0, ticks[-1] if ticks else 1])
    fig.update_xaxes(range=[g.index.min() - pd.Timedelta(days=8),
                            g.index.max() + pd.Timedelta(days=12)])
    return fig


def _h_or_v_bar(labels, values, colors, text_labels, hover_texts,
                horizontal=True, height=300, legend_vals=None) -> go.Figure:
    fig = go.Figure(
        go.Bar(
            x=values if horizontal else labels,
            y=labels if horizontal else values,
            orientation="h" if horizontal else "v",
            marker=dict(color=colors),
            width=0.56 if horizontal else 0.6,
            text=text_labels, textposition="outside",
            textfont=dict(size=10.5, color=theme.INK_SOFT, family="Inter, sans-serif"),
            cliponaxis=False,
            customdata=[[h] for h in hover_texts],
            hovertemplate="%{customdata[0]}<extra></extra>",
        )
    )
    if horizontal:
        charts.style_fig(fig, height=height, x_show=False, y_grid=False, left=2, right=12)
        fig.update_xaxes(range=[0, float(np.max(values)) * 1.42 if len(values) else 1])
        fig.update_yaxes(tickfont=dict(size=11.2, color=theme.INK_SOFT))
    else:
        charts.style_fig(fig, height=height, y_grid=True)
        fig.update_xaxes(tickfont=dict(size=10.8))
        charts.count_ticks(fig, float(np.max(values)) * 1.18 if len(values) else 1, axis="y", n=4)
        fig.update_yaxes(range=[0, float(np.max(values)) * 1.22 if len(values) else 1])
    return fig


def _payment_status_fig(a: pd.DataFrame) -> go.Figure:
    g = a.groupby("status_pembayaran")["total_bayar"].agg(["sum", "count"])
    total = g["sum"].sum()
    order = list(g["sum"].sort_values(ascending=True).index)
    vals = g.loc[order, "sum"]
    labels = [f"{fmt_rp_short(v)} · {fmt_pct(v / total * 100 if total else 0, 1)}" for v in vals]
    hovers = [f"{s}: <b>{fmt_rp(vals[s])}</b> · {fmt_int(g.loc[s, 'count'])} transaksi"
              for s in order]
    colors = [theme.PEMBAYARAN_COLORS.get(s, theme.SLATE) for s in order]
    return _h_or_v_bar(order, vals.values, colors, labels, hovers, height=310)


def _metode_fig(a: pd.DataFrame) -> go.Figure:
    g = a.groupby("metode_bayar")["total_bayar"].agg(["sum", "count"])
    total = g["sum"].sum()
    order = list(g["sum"].sort_values(ascending=True).index)
    vals = g.loc[order, "sum"]
    labels = [f"{fmt_rp_short(v)} · {fmt_pct(v / total * 100 if total else 0, 1)}" for v in vals]
    hovers = [f"{s}: <b>{fmt_rp(vals[s])}</b> · {fmt_int(g.loc[s, 'count'])} rombongan"
              for s in order]
    colors = [theme.METODE_COLORS.get(s, theme.SLATE) for s in order]
    return _h_or_v_bar(order, vals.values, colors, labels, hovers, height=280)


def _revenue_jalur_fig(a: pd.DataFrame) -> go.Figure:
    g = a.groupby("nama_jalur")["total_bayar"].agg(["sum", "count"])
    total = g["sum"].sum()
    order = list(g["sum"].sort_values(ascending=True).index)
    vals = g.loc[order, "sum"]
    labels = [f"{fmt_rp_short(v)} · {fmt_pct(v / total * 100 if total else 0, 1)}" for v in vals]
    hovers = [f"{s}: <b>{fmt_rp(vals[s])}</b> · {fmt_int(g.loc[s, 'count'])} rombongan"
              for s in order]
    colors = [theme.JALUR_COLORS.get(s, theme.SLATE) for s in order]
    return _h_or_v_bar(order, vals.values, colors, labels, hovers, height=280)


def _revenue_kategori_fig(a: pd.DataFrame, col: str, color_map: dict, height: int = 265) -> go.Figure:
    g = a.groupby(col)["total_bayar"].agg(["sum", "count"])
    total = g["sum"].sum()
    order = list(g["sum"].sort_values(ascending=True).index)
    vals = g.loc[order, "sum"]
    labels = [f"{fmt_rp_short(v)} · {fmt_pct(v / total * 100 if total else 0, 1)}" for v in vals]
    hovers = [f"{s}: <b>{fmt_rp(vals[s])}</b> · {fmt_int(g.loc[s, 'count'])} rombongan"
              for s in order]
    colors = [color_map.get(s, theme.SLATE) for s in order]
    return _h_or_v_bar(order, vals.values, colors, labels, hovers, height=height)


def _tab_pendapatan(a: pd.DataFrame) -> None:
    rev = float(a["total_bayar"].sum())
    pay = a.groupby("status_pembayaran")["total_bayar"].sum()
    lunas = float(pay.get("Lunas", 0.0))
    belum = float(pay.get("Belum lunas", 0.0))
    kembali = float(pay.get("Dikembalikan", 0.0))
    n_belum = int((a["status_pembayaran"] == "Belum lunas").sum())
    n_kembali = int((a["status_pembayaran"] == "Dikembalikan").sum())
    collection = safe_div(lunas, rev) * 100

    ui.stat_band([
        {"label": "Total pendapatan", "value": fmt_rp_short(rev), "note": "akumulasi total_bayar",
         "tone": "primary"},
        {"label": "Collection rate", "value": fmt_pct(collection, 1), "note": f"Lunas {fmt_rp_short(lunas)}"},
        {"label": "Tunggakan", "value": fmt_rp_short(belum), "note": f"Belum lunas · {fmt_int(n_belum)} rombongan",
         "tone": "amber"},
        {"label": "Dikembalikan", "value": fmt_rp_short(kembali), "note": f"refund · {fmt_int(n_kembali)} rombongan"},
        {"label": "Rata-rata per rombongan", "value": fmt_rp_short(safe_div(rev, len(a))), "note": "nilai tagihan"},
    ], cols=5)

    c1, c2 = st.columns([1.6, 1], gap="small")
    with c1:
        with st.container(border=True):
            ui.chart_head("Pendapatan bulanan",
                          "Total nilai tagihan per bulan (total_bayar) sepanjang periode terpilih.")
            charts.render(_revenue_monthly_fig(a))
    with c2:
        with st.container(border=True):
            ui.chart_head("Status pembayaran",
                          "Porsi nilai tagihan menurut status pembayaran.")
            charts.render(_payment_status_fig(a))

    c1, c2 = st.columns([1, 1], gap="small")
    with c1:
        with st.container(border=True):
            ui.chart_head("Metode pembayaran",
                          "Total pendapatan dan jumlah rombongan per metode.")
            charts.render(_metode_fig(a))
    with c2:
        with st.container(border=True):
            ui.chart_head("Pendapatan per jalur",
                          "Kontribusi pendapatan tiap jalur pendakian.")
            charts.render(_revenue_jalur_fig(a))

    c1, c2 = st.columns([1, 1], gap="small")
    with c1:
        with st.container(border=True):
            ui.chart_head("Pendapatan menurut jenis pendakian",
                          "Total nilai tagihan per jenis kegiatan.")
            charts.render(_revenue_kategori_fig(a, "jenis_pendakian", theme.JENIS_COLORS))
    with c2:
        with st.container(border=True):
            ui.chart_head("Pendapatan menurut tujuan",
                          "Total nilai tagihan per tujuan pendakian.")
            charts.render(_revenue_kategori_fig(a, "tujuan_pendakian", theme.TUJUAN_COLORS))


# ------------------------------------------------------------------ tab 3
def _late_fig(act: pd.DataFrame) -> go.Figure | None:
    if act.empty:
        return None
    d = act["selisih_hari"].dropna()
    if d.empty:
        return None
    cats = ["Lebih awal", "Tepat waktu", "Molor 1 hari", "Molor 2+ hari"]
    values = [int((d < 0).sum()), int((d == 0).sum()), int((d == 1).sum()), int((d >= 2).sum())]
    colors = [theme.SLATE, theme.TEAL_DARK, theme.AMBER, theme.RED]
    total = sum(values)
    labels = [f"{fmt_int(v)} · {fmt_pct(v / total * 100 if total else 0, 1)}" for v in values]
    fig = go.Figure(
        go.Bar(
            x=cats, y=values, marker=dict(color=colors), width=0.56,
            text=labels, textposition="outside",
            textfont=dict(size=10.3, color=theme.INK_SOFT, family="Inter, sans-serif"),
            cliponaxis=False,
            customdata=[[fmt_int(v)] for v in values],
            hovertemplate="%{x}<br><b>%{customdata[0]}</b> rombongan<extra></extra>",
        )
    )
    charts.style_fig(fig, height=275, y_grid=True)
    charts.count_ticks(fig, max(values) * 1.24 if total else 1, axis="y", n=4)
    fig.update_yaxes(range=[0, max(values) * 1.28 if total else 1])
    return fig


def _hour_fig(a: pd.DataFrame) -> go.Figure:
    counts = a["jam_berangkat"].dropna().astype(int).value_counts().sort_index()
    peak = counts.idxmax() if len(counts) else None
    total = counts.sum()
    x = [f"{int(h):02d}.00" for h in counts.index]
    colors = [theme.PRIMARY if h == peak else "#B6C7DB" for h in counts.index]
    labels = [fmt_int(v) for v in counts.values]
    hovers = [f"Berangkat pukul {int(h):02d}.00: <b>{fmt_int(v)}</b> rombongan · "
              f"{fmt_pct(v / total * 100 if total else 0, 1)}" for h, v in counts.items()]
    fig = go.Figure(
        go.Bar(
            x=x, y=counts.values, marker=dict(color=colors), width=0.58,
            text=labels, textposition="outside",
            textfont=dict(size=10, color=theme.INK_SOFT, family="Inter, sans-serif"),
            cliponaxis=False,
            customdata=[[h] for h in hovers],
            hovertemplate="%{customdata[0]}<extra></extra>",
        )
    )
    charts.style_fig(fig, height=260, y_grid=True)
    charts.count_ticks(fig, float(counts.max()) * 1.2 if total else 1, axis="y", n=4)
    fig.update_yaxes(range=[0, float(counts.max()) * 1.24 if total else 1])
    fig.update_xaxes(type="category")
    return fig


def _tab_operasional(a: pd.DataFrame) -> None:
    act = a[a["punya_tanggal_aktual"]].copy()
    n_aktual = len(act)
    n_tanpa_aktual = len(a) - n_aktual
    molor_n = int(act["is_molor"].sum()) if n_aktual else 0
    molor_rate = safe_div(molor_n, n_aktual) * 100 if n_aktual else None
    on_time_n = int((act["selisih_hari"] <= 0).sum()) if n_aktual else 0
    on_time_rate = safe_div(on_time_n, n_aktual) * 100 if n_aktual else None
    avg_molor = act.loc[act["is_molor"], "selisih_hari"].mean() if molor_n else None
    aktual_pct = safe_div(n_aktual, len(a)) * 100

    ui.stat_band([
        {"label": "Rombongan dengan tanggal aktual", "value": fmt_int(n_aktual),
         "note": f"{fmt_pct(aktual_pct, 1)} dari rombongan terfilter", "tone": "primary"},
        {"label": "Tanpa tanggal aktual", "value": fmt_int(n_tanpa_aktual),
         "note": "tidak dihitung dalam analisis molor", "tone": "amber"},
        {"label": "Rombongan molor", "value": fmt_pct(molor_rate, 1) if molor_rate is not None else "—",
         "note": f"dari {fmt_int(n_aktual)} dengan tanggal aktual", "tone": "amber"},
        {"label": "Tepat waktu atau lebih awal", "value": fmt_pct(on_time_rate, 1) if on_time_rate is not None else "—",
         "note": "turun tidak melewati rencana", "tone": "primary"},
        {"label": "Rata-rata molor", "value": f"{fmt_dec(avg_molor, 1)} hari" if avg_molor is not None else "—",
         "note": "hanya rombongan yang molor"},
    ], cols=5)

    c1, c2 = st.columns([1.3, 1], gap="small")
    with c1:
        with st.container(border=True):
            ui.chart_head("Ketepatan waktu turun",
                          "Selisih tanggal turun aktual terhadap rencana pada rombongan yang memiliki tanggal aktual.")
            late = _late_fig(act)
            if late is not None:
                charts.render(late)
            else:
                ui.card_empty("Tidak ada rombongan dengan tanggal turun aktual pada filter ini.")
    with c2:
        with st.container(border=True):
            ui.chart_head("Pola jam keberangkatan",
                          "Jumlah rombongan menurut jam keberangkatan; batang biru tua menandai jam tersibuk.")
            charts.render(_hour_fig(a))


# ------------------------------------------------------------------ tab 4
def _repeat_jalur_fig(j: pd.DataFrame) -> go.Figure | None:
    """Porsi pendaki unik yang ikut lebih dari satu pendakian di jalur yang sama."""
    if j.empty:
        return None
    per = (j.groupby(["nama_jalur", "pendaki_key"], observed=True).size()
           .reset_index(name="kali"))
    g = per.groupby("nama_jalur").agg(
        unik=("pendaki_key", "size"), ulang=("kali", lambda s: int((s > 1).sum()))
    )
    g["pct"] = g["ulang"] / g["unik"].where(g["unik"] > 0) * 100
    if g.empty:
        return None
    order = list(g["pct"].sort_values(ascending=True).index)
    vals = g.loc[order, "pct"]
    colors = [theme.JALUR_COLORS.get(x, theme.SLATE) for x in order]
    labels = [fmt_pct(v, 1) for v in vals]
    hovers = [
        f"{x}: <b>{fmt_pct(vals[x], 1)}</b> pendaki berulang · "
        f"{fmt_int(g.loc[x, 'ulang'])} dari {fmt_int(g.loc[x, 'unik'])} pendaki unik"
        for x in order
    ]
    return _h_or_v_bar(order, vals.values, colors, labels, hovers, height=300)


def _kategori_count_fig(a: pd.DataFrame, col: str, color_map: dict,
                        label_map: dict | None = None, height: int = 285) -> go.Figure:
    counts = a[col].value_counts()
    total = counts.sum()
    order = list(counts.sort_values(ascending=True).index)
    vals = counts.reindex(order)
    labels = [f"{fmt_int(v)} · {fmt_pct(v / total * 100 if total else 0, 1)}" for v in vals.values]
    ylabels = [label_map.get(s, s) if label_map else s for s in order]
    colors = [color_map.get(s, theme.SLATE) for s in order]
    hovers = [f"{s}: <b>{fmt_int(vals[s])}</b> rombongan" for s in order]
    return _h_or_v_bar(ylabels, vals.values, colors, labels, hovers, height=height)


def _ketua_repeat_fig(a: pd.DataFrame) -> go.Figure | None:
    per_ketua = a["nama_ketua"].value_counts()
    if per_ketua.empty:
        return None
    dist = per_ketua.value_counts().sort_index()
    total = dist.sum()
    x = [f"{int(k)}×" for k in dist.index]
    vals = dist.values
    colors = ["#B6C7DB" if int(k) == 1 else theme.PRIMARY for k in dist.index]
    labels = [fmt_int(v) for v in vals]
    hovers = [f"Memimpin {int(k)} pendakian: <b>{fmt_int(v)}</b> ketua · "
              f"{fmt_pct(v / total * 100 if total else 0, 1)}" for k, v in dist.items()]
    fig = go.Figure(
        go.Bar(
            x=x, y=vals, marker=dict(color=colors), width=0.58,
            text=labels, textposition="outside",
            textfont=dict(size=10, color=theme.INK_SOFT, family="Inter, sans-serif"),
            cliponaxis=False,
            customdata=[[h] for h in hovers],
            hovertemplate="%{customdata[0]}<extra></extra>",
        )
    )
    charts.style_fig(fig, height=285, y_grid=True)
    charts.count_ticks(fig, float(vals.max()) * 1.2 if total else 1, axis="y", n=4)
    fig.update_yaxes(range=[0, float(vals.max()) * 1.24 if total else 1])
    fig.update_xaxes(tickfont=dict(size=11))
    return fig


def _tab_jalur_produk(a: pd.DataFrame) -> None:
    j_top = a.groupby("nama_jalur").size().sort_values(ascending=False)
    jenis_top = a["jenis_pendakian"].value_counts()
    tujuan_top = a["tujuan_pendakian"].value_counts()
    per_ketua = a["nama_ketua"].value_counts()
    repeat = int((per_ketua > 1).sum())
    repeat_pct = safe_div(repeat, len(per_ketua)) * 100

    ui.stat_band([
        {"label": "Jalur teramai", "value": j_top.index[0] if len(j_top) else "—", "text": True,
         "note": f"{fmt_int(j_top.iloc[0])} rombongan · {fmt_pct(j_top.iloc[0] / len(a) * 100)}" if len(j_top) else ""},
        {"label": "Jenis terbanyak", "value": jenis_top.index[0] if len(jenis_top) else "—", "text": True,
         "note": f"{fmt_int(jenis_top.iloc[0])} rombongan · {fmt_pct(jenis_top.iloc[0] / len(a) * 100)}" if len(jenis_top) else ""},
        {"label": "Tujuan utama", "value": tujuan_top.index[0] if len(tujuan_top) else "—", "text": True,
         "note": f"{fmt_int(tujuan_top.iloc[0])} rombongan · {fmt_pct(tujuan_top.iloc[0] / len(a) * 100)}" if len(tujuan_top) else ""},
        {"label": "Ketua repeat order", "value": fmt_int(repeat),
         "note": f"{fmt_pct(repeat_pct)} dari {fmt_int(len(per_ketua))} ketua"},
    ], cols=4)

    j_all = load_joined()
    j = j_all[j_all["pendakian_key"].isin(set(a["pendakian_key"]))]
    repeat_fig = _repeat_jalur_fig(j)

    c1, c2 = st.columns([1, 1], gap="small")
    with c1:
        with st.container(border=True):
            ui.chart_head("Pendaki berulang di tiap jalur",
                          "Porsi pendaki unik yang mengikuti lebih dari satu pendakian di jalur yang sama.")
            if repeat_fig is not None:
                charts.render(repeat_fig)
            else:
                ui.card_empty("Tidak ada data pendaki pada filter ini.")
    with c2:
        with st.container(border=True):
            ui.chart_head("Jenis pendakian",
                          "Jumlah dan porsi rombongan menurut jenis kegiatan.")
            charts.render(_kategori_count_fig(a, "jenis_pendakian", theme.JENIS_COLORS))

    c1, c2 = st.columns([1, 1], gap="small")
    with c1:
        with st.container(border=True):
            ui.chart_head("Tujuan pendakian",
                          "Jumlah dan porsi rombongan menurut tujuan.")
            charts.render(_kategori_count_fig(a, "tujuan_pendakian", theme.TUJUAN_COLORS))
    with c2:
        with st.container(border=True):
            ui.chart_head("Berapa kali ketua memimpin",
                          "Sebaran ketua rombongan menurut jumlah pendakian yang pernah dipimpin.")
            fig = _ketua_repeat_fig(a)
            if fig is not None:
                charts.render(fig)
            else:
                ui.card_empty("Tidak ada data ketua pada filter ini.")


# ------------------------------------------------------------------ tab 5
def _calendar_panel(a: pd.DataFrame) -> pd.DataFrame:
    cal = load_calendar()
    tanggal = pd.concat([
        a["tgl_pendaftaran"], a["tgl_berangkat"],
        a["tgl_rencana_turun"], a["tgl_turun_aktual"],
    ])
    mulai = tanggal.min()
    selesai = tanggal.max()
    panel = cal[(cal["tanggal"] >= mulai) & (cal["tanggal"] <= selesai)].copy()
    daily = a.groupby("tgl_berangkat").size().rename("jumlah")
    panel = panel.merge(daily, left_on="tanggal", right_index=True, how="left")
    panel["jumlah"] = panel["jumlah"].fillna(0).astype(int)
    return panel


def _weekday_fig(panel: pd.DataFrame) -> go.Figure:
    g = panel.groupby("nama_hari")["jumlah"].agg(["mean", "sum", "count"]).reindex(theme.HARI_ORDER)
    colors = [theme.PRIMARY if d in ("Sabtu", "Minggu") else "#B6C7DB" for d in theme.HARI_ORDER]
    labels = [fmt_dec(v, 1) for v in g["mean"]]
    hovers = [f"{d}: <b>{fmt_dec(g.loc[d, 'mean'], 1)}</b> rombongan/hari · "
              f"{fmt_int(g.loc[d, 'sum'])} total dari {fmt_int(g.loc[d, 'count'])} hari"
              for d in theme.HARI_ORDER]
    fig = go.Figure(
        go.Bar(
            x=theme.HARI_ORDER, y=g["mean"].values, marker=dict(color=colors), width=0.58,
            text=labels, textposition="outside",
            textfont=dict(size=10.3, color=theme.INK_SOFT, family="Inter, sans-serif"),
            cliponaxis=False,
            customdata=[[h] for h in hovers],
            hovertemplate="%{customdata[0]}<extra></extra>",
        )
    )
    charts.style_fig(fig, height=290, y_grid=True)
    charts.count_ticks(fig, float(g["mean"].max()) * 1.2, axis="y", n=4)
    fig.update_yaxes(range=[0, float(g["mean"].max()) * 1.24])
    return fig


def _kategori_hari_fig(panel: pd.DataFrame) -> go.Figure:
    g = panel.groupby("kategori_hari")["jumlah"].agg(["mean", "sum", "count"])
    g = g.reindex([k for k in theme.KATEGORI_ORDER if k in g.index])
    order = list(g["mean"].sort_values(ascending=True).index)
    vals = g.loc[order, "mean"]
    labels = [fmt_dec(v, 1) for v in vals]
    colors = [theme.KATEGORI_COLORS.get(k, theme.SLATE) for k in order]
    hovers = [f"{k}: <b>{fmt_dec(g.loc[k, 'mean'], 1)}</b> rombongan/hari · "
              f"{fmt_int(g.loc[k, 'sum'])} total dari {fmt_int(g.loc[k, 'count'])} hari"
              for k in order]
    return _h_or_v_bar(order, vals.values, colors, labels, hovers, height=290)


def _heatmap_fig(panel: pd.DataFrame) -> go.Figure:
    """Kalender kontribusi per tahun: baris = hari dalam minggu, kolom = minggu."""
    from plotly.subplots import make_subplots

    years = sorted(int(y) for y in panel["tahun"].unique().tolist())
    n = len(years)
    ref = pd.Timestamp(year=2000, month=1, day=1)  # acuan sumbu tanggal bersama (kabisat)
    fig = make_subplots(rows=n, cols=1, shared_xaxes=True, vertical_spacing=0.105)
    vals = panel["jumlah"].to_numpy(dtype=float)
    cap = max(30.0, float(np.quantile(vals, 0.985))) if len(vals) else 30.0
    colorscale = [[0.0, "#EDF1F6"], [0.08, "#DEE7F1"], [0.3, "#B3C7DD"],
                  [0.58, "#6F97C2"], [0.82, "#2F66A3"], [1.0, "#12335C"]]

    for i, y in enumerate(years):
        sub = panel[panel["tahun"] == y]
        jan1 = pd.Timestamp(year=y, month=1, day=1)
        offset = jan1.weekday()
        days = 366 if jan1.is_leap_year else 365
        n_weeks = int((days - 1 + offset) // 7 + 1)
        z = np.full((7, n_weeks), np.nan)
        custom = np.empty((7, n_weeks), dtype=object)
        for row in sub.itertuples(index=False):
            t = row.tanggal
            z[t.weekday(), (t.dayofyear - 1 + offset) // 7] = float(row.jumlah)
            custom[t.weekday(), (t.dayofyear - 1 + offset) // 7] = [
                tgl_label(t), fmt_int(row.jumlah), row.kategori_hari
            ]
        x = [ref + pd.Timedelta(days=7 * k) for k in range(n_weeks)]
        fig.add_trace(
            go.Heatmap(
                z=z, x=x, y=theme.HARI_ORDER, customdata=custom,
                zmin=0, zmax=cap, xgap=2.5, ygap=2.5, showscale=False,
                colorscale=colorscale, hoverongaps=False,
                hovertemplate="%{customdata[0]}<br><b>%{customdata[1]}</b> rombongan · %{customdata[2]}<extra></extra>",
            ),
            row=i + 1, col=1,
        )
        fig.update_yaxes(
            autorange="reversed", tickmode="array", tickvals=theme.HARI_ORDER,
            ticktext=theme.HARI_ORDER, showgrid=False, fixedrange=True, automargin=True,
            ticks="", tickfont=dict(size=10.5, color=theme.MUTED), row=i + 1, col=1,
        )
        ax = "" if i == 0 else str(i + 1)
        fig.add_annotation(
            x=0, y=1.06, xref=f"x{ax} domain", yref=f"y{ax} domain", text=str(y),
            showarrow=False, xanchor="left", yanchor="bottom",
            font=dict(family="Inter, sans-serif", size=12, color=theme.INK, weight=600),
        )

    ticks = [ref + pd.Timedelta(days=(pd.Timestamp(year=2000, month=m, day=1) - ref).days)
             for m in range(1, 13)]
    fig.update_xaxes(
        type="date", showgrid=False, tickmode="array", tickvals=ticks, ticktext=theme.BULAN_PENDEK,
        range=[ref - pd.Timedelta(days=4), ref + pd.Timedelta(days=7 * 53 + 3)],
        fixedrange=True, ticks="", showline=False, showticklabels=True, automargin=True,
        tickfont=dict(size=10.8, color=theme.MUTED),
    )
    height = int(58 + n * 132)
    fig.update_layout(
        height=height, margin=dict(l=4, r=8, t=26, b=4),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, Segoe UI, sans-serif", size=11.5, color=theme.INK_SOFT),
        hoverlabel=dict(bgcolor="#101828", bordercolor="#101828",
                        font=dict(family="Inter, Segoe UI, sans-serif", size=12, color="#F8FAFC")),
        showlegend=False,
    )
    return fig


def _top_dates_fig(panel: pd.DataFrame) -> go.Figure:
    top = panel.sort_values("jumlah", ascending=False).head(8).copy()
    top["label"] = [tgl_label(t) for t in top["tanggal"]]
    order = list(top.sort_values("jumlah", ascending=True)["label"])
    top = top.set_index("label")
    fig = go.Figure()
    for cat in theme.KATEGORI_ORDER:
        sub = top[top["kategori_hari"] == cat]
        if sub.empty:
            continue
        labels = list(sub.index)
        vals = sub["jumlah"].values
        custom = [[sub.loc[lab, "tanggal"].strftime("%Y-%m-%d"), fmt_int(sub.loc[lab, "jumlah"]),
                   cat, (sub.loc[lab, "nama_libur"] or "—")] for lab in labels]
        fig.add_bar(
            x=vals, y=labels, orientation="h", name=cat, width=0.58,
            marker=dict(color=theme.KATEGORI_COLORS.get(cat, theme.SLATE)),
            text=[fmt_int(v) for v in vals], textposition="outside",
            textfont=dict(size=10.5, color=theme.INK_SOFT, family="Inter, sans-serif"),
            cliponaxis=False, customdata=custom,
            hovertemplate="%{y}<br><b>%{customdata[1]}</b> rombongan · %{customdata[2]}<extra></extra>",
        )
    charts.style_fig(fig, height=330, legend=True, x_show=False, y_grid=False, top=34, left=2, right=14)
    fig.update_xaxes(range=[0, float(top["jumlah"].max()) * 1.36 if len(top) else 1])
    fig.update_yaxes(categoryorder="array", categoryarray=order,
                     tickfont=dict(size=11.1, color=theme.INK_SOFT))
    return fig


def _tab_kalender(a: pd.DataFrame) -> None:
    panel = _calendar_panel(a)
    libur = panel[panel["is_libur"]]
    kerja = panel[panel["kategori_hari"] == "Hari kerja biasa"]
    akhir_pekan = panel[panel["kategori_hari"] == "Akhir pekan"]
    avg_libur = float(libur["jumlah"].mean()) if len(libur) else 0.0
    avg_kerja = float(kerja["jumlah"].mean()) if len(kerja) else 0.0
    avg_weekend = float(akhir_pekan["jumlah"].mean()) if len(akhir_pekan) else 0.0
    lift = safe_div(avg_libur, avg_kerja)
    nol = int((panel["jumlah"] == 0).sum())

    ui.stat_band([
        {"label": "Lift hari libur", "value": f"{fmt_dec(lift, 1)}×", "tone": "primary",
         "note": "rata-rata/hari vs hari kerja biasa"},
        {"label": "Rombongan per hari libur", "value": fmt_dec(avg_libur, 1),
         "note": f"libur nasional + cuti bersama · {fmt_int(len(libur))} hari"},
        {"label": "Akhir pekan", "value": fmt_dec(avg_weekend, 1),
         "note": f"rata-rata/hari · {fmt_int(len(akhir_pekan))} hari"},
        {"label": "Hari kerja biasa", "value": fmt_dec(avg_kerja, 1),
         "note": f"rata-rata/hari · {fmt_int(len(kerja))} hari"},
    ], cols=4)

    c1, c2 = st.columns([1.2, 1], gap="small")
    with c1:
        with st.container(border=True):
            ui.chart_head("Ritme mingguan",
                          "Rata-rata rombongan berangkat per hari menurut hari dalam seminggu.")
            charts.render(_weekday_fig(panel))
    with c2:
        with st.container(border=True):
            ui.chart_head("Jenis hari",
                          "Rata-rata rombongan per hari menurut kategori kalender.")
            charts.render(_kategori_hari_fig(panel))

    with st.container(border=True):
        ui.chart_head("Kalender harian per tahun",
                      "Satu blok per tahun; baris = hari dalam minggu, kolom = minggu. Warna makin gelap = makin banyak rombongan pada tanggal itu.")
        charts.render(_heatmap_fig(panel))

    top = panel.sort_values("jumlah", ascending=False).head(8)
    c1, c2 = st.columns([1.35, 1], gap="small")
    with c1:
        with st.container(border=True):
            ui.chart_head("Tanggal paling ramai",
                          "Delapan tanggal dengan rombongan terbanyak; warna mengikuti kategori hari.")
            charts.render(_top_dates_fig(panel))
    with c2:
        with st.container(border=True):
            ui.chart_head("Catatan kalender", "Angka kunci dari panel harian sesuai filter.")
            if len(top):
                first = top.iloc[0]
                libros_avg = float(panel.loc[panel["kategori_hari"] == "Libur nasional", "jumlah"].mean())
                lw_mask = panel["is_libur"] | panel["nama_hari"].isin(["Sabtu", "Minggu"])
                lw_share = safe_div(panel.loc[lw_mask, "jumlah"].sum(), panel["jumlah"].sum()) * 100
                lines = [
                    f"Tanggal teramai: <b>{tgl_label(first['tanggal'])}</b> "
                    f"({fmt_int(first['jumlah'])} rombongan, {first['kategori_hari'].lower()}).",
                    f"Libur nasional rata-rata <b>{fmt_dec(libros_avg, 1)}</b> rombongan/hari, "
                    f"<b>{fmt_dec(safe_div(libros_avg, avg_kerja), 1)}×</b> hari kerja biasa "
                    f"({fmt_dec(avg_kerja, 1)}).",
                    f"Ada <b>{fmt_int(nol)}</b> tanggal tanpa pendakian. Hari libur dan akhir pekan "
                    f"menyerap <b>{fmt_pct(lw_share, 1)}</b> keberangkatan.",
                ]
                ui.insight("Ringkasan", lines)
            else:
                ui.card_empty("Tidak ada tanggal pada filter ini.")


def render() -> None:
    a_all = load_activities()
    ui.page_head(
        "Aktivitas pendakian",
        "Volume, pendapatan, ketepatan waktu turun, jalur, dan ritme kalender "
    )

    with ui.filter_container():
        c1, c2, c3 = st.columns([0.78, 1.72, 1.36], gap="small")
        with c1:
            tahun = st.pills("Tahun", TAHUN_ORDER, default=TAHUN_ORDER,
                             selection_mode="multi", key="pk_tahun")
        with c2:
            jalur = st.pills("Jalur", theme.JALUR_ORDER, default=theme.JALUR_ORDER,
                             selection_mode="multi", key="pk_jalur")
        with c3:
            jenis = st.pills("Jenis pendakian", JENIS_ORDER, default=JENIS_ORDER,
                             selection_mode="multi", key="pk_jenis")

    a = a_all[
        a_all["tahun"].isin(tahun)
        & a_all["nama_jalur"].isin(jalur)
        & a_all["jenis_pendakian"].isin(jenis)
    ]
    if a.empty:
        ui.empty_filter_state()
        return

    t1, t2, t3, t4, t5 = st.tabs([
        "Volume & tren", "Pendapatan", "Operasional & ketepatan waktu",
        "Jalur & produk", "Kalender & libur",
    ])
    with t1:
        _tab_volume(a)
    with t2:
        _tab_pendapatan(a)
    with t3:
        _tab_operasional(a)
    with t4:
        _tab_jalur_produk(a)
    with t5:
        _tab_kalender(a)
