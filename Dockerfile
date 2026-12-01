FROM python:3.12-slim AS base
WORKDIR /app
ENV PYTHONUNBUFFERED=1 PATH="/app/.venv/bin:$PATH"

FROM base AS build
COPY --from=ghcr.io/astral-sh/uv:0.9.30 /uv /bin/uv
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=never
COPY pyproject.toml uv.lock README.md ./
RUN uv sync --frozen --no-dev --no-install-project
COPY src src
RUN uv sync --frozen --no-dev --no-editable

FROM build AS test
RUN uv sync --frozen
COPY . .
RUN useradd --create-home --uid 1000 app && chown -R app /app
USER 1000
CMD ["pytest"]

FROM base AS live
RUN useradd --create-home --uid 1000 app && mkdir data && chown app data
COPY --from=build /app/.venv .venv
USER 1000
ENTRYPOINT ["pharmacy-feeds"]
