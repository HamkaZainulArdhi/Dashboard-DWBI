# -*- coding: utf-8 -*-
"""Menu 1 — Ringkasan lintas dua dataset (aktivitas × identitas pendaki)."""
from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from core import charts, theme, ui
from core.fmt import fmt_int, fmt_pct, fmt_rp_short
from core.loader import load_activities, load_joined, safe_div

TAHUN_ORDER = [2024, 2025]


def _monthly_series(a: pd.DataFrame) -> pd.DataFrame:
    s = a.groupby("bulan_awal").size()
    rng = pd.date_range(s.index.min(), s.index.max(), freq="MS")
    s = s.reindex(rng, fill_value=0)
    return pd.DataFrame({"bulan": s.index, "nilai": s.values})


def _monthly_fig(monthly: pd.DataFrame) -> go.Figure:
    labels = [f"{theme.BULAN_PANJANG[d.month - 1]} {d.year}" for d in monthly["bulan"]]
    hover = [[lab, fmt_int(v)] for lab, v in zip(labels, monthly["nilai"])]
    fig = go.Figure(
        go.Scatter(
            x=monthly["bulan"],
            y=monthly["nilai"],
            mode="lines",
            line=dict(color=theme.PRIMARY, width=2.2, shape="linear"),
            fill="tozeroy",
            fillcolor="rgba(29, 78, 137, 0.08)",
            customdata=hover,
            hovertemplate="%{customdata[0]}<br><b>%{customdata[1]}</b> rombongan<extra></extra>",
        )
    )
    charts.style_fig(fig, height=305, y_grid=True)
    charts.month_ticks(fig, monthly["bulan"])
    charts.count_ticks(fig, float(monthly["nilai"].max()) * 1.12, axis="y", n=4)
    fig.update_xaxes(range=[monthly["bulan"].min() - pd.Timedelta(days=8),
                            monthly["bulan"].max() + pd.Timedelta(days=12)])
    return fig


def _pemula_jalur_fig(j: pd.DataFrame) -> go.Figure:
    g = (j.groupby(["nama_jalur", "pengalaman_mendaki"], observed=True)
         .size().unstack(fill_value=0))
    for col in ("Pernah", "Belum"):
        if col not in g.columns:
            g[col] = 0
    order = [x for x in theme.JALUR_ORDER if x in g.index]
    g = g.reindex(order)
    totals = g.sum(axis=1)
    pct = g.div(totals.where(totals > 0), axis=0) * 100

    y = list(reversed(order)) if order else []
    fig = go.Figure()
    for col, nm in (("Pernah", "Berpengalaman"), ("Belum", "Pemula")):
        vals = pct.loc[y, col] if y else pd.Series(dtype=float)
        counts = g.loc[y, col] if y else pd.Series(dtype=float)
        text = [fmt_pct(v, 1) if v >= 9 else "" for v in vals]
        custom = [[fmt_int(c), fmt_int(t)] for c, t in zip(counts, totals.loc[y])]
        fig.add_bar(
            y=y, x=vals, orientation="h", name=nm, width=0.56,
            marker=dict(color=theme.PENGALAMAN_COLORS[col]),
            text=text, textposition="inside", insidetextanchor="middle",
            textfont=dict(color="#FFFFFF", size=10.5, family="Inter, sans-serif"),
            customdata=custom,
            hovertemplate=("" if not y else
                           nm + ": <b>%{x:.1f}%</b><br>%{customdata[0]} dari "
                           "%{customdata[1]} keikutsertaan<extra></extra>"),
        )
    charts.style_fig(fig, height=305, legend=True, x_show=False, y_grid=False,
                     left=2, right=6, top=32)
    fig.update_layout(barmode="stack")
    fig.update_xaxes(range=[0, 100], fixedrange=True)
    fig.update_yaxes(
        tickmode="array",
        tickvals=y,
        ticktext=[f"{nm}  ·  {fmt_int(totals.loc[nm])}" for nm in y],
        tickfont=dict(size=11.2, color=theme.INK_SOFT),
    )
    return fig


def _umur_fig(j: pd.DataFrame) -> go.Figure:
    counts = j["kelompok_umur"].astype(str).value_counts().reindex(theme.UMUR_ORDER, fill_value=0)
    total = counts.sum()
    modal = counts.idxmax() if total else None
    colors = ["#B6C7DB" for _ in counts.index]
    if modal in counts.index:
        colors[list(counts.index).index(modal)] = theme.PRIMARY
    custom = [[fmt_int(c), fmt_pct(c / total * 100 if total else 0, 1)] for c in counts.values]
    fig = go.Figure(
        go.Bar(
            x=list(counts.index), y=counts.values, marker=dict(color=colors),
            text=[fmt_int(c) for c in counts.values], textposition="outside",
            textfont=dict(size=10.5, color=theme.INK_SOFT, family="Inter, sans-serif"),
            cliponaxis=False, customdata=custom,
            hovertemplate="Usia %{x}<br><b>%{customdata[0]}</b> keikutsertaan · %{customdata[1]}<extra></extra>",
        )
    )
    charts.style_fig(fig, height=305, y_grid=True)
    charts.count_ticks(fig, float(counts.max()) * 1.18 if total else 1, axis="y", n=4)
    fig.update_yaxes(range=[0, float(counts.max()) * 1.2 if total else 1])
    return fig


def _tujuan_fig(a: pd.DataFrame) -> go.Figure:
    counts = a["tujuan_pendakian"].value_counts()
    total = counts.sum()
    order = list(counts.sort_values(ascending=True).index)
    vals = counts.reindex(order)
    colors = [theme.TUJUAN_COLORS.get(s, theme.SLATE) for s in order]
    labels = [f"{fmt_int(v)} · {fmt_pct(v / total * 100 if total else 0, 1)}" for v in vals.values]
    custom = [[fmt_int(v), fmt_pct(v / total * 100 if total else 0, 1)] for v in vals.values]
    fig = go.Figure(
        go.Bar(
            x=vals.values, y=order, orientation="h", marker=dict(color=colors),
            width=0.56, text=labels, textposition="outside",
            textfont=dict(size=10.5, color=theme.INK_SOFT, family="Inter, sans-serif"),
            cliponaxis=False, customdata=custom,
            hovertemplate="%{y}<br><b>%{customdata[0]}</b> rombongan · %{customdata[1]}<extra></extra>",
        )
    )
    charts.style_fig(fig, height=305, x_show=False, y_grid=False, left=2, right=12)
    fig.update_xaxes(range=[0, float(vals.max()) * 1.38 if len(vals) else 1])
    fig.update_yaxes(tickfont=dict(size=11.2, color=theme.INK_SOFT))
    return fig


def render() -> None:
    a_all = load_activities()
    j_all = load_joined()

    ui.page_head(
        "Ringkasan pendakian Gunung Slamet",
        "Gambaran utama aktivitas, pendapatan, dan profil pendaki dari dua dataset yang "
        "dihubungkan lewat kunci pendakian.",
        "2024–2025 · 4 jalur",
    )

    with ui.filter_container():
        c1, c2, c3 = st.columns([0.78, 1.95, 1.02], gap="medium")
        with c1:
            tahun = st.pills("Tahun", TAHUN_ORDER, default=TAHUN_ORDER,
                             selection_mode="multi", key="ov_tahun")
        with c2:
            jalur = st.pills("Jalur", theme.JALUR_ORDER, default=theme.JALUR_ORDER,
                             selection_mode="multi", key="ov_jalur")
        with c3:
            st.markdown(
                '<div class="filter-note">Filter berlaku untuk seluruh ringkasan</div>',
                unsafe_allow_html=True,
            )

    a = a_all[a_all["tahun"].isin(tahun) & a_all["nama_jalur"].isin(jalur)]
    if a.empty:
        ui.empty_filter_state()
        return
    j = j_all[j_all["tahun"].isin(tahun) & j_all["nama_jalur"].isin(jalur)]

    trips = len(a)
    members = int(a["jumlah_anggota"].sum())
    unique_hikers = int(j["pendaki_key"].nunique())
    revenue = float(a["total_bayar"].sum())
    avg_group = float(a["jumlah_anggota"].mean())
    pemula_pct = safe_div((j["pengalaman_mendaki"] == "Belum").sum(), len(j)) * 100
    per_hiker = safe_div(members, unique_hikers)

    ui.stat_band([
        {"label": "Rombongan pendakian", "value": fmt_int(trips), "note": "baris aktivitas terfilter"},
        {"label": "Total pendapatan", "value": fmt_rp_short(revenue), "note": "akumulasi total_bayar"},
        {"label": "Keikutsertaan pendaki", "value": fmt_int(len(j)), "note": "pendaki dalam pendakian"},
        {"label": "Pendaki unik", "value": fmt_int(unique_hikers), "note": f"{per_hiker:.2f}× per orang".replace(".", ",")},
        {"label": "Rata-rata rombongan", "value": f"{avg_group:.1f}".replace(".", ","), "note": "orang per pendakian"},
        {"label": "Pemula", "value": fmt_pct(pemula_pct, 1), "note": "pengalaman mendaki: Belum"},
    ], cols=6)

    # ---- baris 1: tren + pemula per jalur ----
    c1, c2 = st.columns([1.45, 1], gap="small")
    with c1:
        with st.container(border=True):
            ui.chart_head("Tren pendakian bulanan",
                          "Jumlah rombongan yang berangkat per bulan sepanjang periode terpilih.")
            charts.render(_monthly_fig(_monthly_series(a)))
    with c2:
        with st.container(border=True):
            ui.chart_head("Pemula di setiap jalur",
                          "Porsi pendaki berpengalaman dan pemula per jalur.")
            if len(j):
                charts.render(_pemula_jalur_fig(j))
            else:
                ui.card_empty("Tidak ada data pendaki untuk filter ini.")

    # ---- baris 2: umur + tujuan ----
    c1, c2 = st.columns([1, 1], gap="small")
    with c1:
        with st.container(border=True):
            ui.chart_head("Kelompok umur pendaki",
                          "Jumlah keikutsertaan pendaki menurut rentang usia.")
            if len(j):
                charts.render(_umur_fig(j))
            else:
                ui.card_empty("Tidak ada data pendaki untuk filter ini.")
    with c2:
        with st.container(border=True):
            ui.chart_head("Tujuan pendakian",
                          "Sebaran rombongan menurut tujuan pendakian.")
            charts.render(_tujuan_fig(a))

    # ---- insight otomatis ----
    top = a.groupby("nama_jalur").agg(
        n=("pendakian_key", "size"), rev=("total_bayar", "sum")
    ).sort_values("n", ascending=False)
    top_name = top.index[0]
    pem = (j.groupby("nama_jalur", observed=True)["pengalaman_mendaki"]
           .apply(lambda s: (s == "Belum").mean() * 100))
    monthly = a.groupby("bulan_awal").size()
    peak = monthly.idxmax()
    tariff_values = a["jumlah_bayar_per_orang"].dropna().unique()

    lines = [
        f"<b>{top_name}</b> menyerap {fmt_pct(top.loc[top_name, 'n'] / trips * 100)} rombongan "
        f"dan {fmt_pct(safe_div(top.loc[top_name, 'rev'], revenue) * 100)} pendapatan.",
        f"Porsi pemula tertinggi di <b>{pem.idxmax()}</b> ({fmt_pct(pem.max())}), "
        f"terendah di <b>{pem.idxmin()}</b> ({fmt_pct(pem.min())}).",
        f"Puncak kepadatan terjadi pada <b>{theme.BULAN_PANJANG[peak.month - 1]} {peak.year}</b> "
        f"dengan {fmt_int(monthly.max())} rombongan.",
    ]
    if len(tariff_values) == 1:
        lines.append(
            "Tarif per pendaki seragam <b>Rp 35.000</b> di seluruh jalur, sehingga pendapatan "
            "bergerak seiring volume pendaki."
        )
    ui.insight("Ringkasan", lines)
