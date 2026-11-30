FROM python:3.12-slim-bookworm

WORKDIR /app
ENV PYTHONUNBUFFERED=1 \
    PLAYWRIGHT_BROWSERS_PATH=/opt/playwright

# Install the same distributable package tested by CI, including design modules.
# Proxy values can be passed using Docker's standard build proxy arguments.
#
# Playwright's bundled Node needs libatomic.so.1 *before* `install --with-deps`
# can run; otherwise the driver exits 127 and apt deps never get installed (#140).
COPY pyproject.toml README.md LICENSE lanhu_mcp_server.py ./
COPY lanhu_design ./lanhu_design
RUN apt-get update \
    && apt-get install -y --no-install-recommends libatomic1 \
    && pip install --no-cache-dir . \
    && python -m playwright install --with-deps chromium \
    && mkdir -p /app/data /app/logs \
    && rm -rf /var/lib/apt/lists/*

EXPOSE 8000
CMD ["lanhu-mcp", "--transport", "http", "--host", "0.0.0.0"]
