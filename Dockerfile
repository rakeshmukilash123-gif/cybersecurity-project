FROM python:3.11-slim

WORKDIR /app
COPY src/ ./src/
COPY examples/ ./examples/
COPY scripts/ ./scripts/

ENTRYPOINT ["python", "src/main.py"]
CMD ["--help"]
