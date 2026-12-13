FROM python:3.13-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY config/ ./config/
COPY src/ ./src/
COPY tests/ ./tests/
COPY docs/ ./docs/
COPY README.md .

CMD ["python", "-m", "src.main"]
