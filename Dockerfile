FROM python:3.12-slim

WORKDIR /app

ENV VIRTUAL_ENV="/opt/venv"
ENV UV_PROJECT_ENVIRONMENT="/opt/venv"
ENV PATH="/opt/venv/bin:$PATH"

COPY pyproject.toml uv.lock* ./

RUN python -m venv /opt/venv && pip install --no-cache-dir uv && uv sync --frozen --no-install-project

COPY . /app

CMD ["uvicorn", "src.api.main:app", "--host", "0.0.0.0", "--port", "8001"]