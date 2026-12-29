# -*- coding: utf-8 -*-
"""Format angka, persen, dan rupiah gaya Indonesia."""
from __future__ import annotations

import math

import pandas as pd


def _is_missing(v) -> bool:
    if v is None:
        return True
    try:
        return bool(pd.isna(v))
    except (TypeError, ValueError):
        return False


def fmt_int(v) -> str:
    if _is_missing(v):
        return "—"
    return f"{int(round(float(v))):,}".replace(",", ".")


def fmt_dec(v, digits: int = 1) -> str:
    if _is_missing(v):
        return "—"
    s = f"{float(v):,.{digits}f}"
    return s.replace(",", "_").replace(".", ",").replace("_", ".")


def fmt_pct(v, digits: int = 1) -> str:
    if _is_missing(v):
        return "—"
    return fmt_dec(v, digits) + "%"


def fmt_rp(v) -> str:
    if _is_missing(v):
        return "—"
    return "Rp " + fmt_int(v)


def fmt_rp_short(v) -> str:
    if _is_missing(v):
        return "—"
    v = float(v)
    if abs(v) >= 1e12:
        return "Rp " + fmt_dec(v / 1e12, 2) + " T"
    if abs(v) >= 1e9:
        return "Rp " + fmt_dec(v / 1e9, 2) + " M"
    if abs(v) >= 1e6:
        return "Rp " + fmt_dec(v / 1e6, 1) + " jt"
    return "Rp " + fmt_int(v)


def fmt_rp_axis(v) -> str:
    if _is_missing(v):
        return ""
    v = float(v)
    if v == 0:
        return "0"
    if abs(v) >= 1e9:
        return fmt_dec(v / 1e9, 1).replace(",0", "") + " M"
    if abs(v) >= 1e6:
        return fmt_dec(v / 1e6, 0) + " jt"
    if abs(v) >= 1e3:
        return fmt_dec(v / 1e3, 0) + " rb"
    return fmt_int(v)


def nice_ticks(max_value: float, count: int = 5) -> list[float]:
    """Tick bulat 0..max untuk sumbu angka."""
    if _is_missing(max_value) or max_value <= 0:
        return [0]
    raw = float(max_value) / max(count, 1)
    exp = math.floor(math.log10(raw)) if raw > 0 else 0
    base = 10 ** exp
    for m in (1, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10):
        step = m * base
        if step >= raw:
            break
    top = math.ceil(float(max_value) / step) * step
    n = int(round(top / step))
    return [step * i for i in range(n + 1)]
