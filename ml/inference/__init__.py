"""MedGemma inference utilities."""

from pathlib import Path
from typing import Optional, Union

from PIL import Image


def load_medgemma(
    model_id: str = "google/medgemma-1.5-4b-it",
    device: Optional[str] = None,
    quantize: bool = False,
    hf_token: Optional[str] = None,
):
    """
    Load MedGemma model for inference.

    Args:
        model_id: Hugging Face model ID
        device: Device to use (auto-detected if None)
        quantize: Whether to use 4-bit quantization
        hf_token: Hugging Face API token

    Returns:
        transformers pipeline object
    """
    import torch
    from transformers import pipeline

    # Auto-detect device
    if device is None:
        if torch.backends.mps.is_available():
            device = "mps"
        elif torch.cuda.is_available():
            device = "cuda"
        else:
            device = "cpu"

    print(f"Using device: {device}")

    # Determine dtype
    if device == "mps":
        torch_dtype = torch.float16
    else:
        torch_dtype = torch.bfloat16

    # Model kwargs
    model_kwargs = {}

    # Quantization (CUDA only)
    if quantize and device == "cuda":
        from transformers import BitsAndBytesConfig

        model_kwargs["quantization_config"] = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_compute_dtype=torch_dtype,
        )

    # Create pipeline
    pipe = pipeline(
        "image-text-to-text",
        model=model_id,
        torch_dtype=torch_dtype,
        device_map="auto" if device != "mps" else None,
        device=device if device == "mps" else None,
        token=hf_token,
        **model_kwargs,
    )

    return pipe


def infer(
    pipe,
    images: list[Union[Image.Image, str, Path]],
    prompt: str,
    max_new_tokens: int = 512,
    temperature: float = 0.0,
) -> str:
    """
    Run inference with MedGemma.

    Args:
        pipe: MedGemma pipeline
        images: List of PIL Images or paths
        prompt: Text prompt
        max_new_tokens: Maximum tokens to generate
        temperature: Sampling temperature (0 for greedy)

    Returns:
        Generated response text
    """
    # Convert paths to PIL Images
    pil_images = []
    for img in images:
        if isinstance(img, (str, Path)):
            pil_images.append(Image.open(img).convert("RGB"))
        else:
            pil_images.append(img.convert("RGB"))

    # Build message
    content = [{"type": "image", "image": img} for img in pil_images]
    content.append({"type": "text", "text": prompt})

    messages = [{"role": "user", "content": content}]

    # Run inference
    result = pipe(
        messages,
        max_new_tokens=max_new_tokens,
        do_sample=temperature > 0,
        temperature=temperature if temperature > 0 else None,
    )

    return result[0]["generated_text"][-1]["content"]
