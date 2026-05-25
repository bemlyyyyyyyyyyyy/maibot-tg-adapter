FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy source
COPY src/ ./src/
COPY main.py .
COPY template/ ./template/

# Default config (override via volume mount)
RUN cp template/template_config.toml config.toml 2>/dev/null || true

# Run
CMD ["python", "main.py"]
