# S3 Data Lake — Medallion Architecture

Full medallion (bronze → silver → gold) data lake on AWS for UK motor insurance data. Processes 2M+ records through three quality layers using AWS Glue (PySpark), with data catalogued in Glue and queryable via Athena.

## The Problem

Raw insurance data arrives with:
- ~2% null/empty values
- ~1% corrupted strings (wrong case, extra whitespace, reversed text)
- ~3% mixed date formats (YYYY-MM-DD vs DD/MM/YYYY vs DD-MM-YYYY)
- ~0.5% duplicate rows
- ~0.5% negative claim amounts
- ~0.3% future-dated claims (impossible dates)

The medallion pattern cleans this progressively rather than in one big transformation.

## Layers

| Layer | Purpose | Format | Location |
|-------|---------|--------|----------|
| Bronze | Raw ingestion, append-only | CSV (partitioned by ingestion_date) | `s3://bucket/bronze/` |
| Silver | Cleaned, typed, deduplicated | Parquet | `s3://bucket/silver/` |
| Gold | Business aggregates, joined | Parquet | `s3://bucket/gold/` |

## Data Flow

```
generate_data.py          S3 Upload             Glue Job
┌────────────────┐       ┌──────────┐       ┌────────────────────┐
│ 500K customers │──────▶│  bronze/ │──────▶│ bronze-to-silver   │
│ 500K policies  │       │  (CSV)   │       │ • dropDuplicates   │
│ 1M claims      │       └──────────┘       │ • trim/cast        │
└────────────────┘                          │ • filter negatives │
                                            │ • parse dates      │
                                            └────────┬───────────┘
                                                     │
                                                     ▼
                                              ┌──────────┐
                                              │  silver/ │
                                              │(Parquet) │
                                              └──────────┘
                                                     │
                                                     ▼
                                              ┌──────────┐
                                              │  gold/   │  (aggregated views)
                                              └──────────┘
```

## Files

```
├── scripts/
│   └── generate_data.py       # Creates 2M rows with intentional quality issues
├── glue_jobs/
│   └── bronze_to_silver.py    # AWS Glue PySpark job (dedup, clean, cast, filter)
├── sample_data/               # 10-row samples of each entity
└── docs/
    └── naming_conventions.md
```

## Glue Job — What It Does

The `bronze_to_silver.py` Glue job processes three tables (claims, policies, customers):

1. **Deduplicate** on primary key
2. **Filter** null PKs
3. **Trim** whitespace from all string columns
4. **Cast** to proper types (dates, ints, doubles)
5. **Filter** business rule violations (negative amounts, future dates)
6. **Write** as Parquet to silver layer

## Running the Generator

```bash
pip install -r requirements.txt  # just csv/random from stdlib
python scripts/generate_data.py
```

This produces ~220MB of CSV files with realistic UK insurance data.

## Querying with Athena

Once Glue crawler runs on silver/:

```sql
SELECT claim_type, COUNT(*) as claims, SUM(claim_amount) as total
FROM silver_claims
WHERE status = 'Settled'
GROUP BY claim_type
ORDER BY total DESC;
```

## Tech

- AWS Glue (PySpark 3.x)
- AWS S3
- AWS Athena
- AWS Glue Data Catalog
- Python 3.12 (data generation)
