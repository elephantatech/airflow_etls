# Changelog

## [0.2.0] - 2026-03-02

### Changed

- **Toolchain**: Replaced pip + `requirements.txt` / `dev-requirements.txt` with uv + `pyproject.toml`
- **Linting/Formatting**: Replaced black + flake8 with ruff (line-length 88, py312 target, `E`/`W`/`F`/`I`/`UP`/`AIR` rules)
- **Pre-commit**: Swapped black + flake8 hooks for `ruff check --fix` and `ruff-format` from `astral-sh/ruff-pre-commit`
- **Airflow 3.x upgrade**:
  - `from airflow import DAG, Dataset` → `from airflow.sdk import DAG, Asset`
  - `from airflow.operators.python import PythonOperator` → `from airflow.providers.standard.operators.python import PythonOperator`
  - `Dataset` renamed to `Asset` throughout
  - `schedule_interval=` replaced with `schedule=`
- **Pandas 3.x compatibility**: Wrapped `pd.read_json()` string arguments with `io.StringIO()` (pandas 3.x no longer accepts raw JSON strings)
- **Docker**: Base image `apache/airflow:2.8.1` → `apache/airflow:3.0.1-python3.12`; `airflow db init` → `airflow db migrate`
- **Tests**: Complete rewrite with proper `mock_ti` fixture backed by a dict, correct import paths (`from dags.jsonplaceholder_dag import ...`), and structured test classes

### Added

- `pyproject.toml` with project metadata, dependencies, ruff config, and pytest config
- `uv.lock` for reproducible dependency resolution
- `requirements-docker.txt` exported via `uv export --no-dev --no-hashes`
- Test cases: `TestExtractData` (success + API error), `TestTransformData` (correct DataFrame + empty input), `TestLoadData` (CSV write + directory creation), `TestDagStructure` (DAG loads, task count, dependencies)

### Removed

- `requirements.txt` and `dev-requirements.txt` (replaced by `pyproject.toml`)
- black and flake8 dependencies (replaced by ruff)

## [0.1.0] - 2025-03-14

### Added

- Initial project setup with Airflow 2.8.1
- JSONPlaceholder ETL pipeline DAG (extract, transform, load)
- Docker Compose configuration with Postgres, Redis, Celery executor
- Pre-commit hooks with black and flake8
