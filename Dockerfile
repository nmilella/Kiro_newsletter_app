FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create directories for data and PDFs
RUN mkdir -p /app/data /app/pdfs

# Create non-root user
RUN useradd -m -u 1000 newsletter && chown -R newsletter:newsletter /app
USER newsletter

# Expose Streamlit port
EXPOSE 8501

# Health check to verify Streamlit is running
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
  CMD python -c "import requests; requests.get('http://localhost:8501/_stcore/health')" || exit 1

# Run application
CMD ["streamlit", "run", "main.py", "--server.port=8501", "--server.address=0.0.0.0"]
