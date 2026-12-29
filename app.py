# -*- coding: utf-8 -*-
"""Dashboard KPI & Modeling Pendakian Gunung Slamet 2024–2025.

Aplikasi Streamlit read-only. Sumber data utama adalah view MySQL di database
`pendakian_gn_slamet` (V_AKTIVITAS_PENDAKIAN, V_IDENTITAS_PENDAKI); hasil
modeling dibaca dari `pendakian_gn_slamet_model`; kalender workbook menjadi
data sekunder. CSV root tidak dibaca dashboard.
Data sintetis/simulasi untuk pembelajaran, bukan data resmi BKSDA.
Jalankan dari folder dashboard:  streamlit run app.py
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import streamlit as st  # noqa: E402

from core import theme  # noqa: E402
from views import modeling, pendaki, pendakian, ringkasan  # noqa: E402

PAGES = [
    ("ringkasan", "Ringkasan"),
    ("pendakian", "KPI Pendakian"),
    ("pendaki", "KPI Pendaki"),
    ("modeling", "Modeling & Prediksi"),
]
PAGE_RENDERERS = {
    "ringkasan": ringkasan.render,
    "pendakian": pendakian.render,
    "pendaki": pendaki.render,
    "modeling": modeling.render,
}

st.set_page_config(
    page_title="Dashboard Pendakian Gunung Slamet",
    page_icon=":material/monitoring:",
    layout="wide",
    initial_sidebar_state="auto",
)

st.markdown(theme.CSS, unsafe_allow_html=True)

if "page" not in st.session_state or st.session_state.page not in PAGE_RENDERERS:
    st.session_state.page = "ringkasan"

with st.sidebar:
    st.markdown(
        '<div class="side-brand">'
        '<div class="side-brand-name">Dashboard Pendakian</div>'
        '<div class="side-brand-sub">Gunung Slamet · 2024–2025</div>'
        '<div class="side-brand-meta">2024–2025 · 4 jalur</div>'
        '</div>'
        '<div class="side-sep"></div>'
        '<div class="side-section-label">Menu</div>',
        unsafe_allow_html=True,
    )
    for key, label in PAGES:
        active = st.session_state.page == key
        if st.button(
            label,
            key=f"nav_{key}",
            type="primary" if active else "secondary",
            width="stretch",
        ):
            if st.session_state.page != key:
                st.session_state.page = key
                st.rerun()
    st.markdown('<div class="side-sep"></div>', unsafe_allow_html=True)
    if st.button("Muat ulang data", key="refresh_cache", width="stretch"):
        st.cache_data.clear()
        st.rerun()


PAGE_RENDERERS[st.session_state.page]()
