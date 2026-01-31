from __future__ import annotations

import csv
from pathlib import Path
from typing import Optional

import pandas as pd


COLUMN_ALIASES = {
    "factuur": "invoice_id",
    "blnaam": "supplier_name",
    "bllever_id": "supplier_id",
    "boekhpl_reknr": "gl_account",
    "boekhplnaamn": "gl_account_name",
    "btwcodes_btwcode": "vat_code",
    "btwcodeoms": "vat_description",
    "btwregimes_btwregime": "vat_regime",
    "omschr": "description",
    "bedragiv": "net_amount",
    "debet": "debit",
    "credit": "credit",
    "volgnr": "line_no",
    "blfactdat": "invoice_date",
}


def _detect_delimiter(path: Path) -> str:
    sample = path.read_text(encoding="utf-8", errors="ignore")[:4096]
    sniffer = csv.Sniffer()
    try:
        dialect = sniffer.sniff(sample, delimiters=["\t", ";", ","])
        return dialect.delimiter
    except csv.Error:
        return "\t"


def _normalize_columns(columns: list[str]) -> list[str]:
    normalized = []
    for col in columns:
        cleaned = col.strip().lower()
        normalized.append(COLUMN_ALIASES.get(cleaned, cleaned))
    return normalized


def _coerce_amount(series: pd.Series) -> pd.Series:
    cleaned = series.astype(str).str.replace(" ", "", regex=False)
    cleaned = cleaned.str.replace(",", ".", regex=False)
    return pd.to_numeric(cleaned, errors="coerce")


def load_adsolut_export(path: Path, delimiter: Optional[str] = None) -> pd.DataFrame:
    if delimiter is None:
        delimiter = _detect_delimiter(path)

    df = pd.read_csv(path, delimiter=delimiter, dtype=str)
    df.columns = _normalize_columns(list(df.columns))

    if "net_amount" in df.columns:
        df["net_amount"] = _coerce_amount(df["net_amount"])
    else:
        df["debit"] = _coerce_amount(df.get("debit", pd.Series(dtype=str)))
        df["credit"] = _coerce_amount(df.get("credit", pd.Series(dtype=str)))
        df["net_amount"] = df["debit"].fillna(0) - df["credit"].fillna(0)

    if "line_no" in df.columns:
        df["line_no"] = pd.to_numeric(df["line_no"], errors="coerce")

    return df
