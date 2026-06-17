# Official Playwright image ships Python + all three browsers + OS deps preinstalled,
# pinned to the same Playwright version as requirements.txt for reproducibility.
FROM mcr.microsoft.com/playwright/python:v1.49.1-jammy

WORKDIR /app

# Install Python deps first to maximise Docker layer caching.
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Copy the framework source and tests.
COPY . .

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    HEADLESS=true

# Default: run the smoke gate. Override at `docker run` / compose for other suites.
CMD ["pytest", "-m", "smoke"]
