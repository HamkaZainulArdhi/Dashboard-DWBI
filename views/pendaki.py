# -*- coding: utf-8 -*-
"""Menu 3 — KPI Pendaki (dataset identitas, 114.594 keikutsertaan)."""
from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from core import charts, theme, ui
from core.fmt import fmt_dec, fmt_int, fmt_pct
from core.loader import load_joined, safe_div

TAHUN_ORDER = [2024, 2025]
PERAN_ORDER = ["Ketua", "Anggota"]
PENGALAMAN_ORDER = ["Pernah", "Belum"]
IDENTITAS_COLORS = {
    "KTP": "#1D4E89",
    "SIM": "#3E7CB1",
    "Kartu Pelajar": "#2A9D8F",
    "Paspor": "#C98A1B",
}


def _hbar(labels, values, colors, text_labels, hovers, height: int = 310,
          width: float = 0.58, tick_size: float = 11.0) -> go.Figure:
    fig = go.Figure(
        go.Bar(
            x=values, y=labels, orientation="h",
            marker=dict(color=colors), width=width,
            text=text_labels, textposition="outside",
            textfont=dict(size=10.5, color=theme.INK_SOFT, family="Inter, sans-serif"),
            cliponaxis=False,
            customdata=[[h] for h in hovers],
            hovertemplate="%{customdata[0]}<extra></extra>",
        )
    )
    charts.style_fig(fig, height=height, x_show=False, y_grid=False, left=2, right=14)
    max_v = float(np.max(values)) if len(values) else 1.0
    fig.update_xaxes(range=[0, max_v * 1.42 if max_v > 0 else 1])
    fig.update_yaxes(tickfont=dict(size=tick_size, color=theme.INK_SOFT))
    return fig


# ------------------------------------------------------------------ umur
def _umur_fig(j: pd.DataFrame) -> go.Figure:
    counts = j["kelompok_umur"].astype(str).value_counts().reindex(theme.UMUR_ORDER, fill_value=0)
    total = int(counts.sum())
    modal = counts.idxmax() if total else None
    colors = [theme.PRIMARY if k == modal else "#B6C7DB" for k in counts.index]
    custom = [[fmt_int(c), fmt_pct(c / total * 100 if total else 0, 1)] for c in counts.values]
    fig = go.Figure(
        go.Bar(
            x=list(counts.index), y=counts.values, marker=dict(color=colors), width=0.6,
            text=[fmt_int(c) for c in counts.values], textposition="outside",
            textfont=dict(size=10.5, color=theme.INK_SOFT, family="Inter, sans-serif"),
            cliponaxis=False, customdata=custom,
            hovertemplate="Usia %{x}<br><b>%{customdata[0]}</b> keikutsertaan · %{customdata[1]}<extra></extra>",
        )
    )
    charts.style_fig(fig, height=315, y_grid=True)
    top = float(counts.max()) if total else 1.0
    charts.count_ticks(fig, top * 1.16, axis="y", n=4)
    fig.update_yaxes(range=[0, top * 1.24 if total else 1])
    return fig


# ------------------------------------------------------------------ gender × umur
def _gender_umur_fig(j: pd.DataFrame) -> go.Figure:
    ct = pd.crosstab(j["kelompok_umur"].astype(str), j["jenis_kelamin"])
    ct = ct.reindex(theme.UMUR_ORDER, fill_value=0)
    for col in ("Laki-laki", "Perempuan"):
        if col not in ct.columns:
            ct[col] = 0
    ct = ct[["Laki-laki", "Perempuan"]]
    totals = ct.sum(axis=1)
    pct = ct.div(totals.where(totals > 0), axis=0) * 100

    order = [u for u in reversed(theme.UMUR_ORDER) if totals.get(u, 0) > 0]
    if not order:
        order = list(reversed(theme.UMUR_ORDER))
    fig = go.Figure()
    for col in ("Laki-laki", "Perempuan"):
        vals = pct.loc[order, col]
        counts = ct.loc[order, col]
        text = [fmt_pct(v, 1) if v >= 10 else "" for v in vals]
        custom = [[fmt_int(c), fmt_int(t)] for c, t in zip(counts, totals.loc[order])]
        fig.add_bar(
            y=order, x=vals.values, orientation="h", name=col, width=0.6,
            marker=dict(color=theme.GENDER_COLORS[col]),
            text=text, textposition="inside", insidetextanchor="middle",
            textfont=dict(color="#FFFFFF", size=10.3, family="Inter, sans-serif"),
            customdata=custom,
            hovertemplate=col + ": <b>%{x:.1f}%</b><br>%{customdata[0]} dari %{customdata[1]} keikutsertaan<extra></extra>",
        )
    charts.style_fig(fig, height=315, legend=True, x_show=False, y_grid=False,
                     left=2, right=6, top=32)
    fig.update_layout(barmode="stack")
    fig.update_xaxes(range=[0, 100], fixedrange=True)
    fig.update_yaxes(
        tickmode="array", tickvals=order,
        ticktext=[f"{u}  ·  {fmt_int(totals.loc[u])}" for u in order],
        tickfont=dict(size=11.0, color=theme.INK_SOFT),
    )
    return fig


# ------------------------------------------------------------------ pengalaman × peran
def _peran_fig(j: pd.DataFrame) -> go.Figure:
    ct = pd.crosstab(j["peran"], j["pengalaman_mendaki"])
    ct = ct.reindex([p for p in PERAN_ORDER if p in ct.index], fill_value=0)
    for col in PENGALAMAN_ORDER:
        if col not in ct.columns:
            ct[col] = 0
    ct = ct[PENGALAMAN_ORDER]
    totals = ct.sum(axis=1)
    pct = ct.div(totals.where(totals > 0), axis=0) * 100
    order = list(reversed(list(ct.index)))

    fig = go.Figure()
    for col, nm in (("Pernah", "Berpengalaman"), ("Belum", "Pemula")):
        vals = pct.loc[order, col]
        counts = ct.loc[order, col]
        text = [fmt_pct(v, 1) if v >= 9 else "" for v in vals]
        custom = [[fmt_int(c), fmt_int(t)] for c, t in zip(counts, totals.loc[order])]
        fig.add_bar(
            y=order, x=vals.values, orientation="h", name=nm, width=0.5,
            marker=dict(color=theme.PENGALAMAN_COLORS[col]),
            text=text, textposition="inside", insidetextanchor="middle",
            textfont=dict(color="#FFFFFF", size=10.5, family="Inter, sans-serif"),
            customdata=custom,
            hovertemplate=nm + ": <b>%{x:.1f}%</b><br>%{customdata[0]} dari %{customdata[1]}<extra></extra>",
        )
    charts.style_fig(fig, height=315, legend=True, x_show=False, y_grid=False,
                     left=2, right=6, top=32)
    fig.update_layout(barmode="stack")
    fig.update_xaxes(range=[0, 100], fixedrange=True)
    fig.update_yaxes(
        tickmode="array", tickvals=order,
        ticktext=[f"{p}  ·  {fmt_int(totals.loc[p])}" for p in order],
        tickfont=dict(size=11.0, color=theme.INK_SOFT),
    )
    return fig


# ------------------------------------------------------------------ jenis identitas ketua
def _identitas_fig(j: pd.DataFrame) -> tuple[go.Figure | None, int]:
    trips = j.drop_duplicates("pendakian_key")
    counts = trips["jenis_identitas"].value_counts()
    if counts.empty:
        return None, 0
    total = int(counts.sum())
    order = list(counts.sort_values(ascending=True).index)
    vals = counts.reindex(order)
    labels = [f"{fmt_int(v)} · {fmt_pct(v / total * 100, 1)}" for v in vals.values]
    colors = [IDENTITAS_COLORS.get(s, theme.SLATE) for s in order]
    hovers = [f"{s}: <b>{fmt_int(vals[s])}</b> pendakian · {fmt_pct(vals[s] / total * 100, 1)}"
              for s in order]
    return _hbar(order, vals.values, colors, labels, hovers, height=315, width=0.55), total


# ------------------------------------------------------------------ kota asal
def _kota_fig(j: pd.DataFrame) -> tuple[go.Figure | None, pd.Series]:
    valid = j[j["kota"].ne("Tidak diketahui")]
    counts = valid["kota"].value_counts().head(10)
    if counts.empty:
        return None, counts
    total = len(j)
    order = list(counts.sort_values(ascending=True).index)
    vals = counts.reindex(order)
    top_city = counts.index[0]
    colors = [theme.PRIMARY if k == top_city else "#B6C7DB" for k in order]
    labels = [f"{fmt_int(v)} · {fmt_pct(v / total * 100, 1)}" for v in vals.values]
    hovers = [f"{k}: <b>{fmt_int(vals[k])}</b> keikutsertaan · {fmt_pct(vals[k] / total * 100, 1)}"
              for k in order]
    return _hbar(order, vals.values, colors, labels, hovers, height=330, width=0.62), counts


# ------------------------------------------------------------------ kontak darurat
def _kontak_fig(j: pd.DataFrame) -> go.Figure:
    counts = j["hubungan_kontak_darurat"].value_counts()
    total = int(counts.sum())
    order = list(counts.sort_values(ascending=True).index)
    vals = counts.reindex(order)
    labels = [f"{fmt_int(v)} · {fmt_pct(v / total * 100, 1)}" for v in vals.values]
    hovers = [f"{k}: <b>{fmt_int(vals[k])}</b> keikutsertaan · {fmt_pct(vals[k] / total * 100, 1)}"
              for k in order]
    return _hbar(order, vals.values, [theme.STEEL] * len(order), labels, hovers,
                 height=330, width=0.62, tick_size=10.8)


def render() -> None:
    j_all = load_joined()
    ui.page_head(
        "Profil pendaki",
        "Komposisi umur, gender, pengalaman, asal kota, dan kontak darurat",
    )

    with ui.filter_container():
        c1, c2, c3, c4 = st.columns([0.72, 1.75, 1.02, 1.2], gap="small")
        with c1:
            tahun = st.pills("Tahun", TAHUN_ORDER, default=TAHUN_ORDER,
                             selection_mode="multi", key="pd_tahun")
        with c2:
            jalur = st.pills("Jalur", theme.JALUR_ORDER, default=theme.JALUR_ORDER,
                             selection_mode="multi", key="pd_jalur")
        with c3:
            peran = st.pills("Peran", PERAN_ORDER, default=PERAN_ORDER,
                             selection_mode="multi", key="pd_peran")
        with c4:
            pengalaman = st.pills("Pengalaman", PENGALAMAN_ORDER, default=PENGALAMAN_ORDER,
                                  selection_mode="multi", key="pd_pengalaman")

    j = j_all[
        j_all["tahun"].isin(tahun)
        & j_all["nama_jalur"].isin(jalur)
        & j_all["peran"].isin(peran)
        & j_all["pengalaman_mendaki"].isin(pengalaman)
    ]
    if j.empty:
        ui.empty_filter_state()
        return

    n = len(j)
    unique_hikers = int(j["pendaki_key"].nunique())
    avg_age = float(j["umur"].mean()) if n else None
    pemula_pct = safe_div((j["pengalaman_mendaki"] == "Belum").sum(), n) * 100
    umur_counts = j["kelompok_umur"].astype(str).value_counts().reindex(theme.UMUR_ORDER, fill_value=0)
    modal_umur = umur_counts.idxmax() if n else "—"
    modal_pct = safe_div(umur_counts.max(), n) * 100
    per_hiker = safe_div(n, unique_hikers)

    ui.stat_band([
        {"label": "Keikutsertaan", "value": fmt_int(n), "note": "baris pendaki terfilter"},
        {"label": "Pendaki unik", "value": fmt_int(unique_hikers),
         "note": f"{fmt_dec(per_hiker, 2)}× per orang"},
        {"label": "Rata-rata umur", "value": f"{fmt_dec(avg_age, 1)} tahun", "note": "seluruh keikutsertaan"},
        {"label": "Pemula", "value": fmt_pct(pemula_pct, 1), "note": "pengalaman mendaki: Belum",
         "tone": "amber"},
        {"label": "Kelompok umur terbesar", "value": f"{modal_umur} th", "text": True,
         "note": f"{fmt_pct(modal_pct, 1)} · {fmt_int(umur_counts.max())} keikutsertaan"},
    ], cols=5)

    # ---- baris 1: umur + gender × umur ----
    c1, c2 = st.columns([1, 1.12], gap="small")
    with c1:
        with st.container(border=True):
            ui.chart_head("Kelompok umur pendaki",
                          "Jumlah keikutsertaan per rentang usia; batang biru tua menandai kelompok terbesar.")
            charts.render(_umur_fig(j))
    with c2:
        with st.container(border=True):
            ui.chart_head("Komposisi gender per kelompok umur",
                          "Persentase laki-laki dan perempuan dalam tiap rentang usia.")
            charts.render(_gender_umur_fig(j))

    # ---- baris 2: pengalaman × peran + identitas ketua ----
    c1, c2 = st.columns([1, 1], gap="small")
    with c1:
        with st.container(border=True):
            ui.chart_head("Pengalaman mendaki menurut peran",
                          "Porsi pendaki berpengalaman dan pemula di antara ketua dan anggota rombongan.")
            charts.render(_peran_fig(j))
    with c2:
        with st.container(border=True):
            ui.chart_head("Jenis identitas ketua rombongan",
                          "Identitas yang digunakan ketua, dihitung satu kali per pendakian terfilter.")
            fig_id, n_trips = _identitas_fig(j)
            if fig_id is not None:
                charts.render(fig_id)
            else:
                ui.card_empty("Tidak ada data identitas pada filter ini.")

    # ---- baris 3: kota asal + kontak darurat ----
    c1, c2 = st.columns([1, 1], gap="small")
    with c1:
        with st.container(border=True):
            ui.chart_head("Sepuluh kota asal terbanyak",
                          "Kota diambil dari bagian akhir alamat; persentase terhadap seluruh keikutsertaan terfilter.")
            fig_kota, kota_top = _kota_fig(j)
            if fig_kota is not None:
                charts.render(fig_kota)
            else:
                ui.card_empty("Tidak ada alamat yang dapat dibaca sebagai kota pada filter ini.")
    with c2:
        with st.container(border=True):
            ui.chart_head("Hubungan dengan kontak darurat",
                          "Siapa yang didaftarkan pendaki sebagai kontak darurat.")
            charts.render(_kontak_fig(j))

    # ---- insight otomatis ----
    age_share = umur_counts / n * 100
    young = "10–19"
    old = "60+"
    gender_counts = j["jenis_kelamin"].value_counts()
    female_pct = safe_div(gender_counts.get("Perempuan", 0), n) * 100
    ct_g = pd.crosstab(j["kelompok_umur"].astype(str), j["jenis_kelamin"], normalize="index") * 100
    if "Perempuan" in ct_g.columns and len(ct_g):
        f_max = ct_g["Perempuan"].idxmax()
        f_min = ct_g["Perempuan"].idxmin()
    else:
        f_max = f_min = None

    peran_lines = []
    ct_p = pd.crosstab(j["peran"], j["pengalaman_mendaki"], normalize="index") * 100
    if "Belum" in ct_p.columns:
        parts = [f"{p} {fmt_pct(ct_p.loc[p, 'Belum'], 1)}" for p in PERAN_ORDER if p in ct_p.index]
        if parts:
            peran_lines.append("Porsi pemula: " + ", ".join(parts) + ".")

    lines = [
        f"Kelompok umur <b>{modal_umur}</b> paling dominan ({fmt_pct(modal_pct, 1)}), "
        f"sedangkan usia {young} dan {old} masing-masing {fmt_pct(age_share.get(young, 0), 1)} "
        f"dan {fmt_pct(age_share.get(old, 0), 1)} dari keikutsertaan.",
        f"Komposisi gender: <b>Laki-laki {fmt_pct(100 - female_pct, 1)}</b> dan "
        f"Perempuan {fmt_pct(female_pct, 1)}."
        + (f" Porsi perempuan tertinggi di usia <b>{f_max}</b> ({fmt_pct(ct_g.loc[f_max, 'Perempuan'], 1)}) "
           f"dan terendah di usia <b>{f_min}</b> ({fmt_pct(ct_g.loc[f_min, 'Perempuan'], 1)})."
           if f_max is not None else ""),
        f"Pemula mencakup <b>{fmt_pct(pemula_pct, 1)}</b> keikutsertaan. " + " ".join(peran_lines),
    ]
    if len(kota_top):
        k1 = kota_top.index[0]
        k2 = kota_top.index[1] if len(kota_top) > 1 else None
        kota_line = f"Kota asal terbanyak: <b>{k1}</b> ({fmt_int(kota_top.iloc[0])} keikutsertaan, {fmt_pct(kota_top.iloc[0] / n * 100, 1)})"
        if k2 is not None:
            kota_line += f", disusul {k2} ({fmt_pct(kota_top.iloc[1] / n * 100, 1)})"
        lines.append(kota_line + ".")
    ui.insight("Ringkasan", lines)
