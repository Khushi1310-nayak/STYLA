# STYLA — single combined container (web UI + API behind one URL).
# Works on Google Cloud Run (free tier) and Hugging Face Spaces (free CPU).

FROM node:22-slim AS web-build
WORKDIR /web
COPY web/package.json web/package-lock.json ./
RUN npm ci
COPY web ./
RUN npm run build

FROM python:3.12-slim AS runtime
ENV PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    NODE_ENV=production \
    STYLA_API_URL=http://127.0.0.1:8000

# Node.js (for the Next.js standalone server) - Debian's nodejs satisfies Next 15.
RUN apt-get update && apt-get install -y --no-install-recommends nodejs \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY pyproject.toml ./
COPY styla ./styla
RUN pip install .

COPY --from=web-build /web/.next/standalone ./web
COPY --from=web-build /web/.next/static ./web/.next/static
COPY --from=web-build /web/public ./web/public
COPY entrypoint.sh ./entrypoint.sh

RUN mkdir -p uploads \
    && useradd --create-home appuser \
    && chmod +x entrypoint.sh \
    && chown -R appuser:appuser /app
USER appuser

EXPOSE 8080
CMD ["./entrypoint.sh"]
