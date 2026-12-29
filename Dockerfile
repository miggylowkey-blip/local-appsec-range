FROM python:3.12-slim

WORKDIR /app
RUN useradd --create-home --uid 10001 appuser \
    && mkdir -p /data \
    && chown appuser:appuser /data
COPY pyproject.toml README.md LICENSE ./
COPY src ./src
RUN pip install --no-cache-dir .
USER appuser
EXPOSE 8088
ENV APPSEC_ALLOW_CONTAINER_BIND=1
CMD ["appsec-range", "--host", "0.0.0.0", "--port", "8088", "--db", "/data/lab.sqlite"]
