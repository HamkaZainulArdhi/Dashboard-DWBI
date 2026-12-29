# -*- coding: utf-8 -*-
"""Pemuatan data read-only dari MySQL + kalender hari libur workbook.

Sumber data utama dashboard adalah view MySQL di database `pendakian_gn_slamet`:
  - V_AKTIVITAS_PENDAKIAN (57.167 rombongan)
  - V_IDENTITAS_PENDAKI (114.594 keikutsertaan)
Hasil modeling dibaca dari database terpisah `pendakian_gn_slamet_model`.
CSV root tidak dibaca di sini; CSV hanya artefak ekspor.
"""
from __future__ import annotations

import os
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st

DASHBOARD_DIR = Path(__file__).resolve().parent.parent
KALENDER_XLSX = DASHBOARD_DIR / "data" / "kalender_indonesia_2024_2026.xlsx"

def _setting(key: str, default: str = "") -> str:
    """Baca konfigurasi dari env (lokal) atau st.secrets (Streamlit Cloud/HF Spaces)."""
    val = os.environ.get(key)
    if val is None or val == "":
        try:
            if key in st.secrets:
                val = str(st.secrets[key])
        except Exception:
            val = None
    return default if val is None else str(val)


def _ssl_kwargs() -> dict:
    """Parameter TLS untuk MySQL terkelola (mis. TiDB Cloud, wajib TLS)."""
    enabled = _setting("SLAMET_DB_SSL", "0").strip().lower() in ("1", "true", "yes", "on")
    if not enabled:
        return {}
    kwargs: dict = {"ssl_disabled": False, "ssl_verify_cert": True,
                    "ssl_verify_identity": True}
    ca = _setting("SLAMET_DB_SSL_CA", "").strip()
    if not ca:
        try:
            import certifi
            ca = certifi.where()
        except Exception:
            ca = ""
    if ca:
        kwargs["ssl_ca"] = ca
    return kwargs


DB_CONFIG = {
    "host": _setting("SLAMET_DB_HOST", "localhost"),
    "user": _setting("SLAMET_DB_USER", "root"),
    "password": _setting("SLAMET_DB_PASSWORD", ""),
    "port": int(_setting("SLAMET_DB_PORT", "3306")),
    "database": _setting("SLAMET_DB_NAME", "pendakian_gn_slamet"),
}
MODEL_DB = _setting("SLAMET_MODEL_DB", "pendakian_gn_slamet_model")
CACHE_TTL = 300

BULAN_PANJANG = ["Januari", "Februari", "Maret", "April", "Mei", "Juni",
                 "Juli", "Agustus", "September", "Oktober", "November", "Desember"]
HARI_ID = {0: "Senin", 1: "Selasa", 2: "Rabu", 3: "Kamis",
           4: "Jumat", 5: "Sabtu", 6: "Minggu"}
UMUR_BINS = [9, 19, 29, 39, 49, 59, 100]
UMUR_LABELS = ["10–19", "20–29", "30–39", "40–49", "50–59", "60+"]


class DatabaseUnavailable(RuntimeError):
    """MySQL tidak bisa dihubungi atau objek database belum tersedia."""


def _connect(database: str | None = None):
    import mysql.connector

    cfg = dict(DB_CONFIG)
    cfg.update(_ssl_kwargs())
    if database:
        cfg["database"] = database
    timeout = int(_setting("SLAMET_DB_TIMEOUT", "5") or "5")
    try:
        return mysql.connector.connect(connection_timeout=timeout, **cfg)
    except mysql.connector.Error as exc:
        raise DatabaseUnavailable(
            f"Tidak dapat terhubung ke MySQL {cfg['host']}:{cfg['port']} "
            f"(database {cfg['database']}): {exc}"
        ) from exc


def _read_sql(sql: str, database: str | None = None) -> pd.DataFrame:
    conn = _connect(database)
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", UserWarning)
            return pd.read_sql(sql, conn)
    except DatabaseUnavailable:
        raise
    except Exception as exc:
        raise DatabaseUnavailable(f"Query ke MySQL gagal: {exc}") from exc
    finally:
        try:
            conn.close()
        except Exception:
            pass


def _stop_db(exc: DatabaseUnavailable) -> None:
    st.error(str(exc))
    st.info(
        "Pastikan layanan MySQL berjalan dan database sudah dibentuk oleh pipeline ETL. "
        "Dashboard tidak memakai CSV sebagai cadangan. Setelah MySQL siap, klik "
        "“Muat ulang data” di sidebar."
    )
    st.stop()


def read_view(view: str) -> pd.DataFrame:
    """Baca view EDM dari MySQL (di-cache 5 menit)."""
    return _read_view_cached(view)


@st.cache_data(ttl=CACHE_TTL, show_spinner=False)
def _read_view_cached(view: str) -> pd.DataFrame:
    return _read_sql(f"SELECT * FROM {view}", DB_CONFIG["database"])


@st.cache_data(ttl=CACHE_TTL, show_spinner=False)
def _read_model_table(table: str, order_by: str = "") -> pd.DataFrame:
    sql = f"SELECT * FROM {table}"
    if order_by:
        sql += f" ORDER BY {order_by}"
    return _read_sql(sql, MODEL_DB)


@st.cache_data(show_spinner=False)
def load_calendar() -> pd.DataFrame:
    cal = pd.read_excel(KALENDER_XLSX, sheet_name="kalender_2024_2026")
    cal["tanggal"] = pd.to_datetime(cal["tanggal"]).dt.normalize()
    for c in ("is_weekend", "is_libur_nasional", "is_cuti_bersama"):
        cal[c] = cal[c].astype(bool)
    cal["is_libur"] = cal["is_libur_nasional"] | cal["is_cuti_bersama"]
    cal["tahun"] = cal["tanggal"].dt.year.astype(int)
    cal["bulan"] = cal["tanggal"].dt.month.astype(int)
    cal["hari_ke_tahun"] = cal["tanggal"].dt.dayofyear.astype(int)
    cal["nama_hari"] = cal["tanggal"].dt.dayofweek.map(HARI_ID)
    cal["kategori_hari"] = cal["kategori_hari"].fillna("Hari kerja biasa")
    return cal


def load_activities() -> pd.DataFrame:
    try:
        return _load_activities_cached()
    except DatabaseUnavailable as exc:
        _stop_db(exc)


@st.cache_data(ttl=CACHE_TTL, show_spinner=False)
def _load_activities_cached() -> pd.DataFrame:
    df = _read_view_cached("V_AKTIVITAS_PENDAKIAN")
    df["pendakian_key"] = df["pendakian_key"].astype("string")
    df["tgl_berangkat"] = pd.to_datetime(df["berangkat_tanggal"])
    df["tgl_pendaftaran"] = pd.to_datetime(df["pendaftaran_tanggal"])
    df["tgl_rencana_turun"] = pd.to_datetime(df["rencana_turun_tanggal"])
    df["tgl_turun_aktual"] = pd.to_datetime(df["turun_aktual_tanggal"], errors="coerce")

    df["tahun"] = df["tgl_berangkat"].dt.year.astype(int)
    df["bulan"] = df["tgl_berangkat"].dt.month.astype(int)
    df["bulan_awal"] = df["tgl_berangkat"].dt.to_period("M").dt.to_timestamp()
    df["nama_bulan"] = df["bulan"].map(lambda m: BULAN_PANJANG[m - 1])
    df["nama_hari"] = df["tgl_berangkat"].dt.dayofweek.map(HARI_ID)
    df["kuartal"] = "K" + (((df["bulan"] - 1) // 3) + 1).astype(str)
    df["jam_berangkat"] = pd.to_numeric(
        df["waktu_berangkat"].astype("string").str.slice(0, 2), errors="coerce"
    )

    for c in ("jumlah_hari", "jumlah_anggota", "jumlah_bayar_per_orang", "total_bayar"):
        df[c] = pd.to_numeric(df[c], errors="coerce")

    df["selisih_hari"] = (df["tgl_turun_aktual"] - df["tgl_rencana_turun"]).dt.days
    df["is_molor"] = df["selisih_hari"] > 0
    df["punya_tanggal_aktual"] = df["tgl_turun_aktual"].notna()

    cal = load_calendar()
    cal_min = cal[["tanggal", "is_libur", "is_libur_nasional", "is_cuti_bersama",
                   "kategori_hari", "nama_libur"]].rename(columns={"tanggal": "tgl_berangkat"})
    df = df.merge(cal_min, on="tgl_berangkat", how="left")
    df["kategori_hari"] = df["kategori_hari"].fillna("Di luar kalender")
    df["is_libur"] = df["is_libur"].fillna(False).astype(bool)
    return df


def load_identities() -> pd.DataFrame:
    try:
        return _load_identities_cached()
    except DatabaseUnavailable as exc:
        _stop_db(exc)


@st.cache_data(ttl=CACHE_TTL, show_spinner=False)
def _load_identities_cached() -> pd.DataFrame:
    idf = _read_view_cached("V_IDENTITAS_PENDAKI")
    for c in ("pendaki_key", "pendakian_key", "nomor_hp", "nomor_hp_darurat"):
        idf[c] = idf[c].astype("string")
    idf["umur"] = pd.to_numeric(idf["umur"], errors="coerce")
    idf["urutan_anggota"] = pd.to_numeric(idf["urutan_anggota"], errors="coerce")
    idf["kelompok_umur"] = pd.cut(idf["umur"], bins=UMUR_BINS, labels=UMUR_LABELS)
    idf["hubungan_kontak_darurat"] = idf["hubungan_kontak_darurat"].fillna("Tidak diisi")

    hp = idf["nomor_hp"].fillna("").astype(str)
    hp_d = idf["nomor_hp_darurat"].fillna("").astype(str)
    idf["hp_valid"] = hp.str.match(r"^08\d+$") & hp_d.str.match(r"^08\d+$")
    idf["kontak_lengkap"] = (
        idf["nomor_hp"].notna()
        & idf["nomor_hp_darurat"].notna()
        & idf["nama_kontak_darurat"].notna()
        & idf["hubungan_kontak_darurat"].ne("Tidak diisi")
    )

    addr = idf["alamat"].fillna("").astype(str)
    has_city = addr.str.contains(",")
    city = addr.str.rsplit(",", n=1).str[-1].str.strip()
    idf["kota"] = np.where(has_city & city.ne(""), city, "Tidak diketahui")
    return idf


def load_joined() -> pd.DataFrame:
    """Keikutsertaan pendaki + konteks aktivitas pendakiannya (join pendakian_key)."""
    try:
        return _load_joined_cached()
    except DatabaseUnavailable as exc:
        _stop_db(exc)


@st.cache_data(ttl=CACHE_TTL, show_spinner=False)
def _load_joined_cached() -> pd.DataFrame:
    idf = _load_identities_cached()
    a = _load_activities_cached()[[
        "pendakian_key", "nama_jalur", "jenis_pendakian", "tujuan_pendakian",
        "tahun", "bulan", "tgl_berangkat", "nama_ketua",
    ]]
    return idf.merge(a, on="pendakian_key", how="left", validate="many_to_one")


def load_actual_monthly() -> pd.DataFrame:
    """Total rombongan dan pendapatan aktual per bulan x jalur (dari view MySQL)."""
    try:
        return _load_actual_monthly_cached()
    except DatabaseUnavailable as exc:
        _stop_db(exc)


@st.cache_data(ttl=CACHE_TTL, show_spinner=False)
def _load_actual_monthly_cached() -> pd.DataFrame:
    df = _read_sql(
        """
        SELECT DATE_FORMAT(berangkat_tanggal, '%Y-%m-01') AS bulan,
               nama_jalur,
               COUNT(*) AS rombongan,
               SUM(total_bayar) AS pendapatan
        FROM V_AKTIVITAS_PENDAKIAN
        GROUP BY DATE_FORMAT(berangkat_tanggal, '%Y-%m-01'), nama_jalur
        ORDER BY bulan, nama_jalur
        """,
        DB_CONFIG["database"],
    )
    df["bulan"] = pd.to_datetime(df["bulan"]).dt.normalize()
    for c in ("rombongan", "pendapatan"):
        df[c] = pd.to_numeric(df[c], errors="coerce")
    return df


# ---------------------------------------------------------------- hasil modeling
def _model_error(exc: Exception) -> DatabaseUnavailable:
    return DatabaseUnavailable(
        f"Data hasil modeling belum bisa dibaca dari database {MODEL_DB}: {exc}"
    )


def stop_model_error(exc: DatabaseUnavailable) -> None:
    """Tampilkan pesan jelas saat database hasil modeling belum siap."""
    st.error(str(exc))
    st.info(
        "Jalankan `modeling/run_modeling.py` dari folder `tubes` agar database "
        f"{MODEL_DB} dan keenam tabelnya terbentuk. Dashboard tidak memakai CSV "
        "sebagai cadangan. Setelah itu klik “Muat ulang data” di sidebar."
    )
    st.stop()


@st.cache_data(ttl=CACHE_TTL, show_spinner=False)
def load_model_metadata() -> pd.DataFrame:
    try:
        return _read_model_table("MODEL_METADATA")
    except DatabaseUnavailable as exc:
        raise _model_error(exc) from exc


@st.cache_data(ttl=CACHE_TTL, show_spinner=False)
def load_model_predictions_daily() -> pd.DataFrame:
    try:
        df = _read_model_table("MODEL_PREDIKSI_HARIAN", "tanggal, nama_jalur")
    except DatabaseUnavailable as exc:
        raise _model_error(exc) from exc
    df["tanggal"] = pd.to_datetime(df["tanggal"])
    df["bulan_awal"] = df["tanggal"].dt.to_period("M").dt.to_timestamp()
    df["tahun"] = df["tahun"].astype(int)
    df["bulan"] = df["bulan"].astype(int)
    df["prediksi_rombongan"] = pd.to_numeric(df["prediksi_rombongan"], errors="coerce")
    return df


@st.cache_data(ttl=CACHE_TTL, show_spinner=False)
def load_model_predictions_monthly() -> pd.DataFrame:
    try:
        df = _read_model_table("MODEL_PREDIKSI_BULANAN", "bulan, nama_jalur")
    except DatabaseUnavailable as exc:
        raise _model_error(exc) from exc
    df["bulan"] = pd.to_datetime(df["bulan"])
    df["tahun"] = df["tahun"].astype(int)
    df["bulan_num"] = df["bulan_num"].astype(int)
    for c in ("prediksi_pendapatan", "lower_pendapatan", "upper_pendapatan"):
        df[c] = pd.to_numeric(df[c], errors="coerce")
    return df


@st.cache_data(ttl=CACHE_TTL, show_spinner=False)
def load_model_evaluation() -> pd.DataFrame:
    try:
        df = _read_model_table("MODEL_EVALUASI")
    except DatabaseUnavailable as exc:
        raise _model_error(exc) from exc
    df["nilai"] = pd.to_numeric(df["nilai"], errors="coerce")
    return df


@st.cache_data(ttl=CACHE_TTL, show_spinner=False)
def load_model_summary() -> pd.DataFrame:
    try:
        df = _read_model_table("MODEL_RINGKASAN")
    except DatabaseUnavailable as exc:
        raise _model_error(exc) from exc
    for c in ("tahun",):
        df[c] = df[c].astype(int)
    for c in ("total", "rata_rata", "batas_bawah", "batas_atas"):
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="coerce")
    return df


@st.cache_data(ttl=CACHE_TTL, show_spinner=False)
def load_model_feature_importance() -> pd.DataFrame:
    try:
        return _read_model_table("MODEL_FITUR_PENTING", "model, urutan")
    except DatabaseUnavailable as exc:
        raise _model_error(exc) from exc


def safe_div(a, b, default=0.0) -> float:
    try:
        if b is None or pd.isna(b) or float(b) == 0:
            return default
        return float(a) / float(b)
    except (TypeError, ValueError, ZeroDivisionError):
        return default
