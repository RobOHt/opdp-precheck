# syntax=docker/dockerfile:1
# One image for the API, the workers, beat and the bootstrap job; the command picks the role.
# Build from the repository root:  docker build -f service/Dockerfile .

FROM python:3.12-slim AS build
ENV PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1
RUN python -m venv /opt/venv
ENV PATH=/opt/venv/bin:$PATH
WORKDIR /src
COPY pyproject.toml README.md* ./
COPY precheck ./precheck
# The package (precheck) with the service dependencies, and OCR for pieces without a text layer.
RUN pip install ".[service,ocr]"
# RapidOCR downloads its models on first use; fetch them now so workers never download at run time.
RUN python -c "from rapidocr import RapidOCR; RapidOCR()"

FROM python:3.12-slim
# libgomp1: OpenMP runtime used by onnxruntime (OCR).
RUN apt-get update \
    && apt-get install -y --no-install-recommends libgomp1 \
    && rm -rf /var/lib/apt/lists/* \
    && groupadd --system --gid 10001 app \
    && useradd --system --uid 10001 --gid app --create-home --home-dir /home/app --shell /usr/sbin/nologin app \
    && mkdir -p /var/lib/precheck \
    && chown app:app /var/lib/precheck
COPY --from=build /opt/venv /opt/venv
ENV PATH=/opt/venv/bin:$PATH \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app \
    PRECHECK_DATA_DIR=/var/lib/precheck
WORKDIR /app
COPY --chown=app:app service ./service
USER app
EXPOSE 8000
# Client addresses (used by the write rate limit) come from X-Forwarded-For only when the proxy is trusted:
# set FORWARDED_ALLOW_IPS to the load balancer's addresses in a deployment (uvicorn defaults to 127.0.0.1).
CMD ["uvicorn", "service.app.main:create_app", "--factory", "--host", "0.0.0.0", "--port", "8000", \
     "--no-access-log", "--proxy-headers"]
