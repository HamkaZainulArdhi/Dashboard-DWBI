# -*- coding: utf-8 -*-
"""Helper Plotly: layout dasar, tick bulan Indonesia, dan render chart."""
from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from core import theme
from core.fmt import fmt_int


def style_fig(
    fig: go.Figure,
    height: int = 300,
    *,
    legend: bool = False,
    x_grid: bool = False,
    y_grid: bool = True,
    x_show: bool = True,
    y_show: bool = True,
    top: int | None = None,
    left: int = 4,
    right: int = 10,
    bottom: int = 4,
) -> go.Figure:
    if top is None:
        top = 30 if legend else 8
    fig.update_layout(
        height=height,
        margin=dict(l=left, r=right, t=top, b=bottom),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, Segoe UI, sans-serif", size=11.5, color=theme.INK_SOFT),
        hoverlabel=dict(
            bgcolor="#101828",
            bordercolor="#101828",
            font=dict(family="Inter, Segoe UI, sans-serif", size=12, color="#F8FAFC"),
        ),
        showlegend=legend,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0,
            bgcolor="rgba(0,0,0,0)",
            font=dict(size=11.5, color=theme.INK_SOFT),
            traceorder="normal",
        ) if legend else None,
        xaxis=dict(
            showgrid=x_grid,
            gridcolor="#EEF1F4",
            gridwidth=1,
            zeroline=False,
            showline=False,
            ticks="",
            tickfont=dict(color=theme.MUTED, size=11),
            title=None,
            automargin=True,
            visible=x_show,
            fixedrange=True,
        ),
        yaxis=dict(
            showgrid=y_grid,
            gridcolor="#EEF1F4",
            gridwidth=1,
            zeroline=False,
            showline=False,
            ticks="",
            tickfont=dict(color=theme.MUTED, size=11),
            title=None,
            automargin=True,
            visible=y_show,
            fixedrange=True,
        ),
        bargap=0.38,
        bargroupgap=0.12,
    )
    return fig


def render(fig: go.Figure) -> None:
    st.plotly_chart(
        fig,
        width="stretch",
        theme=None,
        config={"displayModeBar": False, "responsive": True},
    )


def month_ticks(fig: go.Figure, months: pd.Series | pd.DatetimeIndex) -> None:
    """Tick sumbu waktu: Jan & Jul tiap tahun, plus bulan terakhir, label Indonesia."""
    idx = pd.DatetimeIndex(pd.Series(months).dropna().unique()).sort_values()
    if len(idx) == 0:
        return
    ticks = [d for d in idx if d.month in (1, 7)]
    if not ticks:
        ticks = [idx[0]]
    if idx[-1] not in ticks:
        ticks.append(idx[-1])
    years = set(idx.year)
    labels = []
    for d in ticks:
        nm = theme.BULAN_PENDEK[d.month - 1]
        labels.append(f"{nm} {str(d.year)[2:]}" if len(years) > 1 else nm)
    fig.update_xaxes(tickmode="array", tickvals=list(ticks), ticktext=labels)


def count_ticks(fig: go.Figure, max_value: float, axis: str = "y", n: int = 4) -> None:
    """Tick bilangan bulat dengan pemisah ribuan Indonesia."""
    from core.fmt import nice_ticks
    vals = nice_ticks(max_value, n)
    text = [fmt_int(v) for v in vals]
    if axis == "y":
        fig.update_yaxes(tickmode="array", tickvals=vals, ticktext=text)
    else:
        fig.update_xaxes(tickmode="array", tickvals=vals, ticktext=text)


def add_trace_text(go_obj, textfont_size: int = 10.5):
    go_obj.update(textfont=dict(family="Inter, sans-serif", size=textfont_size, color=theme.INK_SOFT))
    return go_obj
