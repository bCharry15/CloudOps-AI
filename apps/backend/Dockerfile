# Stage 1: Build the application
FROM python:3.12-slim AS builder

ENV VIRTUAL_ENV=/opt/venv
ENV PATH="/opt/venv/bin:$PATH"

WORKDIR /build

RUN python -m venv /opt/venv

COPY pyproject.toml .
COPY src/ ./src/

RUN pip install --no-cache-dir .


# Stage 2: Run automated tests
FROM builder AS test

COPY tests/ ./tests/

RUN pip install --no-cache-dir ".[dev]"

RUN python -m pytest -v


# Stage 3: Production runtime
FROM python:3.12-slim AS runtime

ENV VIRTUAL_ENV=/opt/venv
ENV PATH="/opt/venv/bin:$PATH"
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

RUN groupadd --system --gid 10001 cloudops \
    && useradd --system --uid 10001 \
    --gid cloudops --no-create-home cloudops

COPY --from=builder /opt/venv /opt/venv

USER cloudops

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s \
    --start-period=10s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health/live', timeout=3)"

CMD ["python", "-m", "uvicorn", "cloudops.main:app", "--host", "0.0.0.0", "--port", "8000"]

# Stage 4: Install migration dependencies
FROM builder AS migration-builder

RUN pip install --no-cache-dir ".[migration]"


# Stage 5: Database migration runtime
FROM runtime AS migration

COPY --from=migration-builder /opt/venv /opt/venv

COPY alembic.ini ./alembic.ini
COPY migrations/ ./migrations/

HEALTHCHECK NONE

CMD ["alembic", "upgrade", "head"]