FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy and install Python dependencies first (layer caching)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY app/ ./app/
COPY frontend/ ./frontend/
COPY run.py .

# Create a non-root user and switch to it
RUN useradd -m -u 1000 ranch && chown -R ranch:ranch /app
USER ranch

# Expose the port uvicorn will listen on
EXPOSE 8000

# Start the server
CMD ["python", "run.py"]