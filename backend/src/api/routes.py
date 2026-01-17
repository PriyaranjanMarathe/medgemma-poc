"""API routes for MedGemma POC."""

import time
from typing import Annotated

from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from pydantic import BaseModel

from src.services.inference import get_inference_service


router = APIRouter()


class AnalyzeResponse(BaseModel):
    """Response from image analysis."""
    content: str
    model: str
    latency_ms: float


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    model_loaded: bool
    device: str


@router.post("/analyze", response_model=AnalyzeResponse)
async def analyze_images(
    images: Annotated[list[UploadFile], File(description="Medical images to analyze")],
    prompt: Annotated[str, Form(description="Analysis prompt")] = "Describe the findings in this medical image.",
) -> AnalyzeResponse:
    """
    Analyze medical images using MedGemma.
    """
    if not images:
        raise HTTPException(status_code=400, detail="At least one image is required")
    
    # Debug: log what we received
    for i, img in enumerate(images):
        print(f"📎 Received file {i}: {img.filename}, content_type={img.content_type}, size={img.size}")
    
    # Validate file types
    valid_types = {"image/png", "image/jpeg", "image/jpg", "image/webp", "application/dicom"}
    for img in images:
        # Check content type or filename
        is_valid = (
            img.content_type in valid_types or 
            img.filename.lower().endswith(('.png', '.jpg', '.jpeg', '.webp', '.dcm'))
        )
        if not is_valid:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid file type: {img.content_type} ({img.filename}). Supported: PNG, JPEG, WebP, DICOM"
            )
    
    # Get inference service
    inference = get_inference_service()
    
    # Read image bytes
    image_bytes_list = []
    for img in images:
        content = await img.read()
        print(f"   Read {len(content)} bytes from {img.filename}")
        
        # Sanity check - make sure it's not HTML
        if content[:15].lower().startswith(b'<!doctype') or content[:5].lower().startswith(b'<html'):
            raise HTTPException(
                status_code=400, 
                detail=f"Received HTML instead of image data for {img.filename}. Please upload a valid image file."
            )
        
        image_bytes_list.append(content)
    
    # Run inference
    start_time = time.perf_counter()
    
    try:
        result = await inference.analyze(image_bytes_list, prompt)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Inference failed: {str(e)}")
    
    latency_ms = (time.perf_counter() - start_time) * 1000
    
    return AnalyzeResponse(
        content=result,
        model=inference.model_id,
        latency_ms=round(latency_ms, 2),
    )


@router.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    """Check API and model health."""
    inference = get_inference_service()
    
    return HealthResponse(
        status="healthy",
        model_loaded=inference.is_loaded,
        device=inference.device,
    )


@router.get("/history")
async def get_history() -> dict:
    """Get conversation history."""
    return {"conversations": []}


@router.delete("/history/{conversation_id}")
async def delete_conversation(conversation_id: int) -> dict:
    """Delete a conversation."""
    return {"deleted": conversation_id}
