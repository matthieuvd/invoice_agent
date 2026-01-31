# Invoice Agent Pipeline

Local, reproducible data pipeline to match UBL XML invoice headers with Adsolut booking lines.

## Requirements

- Python 3.10+
- `pandas`
- `pyarrow`
- `lxml` (optional; the parser falls back to the standard library)

Install dependencies:

```bash
pip install pandas pyarrow lxml
```

## Data Layout

```
invoice-agent/
  data/
    raw/
      xml/
      pdf/
      adsolut_export/
        ads-aanverdagboek.csv
    processed/
      matched/
      logs/
```

## Run

```bash
python main.py --base-dir /path/to/invoice-agent
```

Optional overrides:

```bash
python main.py \
  --base-dir /path/to/invoice-agent \
  --adsolut-path /path/to/ads-aanverdagboek.csv \
  --xml-dir /path/to/xml \
  --delimiter ';'
```

## Outputs

- `data/processed/matched/training_lines.parquet`
- `data/processed/logs/match_log.csv`

Match statuses:

- `MATCH_OK`
- `MATCH_INVOICE_ID_ONLY`
- `NO_MATCH`
- `AMBIGUOUS`
