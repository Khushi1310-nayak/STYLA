FROM python:3.12-slim

WORKDIR /app

ENV PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

COPY pyproject.toml ./
COPY styla ./styla
RUN pip install .

RUN mkdir -p uploads && useradd --create-home appuser && chown -R appuser:appuser /app
USER appuser

EXPOSE 8080
CMD ["sh", "-c", "uvicorn styla.api.app:build_default_app --factory --host 0.0.0.0 --port ${PORT:-8080}"]
