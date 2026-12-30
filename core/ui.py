# -*- coding: utf-8 -*-
"""Komponen UI yang dipakai ulang di semua halaman."""
from __future__ import annotations

import html

import streamlit as st

from core import theme


def page_head(title: str, lead: str, meta: str | None = None) -> None:
    meta_html = f'<div class="head-meta">{html.escape(meta)}</div>' if meta else ""
    st.markdown(
        '<div class="page-head">'
        f'<div><h1>{html.escape(title)}</h1><p>{html.escape(lead)}</p></div>'
        f'{meta_html}</div>',
        unsafe_allow_html=True,
    )


def filter_container():
    return st.container(key="filter_bar")


def stat_band(items: list[dict], cols: int | None = None) -> None:
    n = cols or len(items)
    cells = []
    for it in items:
        cls = "stat"
        tone = it.get("tone")
        if tone:
            cls += f" accent-{tone}"
        vcls = "stat-value text" if it.get("text") else "stat-value"
        label = html.escape(str(it.get("label", "")))
        value = html.escape(str(it.get("value", "—")))
        note = it.get("note")
        note_html = f'<span class="stat-note">{html.escape(str(note))}</span>' if note else ""
        cells.append(
            f'<div class="{cls}"><span class="stat-label">{label}</span>'
            f'<span class="{vcls}">{value}</span>{note_html}</div>'
        )
    st.markdown(f'<div class="stat-band cols-{n}">{"".join(cells)}</div>', unsafe_allow_html=True)


def kpi_band(items: list[dict], cols: int | None = None, title: str = "", sub: str = "") -> None:
    """Kartu KPI utama dengan target, status capaian, dan progress bar."""
    n = cols or len(items)
    cards = []
    for it in items:
        status = str(it.get("status", "na"))
        cls = {"ok": " is-ok", "warn": " is-warn"}.get(status, " is-na")
        label = html.escape(str(it.get("label", "")))
        value = html.escape(str(it.get("value", "—")))
        badge = html.escape(str(it.get("badge", "—")))
        target = html.escape(str(it.get("target", "")))
        capaian = html.escape(str(it.get("capaian", "—")))
        note = it.get("note")
        note_html = f'<span class="kpi-note">{html.escape(str(note))}</span>' if note else ""
        try:
            progress = max(0.0, min(100.0, float(it.get("progress", 0.0))))
        except (TypeError, ValueError):
            progress = 0.0
        cards.append(
            f'<div class="kpi-card{cls}">'
            f'<span class="kpi-label">{label}</span>'
            f'<div class="kpi-value-row"><span class="kpi-value">{value}</span>'
            f'<span class="kpi-badge">{badge}</span></div>'
            f'<div class="kpi-meta"><span>{target}</span><span>Capaian {capaian}</span></div>'
            f'{note_html}'
            f'<div class="kpi-track"><span style="width:{progress:.0f}%"></span></div>'
            '</div>'
        )
    head = ""
    if title:
        sub_html = f'<span class="kpi-sub">{html.escape(sub)}</span>' if sub else ""
        head = f'<div class="kpi-head"><span class="kpi-title">{html.escape(title)}</span>{sub_html}</div>'
    st.markdown(
        f'<div class="kpi-section">{head}<div class="kpi-band cols-{n}">{"".join(cards)}</div></div>',
        unsafe_allow_html=True,
    )


def chart_head(title: str, sub: str = "") -> None:
    sub_html = f'<div class="chart-sub">{html.escape(sub)}</div>' if sub else ""
    st.markdown(
        f'<div class="chart-head"><div class="chart-title">{html.escape(title)}</div>{sub_html}</div>',
        unsafe_allow_html=True,
    )


def card_empty(message: str) -> None:
    st.markdown(f'<div class="empty-note">{html.escape(message)}</div>', unsafe_allow_html=True)


def insight(title: str, lines: list[str]) -> None:
    body = "".join(f"<p>{line}</p>" for line in lines)
    st.markdown(
        '<div class="insight"><span class="insight-mark"></span>'
        f'<div class="insight-body"><div class="insight-title">{html.escape(title)}</div>{body}</div></div>',
        unsafe_allow_html=True,
    )


def empty_filter_state() -> None:
    st.markdown(
        '<div class="empty-note">Tidak ada data untuk kombinasi filter ini. '
        'Pilih minimal satu tahun dan satu jalur.</div>',
        unsafe_allow_html=True,
    )
