FROM python:3.11-slim

WORKDIR /app
RUN apt-get update \
    && apt-get install -y --no-install-recommends ca-certificates curl libexpat1 \
    && rm -rf /var/lib/apt/lists/*
COPY requirements-prodes.txt ./
RUN python -m pip install --no-cache-dir -r requirements-prodes.txt && \
    python -c "import numpy, pyproj, rasterio, shapely, shapefile"

COPY pipeline.py ./
COPY src/ src/
ENTRYPOINT ["python", "-B", "pipeline.py", "--dados", "/dados"]
CMD ["--etapa", "prodes-tabular"]
