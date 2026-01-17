"""MedGemma inference service - PATCHED FOR STABILITY ON MBP / MPS."""

import asyncio
from functools import lru_cache
from io import BytesIO
from typing import Optional

from PIL import Image

from src.core.config import settings


class InferenceService:
    """Service for running MedGemma inference."""

    def __init__(self) -> None:
        self.model_id = settings.model_id
        self._pipeline: Optional[object] = None
        self._lock = asyncio.Lock()
        self._device = "cpu"

    @property
    def is_loaded(self) -> bool:
        """Check if model is loaded."""
        return self._pipeline is not None

    @property
    def device(self) -> str:
        """Get current device."""
        return self._device

    def _detect_device(self) -> str:
        """Detect best available device."""
        try:
            import torch

            if torch.backends.mps.is_available():
                return "mps"
            elif torch.cuda.is_available():
                return "cuda"
            else:
                return "cpu"
        except ImportError:
            return "cpu"

    def _load_model(self) -> None:
        """Load MedGemma model (blocking, called once)."""
        if self._pipeline is not None:
            return

        print(f"🔄 Loading MedGemma model: {self.model_id}")

        try:
            import torch
            from transformers import AutoProcessor, AutoModelForImageTextToText

            self._device = self._detect_device()
            print(f"📱 Using device: {self._device}")

            # PATCH: Always use float32 for Apple MPS and CPU, only use bfloat16 on CUDA
            if self._device == "cuda":
                torch_dtype = torch.bfloat16
            else:
                torch_dtype = torch.float32
                if self._device == "mps":
                    print("📊 [PATCH] Forcing float32 on MPS for stability")

            # Load processor and model separately for more control
            self._processor = AutoProcessor.from_pretrained(
                self.model_id,
                token=settings.hf_token if settings.hf_token else None,
            )
            # PATCH: Call .to(self._device, dtype) for explicit control
            self._model = AutoModelForImageTextToText.from_pretrained(
                self.model_id,
                torch_dtype=torch_dtype,
                token=settings.hf_token if settings.hf_token else None,
            )
            self._model = self._model.to(self._device, dtype=torch_dtype)

            self._pipeline = "loaded"
            print(f"✅ Model loaded successfully [{self._device}, dtype={torch_dtype}]")

        except Exception as e:
            print(f"❌ Failed to load model: {e}")
            import traceback
            traceback.print_exc()
            print("⚠️ Using mock inference service")
            self._pipeline = "mock"
            self._device = "mock"

    async def analyze(self, image_bytes_list: list[bytes], prompt: str) -> str:
        """Analyze images with MedGemma."""
        async with self._lock:
            if not self.is_loaded:
                loop = asyncio.get_event_loop()
                await loop.run_in_executor(None, self._load_model)

        images = []
        for i, img_bytes in enumerate(image_bytes_list):
            try:
                if not isinstance(img_bytes, bytes):
                    img_bytes = bytes(img_bytes)
                bio = BytesIO(img_bytes)
                img = Image.open(bio)
                img = img.convert("RGB")
                img.load()
                images.append(img)
                print(f"   ✅ Image {i} loaded: {img.size}")
            except Exception as e:
                print(f"   ❌ Error loading image {i}: {e}")
                raise ValueError(f"Failed to load image {i}: {e}")

        if self._pipeline == "mock":
            return self._mock_response(prompt, len(images))

        # Run inference (blocking call in thread)
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(
            None,
            lambda: self._run_inference(images, prompt),
        )
        return result

    def _run_inference(self, images: list[Image.Image], prompt: str) -> str:
        """Run model inference (blocking, patched for device/dtype safety)."""
        import torch

        # Build chat message
        messages = [
            {
                "role": "user",
                "content": [
                    *[{"type": "image", "image": img} for img in images],
                    {"type": "text", "text": prompt},
                ],
            }
        ]

        input_text = self._processor.apply_chat_template(
            messages, 
            add_generation_prompt=True,
            tokenize=False,
        )

        # Process inputs
        inputs = self._processor(
            text=input_text,
            images=images,
            return_tensors="pt",
        )
        # PATCH: Move all input tensors to model device
        inputs = {k: (v.to(self._device) if hasattr(v, "to") else v) for k, v in inputs.items()}

        try:
            with torch.inference_mode():
                output_ids = self._model.generate(
                    **inputs,
                    max_new_tokens=settings.max_new_tokens,
                    do_sample=False,  # Greedy decoding - more stable
                    use_cache=True,
                )
        except Exception as e:
            print(f"❌ Error during model.generate: {e}")
            raise

        input_len = inputs["input_ids"].shape[1]
        output_text = self._processor.decode(
            output_ids[0][input_len:],
            skip_special_tokens=True,
        )

        # PATCH: Sanity check
        if not isinstance(output_text, str) or output_text.strip() == "":
            raise ValueError("Output text is empty or not a string.")
        # PATCH: Optional - Check output tensor for inf/nan (if available)
        if hasattr(output_ids, "is_floating_point") and torch.is_tensor(output_ids):
            if not torch.isfinite(output_ids).all():
                print("⚠️ Warning: output_ids has inf/nan values!")
                raise ValueError("Model generate produced inf/nan in output_ids.")

        return output_text.strip()

    def _mock_response(self, prompt: str, num_images: int) -> str:
        """Generate mock response for development."""
        return f"""**Mock Response** (Model not loaded)

Analyzed {num_images} image(s) with prompt: "{prompt[:100]}..."

This is a placeholder response. To enable real inference:
1. Ensure you have accepted MedGemma terms on Hugging Face
2. Set HF_TOKEN in your .env file  
3. Have sufficient memory (16GB+ recommended for Apple Silicon)

Note: This is for development/testing only."""

@lru_cache
def get_inference_service() -> InferenceService:
    """Get singleton inference service."""
    return InferenceService()