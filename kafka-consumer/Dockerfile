# Use a lightweight Python base image
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Prevent buffering so logs appear immediately
ENV PYTHONUNBUFFERED=1

# Install system dependencies if needed (optional)
RUN apt-get update && apt-get install -y --no-install-recommends \
    netcat-traditional \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the consumer script
COPY consumer.py .

# Default environment variable (can be overridden in docker-compose.yml)
ENV LOG_LEVEL=INFO

RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

# Start the consumer
CMD ["python", "consumer.py"]
