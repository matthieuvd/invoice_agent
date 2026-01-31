from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from src.config import PipelineConfig
from src.load_adsolut import load_adsolut_export
from src.match import match_invoices
from src.parse_ubl import headers_to_records, parse_ubl_directory


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Match UBL invoices to Adsolut lines.")
    parser.add_argument(
        "--base-dir",
        type=Path,
        default=Path("."),
        help="Base directory for the project (defaults to current directory).",
    )
    parser.add_argument(
        "--adsolut-path",
        type=Path,
        default=None,
        help="Optional path to Adsolut export CSV. Defaults to data/raw/adsolut_export/ads-aanverdagboek.csv",
    )
    parser.add_argument(
        "--xml-dir",
        type=Path,
        default=None,
        help="Optional path to directory with UBL XML files. Defaults to data/raw/xml",
    )
    parser.add_argument(
        "--delimiter",
        type=str,
        default=None,
        help="Override delimiter for Adsolut export (auto-detect if omitted).",
    )
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    config = PipelineConfig(base_dir=args.base_dir.resolve())
    adsolut_path = args.adsolut_path or config.adsolut_export_path
    xml_dir = args.xml_dir or config.xml_dir

    config.matched_dir.mkdir(parents=True, exist_ok=True)
    config.logs_dir.mkdir(parents=True, exist_ok=True)

    headers = parse_ubl_directory(xml_dir)
    headers_df = pd.DataFrame(headers_to_records(headers))

    adsolut_df = load_adsolut_export(adsolut_path, delimiter=args.delimiter)

    training_df, match_log = match_invoices(adsolut_df, headers_df)

    training_path = config.matched_dir / "training_lines.parquet"
    log_path = config.logs_dir / "match_log.csv"

    training_df.to_parquet(training_path, index=False)
    match_log.to_csv(log_path, index=False)

    print(f"Wrote {len(training_df)} training lines to {training_path}")
    print(f"Wrote match log to {log_path}")


if __name__ == "__main__":
    main()
