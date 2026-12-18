FROM ghcr.io/astral-sh/uv:0.13.7@sha256:96f40d3904aad8d0bd010539001d36c8e2188b981e1334471a90c4a1d93bb490 AS uv

FROM python:3.13-slim-bookworm@sha256:f0fa218d5b06f9b9235024fa061cde2cb141f726de52134471053d2d9b5324a3 AS base
COPY --from=uv /uv /usr/local/bin/uv
WORKDIR /app
ENV PATH="/app/.venv/bin:$PATH" \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1
COPY pyproject.toml uv.lock ./

FROM base AS test
RUN uv sync --locked
COPY . /app
USER 10001:10001
CMD ["python", "-m", "pytest", "-q", "-p", "no:cacheprovider"]

FROM base AS runtime
RUN uv sync --locked --no-dev
COPY alembic.ini ./
COPY geoapi ./geoapi
COPY migrations ./migrations
COPY benchmark ./benchmark
USER 10001:10001
EXPOSE 8000
CMD ["uvicorn", "geoapi.main:app", "--host", "0.0.0.0", "--port", "8000"]
