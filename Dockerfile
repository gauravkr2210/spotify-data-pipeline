
# Base Python image
FROM python:3.13.3-slim

# Python environment configuration
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Application working directory
WORKDIR /app

# Install application dependencies
COPY requirements-docker.txt .

RUN python -m pip install --no-cache-dir \
    -r requirements-docker.txt

# Copy project source code
COPY src ./src
COPY backend ./backend
COPY sql ./sql

# Create non-root application user
RUN useradd --create-home appuser \
    && mkdir -p /app/logs \
    && chown -R appuser:appuser /app

# Run application as non-root user
USER appuser

# Application port
EXPOSE 8000

# Container health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=20s --retries=3 \
    CMD python -c "import urllib.request,json; r=json.load(urllib.request.urlopen('http://127.0.0.1:8000/health',timeout=5)); assert r.get('status')=='healthy' and r.get('database')=='connected'"

# Start FastAPI application
CMD ["python", "-m", "uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]
