# End-to-End Earthquake & Weather Data Pipeline (Databricks Medallion Architecture)

## Overview
An end-to-end data engineering pipeline that ingests real-time seismic activity from the **USGS Earthquake API** and localized meteorological observations from the **Open-Meteo API**, processes them through a **Bronze → Silver → Gold** Delta Lake architecture in Databricks Unity Catalog, and surfaces insights via an interactive AI/BI Dashboard.

## Architecture Flow
1. **Ingestion (`src/ingest.py`):** Fetches GeoJSON earthquake feeds and weather JSON snapshots into a local landing zone, then stages them in a Databricks Unity Catalog Volume (`/Volumes/workspace/default/earthquake_data/`).
2. **Bronze Layer (`bronze_earthquakes`, `bronze_weather`):** Preserves raw payloads with ingestion timestamps and source file lineage metadata.
3. **Silver Layer (`silver_earthquakes`, `silver_weather`):** Flattens nested GeoJSON/JSON structs, standardizes UTC timestamps, maps WMO weather codes to human-readable conditions, and deduplicates records using Spark window functions.
4. **Gold Star Schema (`gold_fact_earthquakes`, `gold_dim_date`, `gold_dim_location`, `gold_dim_weather`):** Models 259 seismic events across date, location, and weather dimensions for low-latency BI querying.

## Repository Structure
```text
Earthquake_Weather_Project/
├── src/          # Python ingestion script & Databricks pipeline notebook
├── sql/          # Gold layer analytical & dashboard queries
├── docs/         # Architecture diagrams & dashboard screenshots
├── landing_zone/ # Local raw JSON/GeoJSON staging directory
├── requirements.txt
└── README.md