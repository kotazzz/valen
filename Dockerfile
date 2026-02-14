# Use Python 3.13 slim image
FROM python:3.13-slim

# Set working directory
WORKDIR /app

# Install uv package manager
RUN pip install --no-cache-dir uv

# Copy dependency files
COPY pyproject.toml uv.lock ./

# Sync dependencies with uv
RUN uv sync --frozen

# Copy bot source code
COPY bot/ ./bot/

# Create data directory (will be mounted as volume)
RUN mkdir -p /app/data/uploads

# Set environment
ENV PYTHONUNBUFFERED=1

# Run the bot
CMD ["uv", "run", "python", "-m", "bot"]
