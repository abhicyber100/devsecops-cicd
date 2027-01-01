
# Stage 1: Install application dependencies
FROM cgr.dev/chainguard/python:latest-dev AS builder

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

RUN python -m venv --without-pip /app/venv

COPY requirements.txt .

RUN pip --python /app/venv/bin/python install --no-cache-dir -r requirements.txt


# Stage 2: Minimal production image
FROM cgr.dev/chainguard/python:latest

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PATH="/app/venv/bin:$PATH"

WORKDIR /app

COPY --from=builder /app/venv /app/venv
COPY --chown=nonroot:nonroot ./app ./app
COPY --chown=nonroot:nonroot ./knowledge ./knowledge

EXPOSE 8000

ENTRYPOINT ["/app/venv/bin/python"]
CMD ["-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
