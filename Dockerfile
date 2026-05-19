FROM python:3.12-slim

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    postgresql-client \
    libpq-dev \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

COPY pyproject.toml uv.lock* ./

RUN pip install --no-cache-dir uv && uv pip install --system -r pyproject.toml

COPY . /app

CMD ["uvicorn", "src.api.main:app", "--host", "0.0.0.0", "--port", "8001"]