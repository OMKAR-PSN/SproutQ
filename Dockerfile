FROM python:3.10-slim

WORKDIR /app

# Install system dependencies needed for some Python packages (like PuLP/CBC)
RUN apt-get update && apt-get install -y coinor-cbc && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY src/ ./src/

EXPOSE 8000

CMD ["uvicorn", "src.api:app", "--host", "0.0.0.0", "--port", "8000"]
