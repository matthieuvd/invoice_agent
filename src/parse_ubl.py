from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Optional


try:
    from lxml import etree
except ImportError:  # pragma: no cover - fallback when lxml is missing
    etree = None

import xml.etree.ElementTree as ET


@dataclass
class UBLInvoiceHeader:
    invoice_id: Optional[str]
    issue_date: Optional[str]
    supplier_name: Optional[str]
    supplier_vat: Optional[str]
    payable_amount: Optional[str]
    source_file: str


TARGET_FIELDS = {
    "invoice_id": ["ID"],
    "issue_date": ["IssueDate"],
    "supplier_name": ["AccountingSupplierParty/Party/PartyName/Name"],
    "supplier_vat": ["AccountingSupplierParty/Party/PartyTaxScheme/CompanyID"],
    "payable_amount": ["LegalMonetaryTotal/PayableAmount"],
}


def _get_text_lxml(root: "etree._Element", path_parts: list[str]) -> Optional[str]:
    xpath = "./" + "/".join(
        f"*[local-name()='{part}']" for part in path_parts if part
    )
    result = root.xpath(xpath)
    if not result:
        return None
    text = result[0].text
    return text.strip() if text else None


def _get_text_etree(root: ET.Element, path_parts: list[str]) -> Optional[str]:
    current = root
    for part in path_parts:
        if part == "":
            continue
        match = None
        for child in current:
            if child.tag.endswith(part):
                match = child
                break
        if match is None:
            return None
        current = match
    text = current.text
    return text.strip() if text else None


def _parse_single_file(path: Path) -> UBLInvoiceHeader:
    if etree is not None:
        root = etree.parse(str(path)).getroot()
        getter = _get_text_lxml
    else:
        root = ET.parse(path).getroot()
        getter = _get_text_etree

    def get_value(key: str) -> Optional[str]:
        path_parts = TARGET_FIELDS[key][0].split("/")
        return getter(root, path_parts)

    return UBLInvoiceHeader(
        invoice_id=get_value("invoice_id"),
        issue_date=get_value("issue_date"),
        supplier_name=get_value("supplier_name"),
        supplier_vat=get_value("supplier_vat"),
        payable_amount=get_value("payable_amount"),
        source_file=path.name,
    )


def parse_ubl_directory(xml_dir: Path) -> list[UBLInvoiceHeader]:
    headers: list[UBLInvoiceHeader] = []
    for path in sorted(xml_dir.glob("*.xml")):
        headers.append(_parse_single_file(path))
    return headers


def headers_to_records(headers: Iterable[UBLInvoiceHeader]) -> list[dict]:
    return [
        {
            "invoice_id": header.invoice_id,
            "issue_date": header.issue_date,
            "supplier_name": header.supplier_name,
            "supplier_vat": header.supplier_vat,
            "payable_amount": header.payable_amount,
            "source_file": header.source_file,
        }
        for header in headers
    ]
