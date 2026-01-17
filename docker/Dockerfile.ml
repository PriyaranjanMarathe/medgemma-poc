# ML Dockerfile with CUDA support
# Use for GPU inference on NVIDIA hardware

FROM nvidia/cuda:12.1-runtime-ubuntu22.04 AS base

# Install Python and uv
RUN apt-get update && apt-get install -y \
    python3.11 \
    python3.11-venv \
    python3-pip \
    curl \
    && rm -rf /var/lib/apt/lists/*

COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

WORKDIR /app

# Install dependencies
FROM base AS deps
COPY ml/pyproject.toml ml/uv.lock* ./
RUN uv sync --frozen

# Production
FROM base AS production
COPY --from=deps /app/.venv ./.venv
COPY ml/ .
ENV PATH="/app/.venv/bin:$PATH"
ENV CUDA_VISIBLE_DEVICES=0

# Default: run inference server
# Override with your own command as needed
CMD ["python", "-m", "inference.server"]
