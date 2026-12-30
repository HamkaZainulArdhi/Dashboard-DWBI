# -*- coding: utf-8 -*-
"""Token visual dan CSS dasbor — gaya analitik profesional, netral."""

# ---- palet ----
BG = "#F5F6F8"
SURFACE = "#FFFFFF"
SURFACE_SOFT = "#F8FAFC"
INK = "#101828"
INK_SOFT = "#344054"
MUTED = "#667085"
FAINT = "#98A2B3"
LINE = "#E4E7EC"
LINE_SOFT = "#F2F4F7"

PRIMARY = "#1D4E89"
PRIMARY_SOFT = "#EAF1F9"
TEAL = "#2A9D8F"
TEAL_DARK = "#1F7A6B"
AMBER = "#C98A1B"
AMBER_SOFT = "#FBF3E3"
RED = "#C0392B"
RED_DARK = "#7F1D1D"
SLATE = "#64748B"
SLATE_LIGHT = "#94A3B8"
STEEL = "#3E7CB1"
ROSE = "#B5476B"

JALUR_ORDER = ["Bambangan", "Dipajaya", "Permadi Guci", "Baturraden"]
JALUR_COLORS = {
    "Bambangan": "#1D4E89",
    "Dipajaya": "#2A9D8F",
    "Permadi Guci": "#C98A1B",
    "Baturraden": "#64748B",
}

PEMBAYARAN_COLORS = {
    "Lunas": "#1F7A6B",
    "Belum lunas": "#C98A1B",
    "Dikembalikan": "#64748B",
}
METODE_COLORS = {"Tunai": "#1D4E89", "Transfer": "#2A9D8F", "QRIS": "#C98A1B"}
JENIS_COLORS = {
    "tektok": "#1D4E89",
    "camping": "#2A9D8F",
    "trail run": "#C98A1B",
    "observasi": "#64748B",
}
TUJUAN_COLORS = {"wisata": "#1D4E89", "olahraga": "#2A9D8F", "penelitian": "#C98A1B"}
GENDER_COLORS = {"Laki-laki": "#1D4E89", "Perempuan": "#C26D5A"}
PENGALAMAN_COLORS = {"Pernah": "#1F7A6B", "Belum": "#C98A1B"}
KATEGORI_COLORS = {
    "Libur nasional": "#1D4E89",
    "Akhir pekan": "#2A9D8F",
    "Cuti bersama": "#C98A1B",
    "Hari kerja biasa": "#94A3B8",
}
KATEGORI_ORDER = ["Libur nasional", "Akhir pekan", "Cuti bersama", "Hari kerja biasa"]

UMUR_ORDER = ["10–19", "20–29", "30–39", "40–49", "50–59", "60+"]
BULAN_PENDEK = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]
BULAN_PANJANG = ["Januari", "Februari", "Maret", "April", "Mei", "Juni",
                 "Juli", "Agustus", "September", "Oktober", "November", "Desember"]
HARI_ORDER = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=IBM+Plex+Mono:wght@400;500&display=swap');

:root {
  --bg: #F5F6F8;
  --surface: #FFFFFF;
  --ink: #101828;
  --ink-soft: #344054;
  --muted: #667085;
  --faint: #98A2B3;
  --line: #E4E7EC;
  --primary: #1D4E89;
}

html, body { background: #F5F6F8; }
.stApp {
  background: #F5F6F8;
  color: #101828;
  font-family: 'Inter', 'Segoe UI', system-ui, sans-serif;
  -webkit-font-smoothing: antialiased;
}
[data-testid="stHeader"] {
  background: rgba(245, 246, 248, 0.9);
  backdrop-filter: blur(8px);
}
[data-testid="stExpandSidebarButton"] { color: #475467; }
[data-testid="stExpandSidebarButton"]:hover { background: #EAECF0; color: #101828; }
.block-container {
  padding: 2.1rem 2.4rem 3rem 2.4rem;
  max-width: 1420px;
}

/* ---------- sidebar ---------- */
[data-testid="stSidebar"] {
  background: #FFFFFF;
  width: 262px !important;
  min-width: 262px !important;
  border-right: 1px solid #E4E7EC;
}
[data-testid="stSidebar"] > div:first-child { background: #FFFFFF; }
[data-testid="stSidebar"] [data-testid="stSidebarContent"] {
  padding: 0.85rem 0.85rem 1.2rem 0.85rem;
}
[data-testid="stSidebar"] [data-testid="stSidebarHeader"] {
  padding: 0.65rem 0.8rem 0.1rem 0.8rem;
  height: auto;
}
[data-testid="stSidebar"] [data-testid="stSidebarCollapseButton"] button {
  color: #667085;
}
.side-brand { padding: 0.4rem 0.55rem 0.65rem 0.55rem; }
.side-brand-name {
  font-size: 1.08rem;
  font-weight: 700;
  letter-spacing: -0.02em;
  line-height: 1.2;
  color: #101828;
}
.side-brand-sub {
  margin-top: 0.22rem;
  font-size: 0.78rem;
  font-weight: 450;
  color: #667085;
  line-height: 1.4;
}
.side-brand-meta {
  margin-top: 0.8rem;
  display: inline-block;
  padding: 0.22rem 0.5rem;
  background: #F2F4F7;
  border-radius: 6px;
  font-family: 'IBM Plex Mono', Consolas, monospace;
  font-size: 0.67rem;
  color: #475467;
}
.side-sep { height: 1px; background: #EEF0F3; margin: 0.7rem 0.35rem 0.85rem 0.35rem; }
.side-section-label {
  padding: 0 0.55rem;
  font-size: 0.69rem;
  font-weight: 600;
  letter-spacing: 0.055em;
  color: #98A2B3;
  text-transform: uppercase;
  margin-bottom: 0.32rem;
}
[data-testid="stSidebar"] .stButton { margin: 0; }
[data-testid="stSidebar"] .stButton > button {
  width: 100%;
  justify-content: flex-start;
  text-align: left;
  background: transparent;
  border: 0;
  color: #475467;
  font-family: 'Inter', 'Segoe UI', sans-serif;
  font-size: 0.86rem;
  font-weight: 500;
  padding: 0.54rem 0.65rem 0.54rem 0.72rem;
  border-radius: 8px;
  min-height: 0;
  line-height: 1.3;
  box-shadow: none;
  transition: background 0.14s ease, color 0.14s ease;
}
[data-testid="stSidebar"] .stButton > button > div {
  width: 100%;
  justify-content: flex-start;
  text-align: left;
}
[data-testid="stSidebar"] .stButton > button p {
  font-size: 0.86rem;
  font-weight: inherit;
  color: inherit;
  margin: 0;
  width: 100%;
  text-align: left;
}
[data-testid="stSidebar"] .stButton > button:hover {
  background: #F2F4F7;
  color: #101828;
  border: 0;
}
[data-testid="stSidebar"] .stButton > button:focus:not(:active) {
  border: 0;
  color: #101828;
}
[data-testid="stSidebar"] .stButton > button[kind="primary"],
[data-testid="stSidebar"] .stButton > button[data-testid="stBaseButton-primary"] {
  background: #EAF1F9;
  color: #1D4E89;
  font-weight: 600;
  box-shadow: inset 2px 0 0 0 #1D4E89;
}
[data-testid="stSidebar"] .stButton > button[kind="primary"]:hover,
[data-testid="stSidebar"] .stButton > button[data-testid="stBaseButton-primary"]:hover {
  background: #E3EDF8;
  color: #1D4E89;
}
/* ---------- page header ---------- */
.page-head {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 28px;
  margin: 0.1rem 0 1.2rem 0;
}
.page-head h1 {
  margin: 0;
  color: #101828;
  font-size: clamp(1.75rem, 2.7vw, 2.3rem);
  font-weight: 700;
  letter-spacing: -0.032em;
  line-height: 1.12;
}
.page-head p {
  margin: 0.45rem 0 0 0;
  max-width: 720px;
  color: #667085;
  font-size: 0.92rem;
  line-height: 1.55;
  font-weight: 400;
}
.page-head .head-meta {
  flex: 0 0 auto;
  padding-bottom: 4px;
  font-family: 'IBM Plex Mono', Consolas, monospace;
  font-size: 0.69rem;
  color: #98A2B3;
  white-space: nowrap;
}

/* ---------- filter bar ---------- */
.st-key-filter_bar {
  border-top: 1px solid #E4E7EC;
  border-bottom: 1px solid #E4E7EC;
  padding: 0.7rem 0 0.76rem 0;
  margin: 0.15rem 0 0.95rem 0;
}
.st-key-filter_bar [data-testid="stWidgetLabel"] { margin-bottom: 0.16rem; }
.st-key-filter_bar [data-testid="stWidgetLabel"] p {
  font-size: 0.74rem;
  font-weight: 600;
  color: #475467;
  letter-spacing: 0.005em;
}
.st-key-filter_bar [data-testid="stButtonGroup"] [role="toolbar"] {
  flex-wrap: wrap;
  overflow: visible;
  height: auto;
  gap: 5px;
  row-gap: 6px;
}
.st-key-filter_bar [data-testid="stButtonGroup"] button[data-variant="pills"] {
  flex: 0 0 auto;
  min-height: 0;
  height: 30px;
  padding: 0.2rem 0.56rem;
  border-radius: 7px;
  background: #FFFFFF;
  border: 1px solid #D0D5DD;
  color: #475467;
  font-family: 'Inter', 'Segoe UI', sans-serif;
  font-size: 0.76rem;
  font-weight: 500;
  box-shadow: none;
  transition: background 0.12s ease, border-color 0.12s ease, color 0.12s ease;
}
.st-key-filter_bar [data-testid="stButtonGroup"] button[data-variant="pills"] p {
  font-size: 0.76rem;
  font-weight: inherit;
  color: inherit !important;
}
.st-key-filter_bar [data-testid="stButtonGroup"] button[data-variant="pills"]:hover {
  background: #F8FAFC;
  border-color: #98A2B3;
  color: #101828;
}
.st-key-filter_bar [data-testid="stButtonGroup"] button[data-variant="pills"][data-selected="true"] {
  background: #EAF1F9;
  border-color: #1D4E89;
  color: #1D4E89;
  font-weight: 600;
}
.st-key-filter_bar [data-testid="stButtonGroup"] button[data-variant="pills"][data-selected="true"]:hover {
  background: #E1ECF8;
  border-color: #1D4E89;
  color: #1D4E89;
}

/* ---------- stat band ---------- */
.stat-band {
  display: grid;
  border: 1px solid #E4E7EC;
  background: #FFFFFF;
  border-radius: 12px;
  overflow: hidden;
  margin: 0 0 1rem 0;
}
.stat-band.cols-2 { grid-template-columns: repeat(2, minmax(0, 1fr)); }
.stat-band.cols-3 { grid-template-columns: repeat(3, minmax(0, 1fr)); }
.stat-band.cols-4 { grid-template-columns: repeat(4, minmax(0, 1fr)); }
.stat-band.cols-5 { grid-template-columns: repeat(5, minmax(0, 1fr)); }
.stat-band.cols-6 { grid-template-columns: repeat(6, minmax(0, 1fr)); }
.stat {
  padding: 0.95rem 1.1rem 0.9rem 1.1rem;
  border-left: 1px solid #EEF0F3;
  min-width: 0;
}
.stat:first-child { border-left: none; }
.stat-label {
  display: block;
  color: #667085;
  font-size: 0.76rem;
  font-weight: 500;
  line-height: 1.3;
  margin-bottom: 0.34rem;
}
.stat-value {
  display: block;
  color: #101828;
  font-size: clamp(1.38rem, 1.95vw, 1.82rem);
  font-weight: 700;
  letter-spacing: -0.03em;
  line-height: 1.1;
  font-variant-numeric: tabular-nums;
  white-space: nowrap;
}
.stat-value.text { font-size: clamp(1.18rem, 1.65vw, 1.5rem); letter-spacing: -0.022em; }
.stat-note {
  display: block;
  margin-top: 0.32rem;
  color: #98A2B3;
  font-family: 'IBM Plex Mono', Consolas, monospace;
  font-size: 0.67rem;
  line-height: 1.4;
}
.stat.accent-amber .stat-value { color: #B06F0C; }
.stat.accent-red .stat-value { color: #B42318; }
.stat.accent-primary .stat-value { color: #1D4E89; }

/* ---------- KPI utama vs target ---------- */
.kpi-section { margin: 0 0 1rem 0; }
.kpi-head {
  display: flex;
  flex-wrap: wrap;
  align-items: baseline;
  gap: 0.3rem 0.85rem;
  margin: 0 0 0.55rem 0;
}
.kpi-title {
  color: #101828;
  font-size: 0.92rem;
  font-weight: 600;
  letter-spacing: -0.012em;
  line-height: 1.3;
}
.kpi-sub { color: #667085; font-size: 0.76rem; line-height: 1.4; }
.kpi-band { display: grid; gap: 0.7rem; }
.kpi-band.cols-2 { grid-template-columns: repeat(2, minmax(0, 1fr)); }
.kpi-band.cols-3 { grid-template-columns: repeat(3, minmax(0, 1fr)); }
.kpi-band.cols-4 { grid-template-columns: repeat(4, minmax(0, 1fr)); }
.kpi-band.cols-5 { grid-template-columns: repeat(5, minmax(0, 1fr)); }
.kpi-band.cols-6 { grid-template-columns: repeat(6, minmax(0, 1fr)); }
.kpi-card {
  display: flex;
  flex-direction: column;
  min-width: 0;
  padding: 0.86rem 0.92rem 0.8rem 0.92rem;
  border: 1px solid #E4E7EC;
  border-radius: 12px;
  background: #FFFFFF;
  box-shadow: 0 1px 2px rgba(16, 24, 40, 0.03);
}
.kpi-label {
  display: block;
  min-height: 2.05em;
  color: #667085;
  font-size: 0.74rem;
  font-weight: 500;
  line-height: 1.3;
}
.kpi-value-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 0.25rem 0.4rem;
  margin-top: 0.16rem;
}
.kpi-value {
  color: #101828;
  font-size: clamp(1.12rem, 1.55vw, 1.42rem);
  font-weight: 700;
  letter-spacing: -0.03em;
  line-height: 1.1;
  font-variant-numeric: tabular-nums;
  white-space: nowrap;
}
.kpi-card.is-ok .kpi-value { color: #067647; }
.kpi-card.is-warn .kpi-value { color: #B54708; }
.kpi-card.is-na .kpi-value { color: #98A2B3; }
.kpi-badge {
  display: inline-flex;
  align-items: center;
  padding: 0.16rem 0.44rem;
  border-radius: 999px;
  font-size: 0.62rem;
  font-weight: 600;
  line-height: 1.2;
  white-space: nowrap;
}
.kpi-card.is-ok .kpi-badge { background: #ECFDF3; color: #067647; }
.kpi-card.is-warn .kpi-badge { background: #FFFAEB; color: #B54708; }
.kpi-card.is-na .kpi-badge { background: #F2F4F7; color: #667085; }
.kpi-meta {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  gap: 0.1rem 0.4rem;
  margin: 0.46rem 0 0.5rem 0;
  color: #667085;
  font-family: 'IBM Plex Mono', Consolas, monospace;
  font-size: 0.62rem;
  line-height: 1.4;
}
.kpi-note {
  display: block;
  margin: -0.3rem 0 0.5rem 0;
  color: #475467;
  font-size: 0.67rem;
  line-height: 1.4;
}
.kpi-track {
  height: 4px;
  margin-top: auto;
  border-radius: 999px;
  background: #EEF2F6;
  overflow: hidden;
}
.kpi-track > span { display: block; height: 100%; border-radius: inherit; background: #98A2B3; }
.kpi-card.is-ok .kpi-track > span { background: #12B76A; }
.kpi-card.is-warn .kpi-track > span { background: #F79009; }

/* ---------- chart cards ---------- */
[data-testid="stVerticalBlockBorderWrapper"] {
  border-color: #E4E7EC !important;
  border-radius: 12px !important;
  background: #FFFFFF;
}
.chart-head { margin: 0 0 0.25rem 0; }
.chart-title {
  color: #101828;
  font-size: 0.92rem;
  font-weight: 600;
  letter-spacing: -0.012em;
  line-height: 1.3;
}
.chart-sub {
  margin-top: 0.15rem;
  color: #667085;
  font-size: 0.76rem;
  font-weight: 400;
  line-height: 1.4;
}
.js-plotly-plot .plotly .modebar { display: none !important; }

/* ---------- tabs ---------- */
.stTabs [role="tablist"] {
  gap: 2px;
  border-bottom: 1px solid #E4E7EC;
  margin-bottom: 0.85rem;
  padding: 0;
  overflow: visible;
}
.stTabs [data-testid="stTab"] {
  background: transparent;
  border: none;
  border-radius: 0;
  padding: 0.5rem 0.78rem 0.58rem 0.78rem;
  height: auto;
  color: #667085;
  font-family: 'Inter', 'Segoe UI', sans-serif;
  font-size: 0.83rem;
  font-weight: 500;
  box-shadow: none;
}
.stTabs [data-testid="stTab"] p { font-size: 0.83rem; font-weight: inherit; color: inherit; }
.stTabs [data-testid="stTab"]:hover { color: #1D4E89; }
.stTabs [data-testid="stTab"][data-selected="true"] { color: #1D4E89; font-weight: 600; }
.stTabs [data-testid="stTab"] .react-aria-SelectionIndicator { background-color: #1D4E89; height: 2px; }

/* ---------- insight ---------- */
.insight {
  display: flex;
  gap: 13px;
  align-items: flex-start;
  padding: 0.8rem 0.95rem;
  margin: 0.1rem 0 0.5rem 0;
  background: #F8FAFC;
  border: 1px solid #E4E7EC;
  border-radius: 10px;
}
.insight-mark {
  flex: 0 0 3px;
  align-self: stretch;
  background: #1D4E89;
  border-radius: 2px;
  margin-top: 1px;
}
.insight-body { color: #475467; font-size: 0.84rem; line-height: 1.58; }
.insight-body b { color: #101828; font-weight: 600; }
.insight-body p { margin: 0; }
.insight-body p + p { margin-top: 0.15rem; }
.insight-title {
  font-size: 0.75rem;
  font-weight: 600;
  color: #1D4E89;
  margin-bottom: 0.18rem;
}
.empty-note {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 215px;
  color: #98A2B3;
  font-size: 0.83rem;
  text-align: center;
  padding: 1rem;
  line-height: 1.5;
}

/* ---------- model plan rows ---------- */
.model-row {
  display: grid;
  grid-template-columns: 1.05fr 1fr;
  gap: 30px;
  padding: 1.3rem 1.4rem 1.25rem 1.4rem;
  background: #FFFFFF;
  border: 1px solid #E4E7EC;
  border-radius: 12px;
  margin-bottom: 0.8rem;
}
.model-kicker {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  color: #667085;
  font-size: 0.74rem;
  font-weight: 500;
}
.model-dot { width: 6px; height: 6px; border-radius: 50%; background: #98A2B3; display: inline-block; }
.model-main h3 {
  margin: 0.32rem 0 0.42rem 0;
  color: #101828;
  font-size: 1.08rem;
  font-weight: 600;
  letter-spacing: -0.018em;
  line-height: 1.3;
}
.model-main p {
  margin: 0;
  color: #667085;
  font-size: 0.84rem;
  line-height: 1.6;
  max-width: 540px;
}
.model-specs {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 0.8rem 1.35rem;
  align-content: start;
}
.spec-label {
  display: block;
  color: #98A2B3;
  font-size: 0.69rem;
  font-weight: 600;
  letter-spacing: 0.02em;
  margin-bottom: 0.18rem;
}
.spec-value { color: #344054; font-size: 0.8rem; line-height: 1.5; font-weight: 450; }

.filter-note {
  padding-top: 1.9rem;
  font-size: 0.72rem;
  color: #98A2B3;
}

/* ---------- responsive ---------- */
@media (max-width: 1180px) {
  .stat-band.cols-5, .stat-band.cols-6 { grid-template-columns: repeat(3, minmax(0, 1fr)); }
  .stat-band.cols-5 .stat:nth-child(4), .stat-band.cols-6 .stat:nth-child(4) { border-left: none; }
}
@media (max-width: 900px) {
  .block-container { padding: 1.35rem 1.05rem 2.4rem 1.05rem; }
  .page-head { flex-direction: column; align-items: flex-start; gap: 8px; }
  .page-head .head-meta { padding-bottom: 0; }
  .stat-band.cols-4, .stat-band.cols-5, .stat-band.cols-6 { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .stat-band .stat { border-left: none; border-top: 1px solid #EEF0F3; }
  .stat-band .stat:nth-child(-n+2) { border-top: none; }
  .stat-band.cols-5 .stat:nth-child(even), .stat-band.cols-6 .stat:nth-child(even) { border-left: 1px solid #EEF0F3; }
  .model-row { grid-template-columns: 1fr; gap: 18px; }
  .filter-note { display: none; }
}
@media (max-width: 1180px) {
  .kpi-band.cols-5, .kpi-band.cols-6 { grid-template-columns: repeat(3, minmax(0, 1fr)); }
}
@media (max-width: 900px) {
  .kpi-band.cols-4, .kpi-band.cols-5, .kpi-band.cols-6 { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
</style>
"""
