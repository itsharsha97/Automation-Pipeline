# API Data Extraction Pipeline

A production-minded Python ETL project that extracts data from multiple public REST APIs, transforms the responses into analytics-friendly records, and loads them into PostgreSQL.

The pipeline uses real public APIs that do not require API keys:

- REST Countries for country reference data
- CoinGecko markets for cryptocurrency market snapshots
- Open-Meteo for daily weather observations

## Architecture

```text
REST APIs -> extractors -> transforms -> PostgreSQL loader -> analytics tables
```

The loader creates these tables automatically:

- `etl_runs`
- `api_extract_log`
- `countries`
- `crypto_markets`
- `weather_observations`

## Quick Start

1. Create the environment file:

   ```powershell
   Copy-Item .env.example .env
   ```

2. Start PostgreSQL:

   ```powershell
   docker compose up -d postgres
   ```

3. Install dependencies:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -e ".[dev]"
   ```

4. Run the pipeline:

   ```powershell
   python -m api_data_pipeline run
   ```

5. Query the loaded data:

   ```powershell
   docker compose exec postgres psql -U pipeline -d api_data -c "select source, status, records_loaded from api_extract_log order by id desc;"
   ```

## CLI

```powershell
python -m api_data_pipeline run
python -m api_data_pipeline run --source countries
python -m api_data_pipeline run --source crypto
python -m api_data_pipeline run --source weather
```

## Configuration

Configuration is read from environment variables or `.env`.

| Variable | Description |
| --- | --- |
| `DATABASE_URL` | SQLAlchemy PostgreSQL connection string |
| `API_TIMEOUT_SECONDS` | REST API request timeout |
| `WEATHER_LOCATIONS` | Comma-separated `name:lat:lon` entries |
| `COIN_IDS` | Comma-separated CoinGecko coin ids |
| `VS_CURRENCY` | Market currency for CoinGecko |
| `LOG_LEVEL` | Python logging level |

## Development

Run checks:

```powershell
pytest
ruff check .
```

The tests focus on transformation behavior and CLI wiring so the project can be validated without network or database access.

## Railway Deployment

This repository includes a `Dockerfile` and `railway.json` so Railway does not need to infer a build image.

1. Push the repository to GitHub.
2. Create a Railway project from the GitHub repository.
3. Add a Railway PostgreSQL database.
4. Set `DATABASE_URL` on the app service to the Railway PostgreSQL connection string.
5. Set any optional variables from `.env.example`.
6. Deploy the service.

The Railway command is:

```bash
python -m api_data_pipeline
```

For recurring runs, configure the service as a Railway cron job and keep the same command.
