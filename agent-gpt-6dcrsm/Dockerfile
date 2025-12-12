# 6dCRSM AgentGPT Docker Image
# Sovereign autonomous agent with AURA/AIDEN dual-channel architecture

FROM python:3.11-slim

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# Physical constants (immutable)
ENV LAMBDA_PHI="2.176435e-8" \
    THETA_LOCK="51.843" \
    PHI_THRESHOLD="0.7734" \
    GAMMA_FIXED="0.092"

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY backend/ ./backend/
COPY runtime/ ./runtime/
COPY sentinels/ ./sentinels/
COPY organisms/ ./organisms/
COPY main.py .

# Create non-root user
RUN useradd -m -u 1000 agent && chown -R agent:agent /app
USER agent

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import httpx; httpx.get('http://localhost:8000/status')" || exit 1

# Run the application
CMD ["python", "main.py"]
