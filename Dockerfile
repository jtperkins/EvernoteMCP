FROM python:3.11-slim

WORKDIR /app

# Copy files needed for install
COPY pyproject.toml README.md ./
COPY src/ src/

# Install package
RUN pip install --no-cache-dir .

ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=/app/src

# MCP servers use stdio transport
ENTRYPOINT ["python", "-m", "evernote_mcp.server"]
