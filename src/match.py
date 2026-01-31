from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Optional

import pandas as pd


@dataclass
class MatchResult:
    invoice_id: str
    status: str
    header_index: Optional[int]


def _normalize_text(value: Optional[str]) -> Optional[str]:
    if value is None:
        return None
    cleaned = "".join(ch for ch in value.strip().lower() if ch.isalnum())
    return cleaned or None


def match_invoices(
    adsolut_df: pd.DataFrame, headers_df: pd.DataFrame
) -> tuple[pd.DataFrame, pd.DataFrame]:
    header_records = headers_df.copy()
    header_records["_supplier_name_norm"] = header_records["supplier_name"].apply(
        _normalize_text
    )
    header_records["_supplier_vat_norm"] = header_records["supplier_vat"].apply(
        _normalize_text
    )

    adsolut_df = adsolut_df.copy()
    adsolut_df["_supplier_name_norm"] = adsolut_df.get("supplier_name").apply(
        _normalize_text
    )

    matches: list[MatchResult] = []
    training_lines: list[dict] = []

    grouped = adsolut_df.groupby("invoice_id", dropna=False)
    for invoice_id, group in grouped:
        if pd.isna(invoice_id):
            continue
        header_candidates = header_records[
            header_records["invoice_id"] == str(invoice_id)
        ]
        if header_candidates.empty:
            matches.append(MatchResult(str(invoice_id), "NO_MATCH", None))
            continue

        selected = None
        status = "MATCH_INVOICE_ID_ONLY"
        if len(header_candidates) == 1:
            selected = header_candidates.index[0]
            header = header_candidates.iloc[0]
            if _supplier_matches(header, group):
                status = "MATCH_OK"
        else:
            filtered = header_candidates[header_candidates.apply(
                lambda row: _supplier_matches(row, group), axis=1
            )]
            if len(filtered) == 1:
                selected = filtered.index[0]
                status = "MATCH_OK"
            elif len(filtered) > 1:
                matches.append(MatchResult(str(invoice_id), "AMBIGUOUS", None))
                continue
            else:
                matches.append(MatchResult(str(invoice_id), "AMBIGUOUS", None))
                continue

        matches.append(MatchResult(str(invoice_id), status, selected))
        if selected is None:
            continue

        supplier_name = group.get("supplier_name").iloc[0] if "supplier_name" in group else None
        supplier_id = group.get("supplier_id").iloc[0] if "supplier_id" in group else None

        for _, row in group.iterrows():
            training_lines.append(
                {
                    "invoice_id": str(invoice_id),
                    "line_no": row.get("line_no"),
                    "description": row.get("description"),
                    "net_amount": row.get("net_amount"),
                    "gl_account": row.get("gl_account"),
                    "vat_code": row.get("vat_code"),
                    "supplier_name": supplier_name,
                    "supplier_id": supplier_id,
                }
            )

    match_log = pd.DataFrame(
        [
            {"invoice_id": result.invoice_id, "status": result.status}
            for result in matches
        ]
    )
    training_df = pd.DataFrame(training_lines)
    return training_df, match_log


def _supplier_matches(header_row: pd.Series, group: pd.DataFrame) -> bool:
    header_name = header_row.get("_supplier_name_norm")
    header_vat = header_row.get("_supplier_vat_norm")

    if header_name is None and header_vat is None:
        return True

    group_name = group.get("_supplier_name_norm").iloc[0]
    if header_name and group_name and header_name in group_name:
        return True

    return False
