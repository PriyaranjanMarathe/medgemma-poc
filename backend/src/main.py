"""MedGemma POC - FastAPI Backend"""

from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.api.routes import router
from src.core.config import settings
from src.db import init_db


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Application lifespan events."""
    # Startup
    print("🚀 Starting MedGemma Backend...")
    await init_db()
    print("✅ Database initialized")
    
    # Lazy load model on first request (see services/inference.py)
    
    yield
    
    # Shutdown
    print("👋 Shutting down...")


app = FastAPI(
    title="MedGemma POC API",
    description="Experimental medical image analysis API powered by MedGemma",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(router, prefix="/api")


@app.get("/")
async def root() -> dict[str, str]:
    """Root endpoint with API info."""
    return {
        "name": "MedGemma POC API",
        "version": "0.1.0",
        "docs": "/docs",
        "health": "/api/health",
    }
