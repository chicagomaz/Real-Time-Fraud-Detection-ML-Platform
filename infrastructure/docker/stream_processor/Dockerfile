FROM python:3.9-slim

RUN groupadd -r appuser && useradd -r -g appuser appuser

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY streaming/ ./streaming/

RUN chown -R appuser:appuser /app
USER appuser

CMD ["python", "-m", "streaming.producers.transaction_generator"]
