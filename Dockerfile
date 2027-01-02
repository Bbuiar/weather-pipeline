FROM python:3.14-slim
COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/uv

WORKDIR /app

COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-install-project

COPY extract.py transform.py ./

ENV PATH="/app/.venv/bin:$PATH"
CMD ["sh", "-c", "python extract.py && python transform.py"]