FROM python:3.12-slim

WORKDIR /app
COPY pwcheck/ ./pwcheck/

RUN useradd --create-home appuser
USER appuser

ENTRYPOINT ["python", "-m", "pwcheck.cli"]
