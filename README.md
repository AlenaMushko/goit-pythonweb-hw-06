# goit-pythonweb-hw-06

SQLAlchemy practice project with PostgreSQL, Docker Compose, and Poetry.

## Prerequisites

- Docker Desktop (or Docker Engine with Compose plugin)
- Python 3.12+
- Poetry 2.x

## Before Running

1. Create a local environment file:

```bash
cp .env.example .env
```

2. If you changed dependencies in `pyproject.toml`, regenerate `poetry.lock`:

```bash
poetry lock
```

This step is important before Docker build, otherwise `poetry install` inside the image may fail.

## Run with Docker Compose

Build images:

```bash
docker compose build
```

Start services in background:

```bash
docker compose up -d
```

Check status:

```bash
docker compose ps
```

View logs:

```bash
docker compose logs -f
```

Stop services:

```bash
docker compose down
```

## Run Main Script with Poetry (Locally)

Install dependencies locally:

```bash
poetry install
```

Run the application:

```bash
poetry run python main.py
```

## Typical Command Order

```bash
cp .env.example .env
poetry lock
docker compose build
docker compose up -d
poetry run python main.py
```
