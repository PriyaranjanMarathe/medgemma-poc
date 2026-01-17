"""Medical image preprocessing utilities."""

import glob
from pathlib import Path
from typing import Union

import numpy as np
from PIL import Image


def load_dicom_series(folder_path: Union[str, Path]) -> list[Image.Image]:
    """
    Load a DICOM series from a folder.

    Args:
        folder_path: Path to folder containing .dcm files

    Returns:
        List of PIL Images (one per slice)
    """
    import pydicom

    folder = Path(folder_path)
    dcm_files = sorted(glob.glob(str(folder / "*.dcm")))

    if not dcm_files:
        raise ValueError(f"No DICOM files found in {folder}")

    images = []
    for dcm_path in dcm_files:
        dcm = pydicom.dcmread(dcm_path)

        # Get pixel array
        pixel_array = dcm.pixel_array

        # Apply rescale if present
        if hasattr(dcm, "RescaleSlope") and hasattr(dcm, "RescaleIntercept"):
            pixel_array = pixel_array * dcm.RescaleSlope + dcm.RescaleIntercept

        # Normalize to 0-255
        pixel_array = normalize_to_uint8(pixel_array)

        # Convert to PIL Image
        img = Image.fromarray(pixel_array)
        images.append(img)

    return images


def load_nifti(file_path: Union[str, Path]) -> np.ndarray:
    """
    Load a NIfTI volume.

    Args:
        file_path: Path to .nii or .nii.gz file

    Returns:
        3D numpy array
    """
    import nibabel as nib

    nii = nib.load(str(file_path))
    return nii.get_fdata()


def normalize_to_uint8(array: np.ndarray) -> np.ndarray:
    """Normalize array to uint8 range [0, 255]."""
    array = array.astype(np.float32)
    array = array - array.min()
    if array.max() > 0:
        array = array / array.max()
    array = (array * 255).astype(np.uint8)
    return array


def extract_slices(
    volume: np.ndarray,
    axis: int = 2,
    indices: list[int] | None = None,
    num_slices: int | None = None,
) -> list[Image.Image]:
    """
    Extract 2D slices from a 3D volume.

    Args:
        volume: 3D numpy array
        axis: Axis along which to slice (0=sagittal, 1=coronal, 2=axial)
        indices: Specific slice indices to extract
        num_slices: Number of evenly spaced slices to extract

    Returns:
        List of PIL Images
    """
    num_total = volume.shape[axis]

    if indices is not None:
        slice_indices = indices
    elif num_slices is not None:
        slice_indices = np.linspace(0, num_total - 1, num_slices, dtype=int)
    else:
        slice_indices = range(num_total)

    images = []
    for idx in slice_indices:
        if axis == 0:
            slice_data = volume[idx, :, :]
        elif axis == 1:
            slice_data = volume[:, idx, :]
        else:
            slice_data = volume[:, :, idx]

        slice_uint8 = normalize_to_uint8(slice_data)
        img = Image.fromarray(slice_uint8)
        images.append(img)

    return images


def resize_for_medgemma(
    image: Image.Image,
    target_size: int = 896,
) -> Image.Image:
    """
    Resize image for MedGemma input.

    MedGemma works best with 896x896 images.

    Args:
        image: Input PIL Image
        target_size: Target size (default 896)

    Returns:
        Resized PIL Image
    """
    # Convert to RGB if needed
    if image.mode != "RGB":
        image = image.convert("RGB")

    # Resize maintaining aspect ratio, then center crop
    width, height = image.size
    scale = target_size / min(width, height)
    new_width = int(width * scale)
    new_height = int(height * scale)

    image = image.resize((new_width, new_height), Image.Resampling.LANCZOS)

    # Center crop to target_size x target_size
    left = (new_width - target_size) // 2
    top = (new_height - target_size) // 2
    right = left + target_size
    bottom = top + target_size

    return image.crop((left, top, right, bottom))
