# Architecture

## Overview

MedGemma POC is a three-tier application for medical image analysis:

```
┌─────────────────────────────────────────────────────────────┐
│                        Frontend                              │
│                  (Bun + Vite + Svelte)                      │
│   ┌─────────────┐  ┌─────────────┐  ┌─────────────┐        │
│   │ ImageUpload │  │ ChatWindow  │  │   Stores    │        │
│   └─────────────┘  └─────────────┘  └─────────────┘        │
└─────────────────────────┬───────────────────────────────────┘
                          │ HTTP/REST
                          ▼
┌─────────────────────────────────────────────────────────────┐
│                        Backend                               │
│                   (UV + FastAPI)                             │
│   ┌─────────────┐  ┌─────────────┐  ┌─────────────┐        │
│   │  API Routes │  │   Services  │  │   SQLite    │        │
│   └─────────────┘  └─────────────┘  └─────────────┘        │
└─────────────────────────┬───────────────────────────────────┘
                          │ In-process
                          ▼
┌─────────────────────────────────────────────────────────────┐
│                      ML Layer                                │
│              (PyTorch + Transformers)                        │
│   ┌─────────────┐  ┌─────────────┐  ┌─────────────┐        │
│   │  Inference  │  │ Preprocess  │  │ Evaluation  │        │
│   └─────────────┘  └─────────────┘  └─────────────┘        │
└─────────────────────────────────────────────────────────────┘
```

## Components

### Frontend (`frontend/`)

- **Framework**: Svelte 5 with runes
- **Build**: Vite + Bun
- **Key components**:
  - `ImageUpload.svelte` - Drag & drop image upload
  - `ChatWindow.svelte` - Chat interface with message history
  - `MessageBubble.svelte` - Individual message display
  - `Disclaimer.svelte` - Required disclaimer modal

### Backend (`backend/`)

- **Framework**: FastAPI with async support
- **Package manager**: UV
- **Database**: SQLite via SQLModel
- **Key modules**:
  - `api/routes.py` - REST endpoints
  - `services/inference.py` - MedGemma model wrapper
  - `db.py` - Database models and connection

### ML (`ml/`)

- **Model**: MedGemma 1.5 4B-it
- **Libraries**: PyTorch, Transformers
- **Key modules**:
  - `inference/` - Model loading and prediction
  - `preprocessing/` - DICOM, NIfTI, image transforms
  - `evaluation/` - Metrics and benchmarking

## Data Flow

1. User uploads image(s) via frontend
2. Frontend sends multipart form to `/api/analyze`
3. Backend validates and processes images
4. Inference service loads model (lazy, first request)
5. MedGemma generates response
6. Response returned to frontend
7. Conversation stored in SQLite

## Device Support

| Device | Backend Support |
|--------|-----------------|
| Apple Silicon (MPS) | ✅ Native, float16 |
| NVIDIA GPU (CUDA) | ✅ Native, bfloat16 |
| CPU | ⚠️ Very slow |

## Configuration

Environment variables (`.env`):

- `HF_TOKEN` - Hugging Face API token (required)
- `MODEL_ID` - Model identifier (default: google/medgemma-1.5-4b-it)
- `USE_QUANTIZATION` - Enable 4-bit quantization (CUDA only)
- `DATABASE_URL` - SQLite database path
