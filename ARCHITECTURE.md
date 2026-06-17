# Architecture — S3 Data Lake Medallion

```mermaid
flowchart LR
    A[Source CSVs] --> B[S3 Bronze]
    B --> C[Glue Crawler]
    C --> D[Glue ETL]
    D --> E[S3 Silver]
    E --> F[Glue ETL]
    F --> G[S3 Gold]
    G --> H[Athena Queries]
```

## Components

- **Source CSVs** — Raw data files from upstream source systems
- **S3 Bronze** — Raw landing zone storing unmodified source data
- **Glue Crawler** — Discovers schema and registers tables in the Glue Catalog
- **Glue ETL** — Spark-based transformation jobs for cleaning and aggregation
- **S3 Silver** — Cleaned and conformed data stored as Parquet
- **S3 Gold** — Business-level aggregated datasets ready for consumption
- **Athena Queries** — Serverless SQL queries over Gold layer for analytics
