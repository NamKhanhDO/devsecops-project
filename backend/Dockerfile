# backend/Dockerfile
FROM python:3.9-slim

# VULNERABILITY: Running as Root (Default behavior)
WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .

# Expose the API port
EXPOSE 5001

CMD ["python", "app.py"]
