#!/usr/bin/env bash
# Download sample medical images for testing
# These are publicly available, license-free images

set -e

SAMPLES_DIR="data/samples"
mkdir -p "$SAMPLES_DIR"

echo "📥 Downloading sample medical images..."

# Chest X-ray from Wikimedia (public domain)
echo "Downloading chest X-ray..."
curl -sL "https://upload.wikimedia.org/wikipedia/commons/thumb/c/c8/Chest_X-ray.jpg/800px-Chest_X-ray.jpg" \
    -o "$SAMPLES_DIR/chest_xray_sample.jpg"

# Normal chest X-ray (public domain)
echo "Downloading normal chest X-ray..."
curl -sL "https://upload.wikimedia.org/wikipedia/commons/thumb/f/f4/Normal_AP_chest_X-ray.jpg/640px-Normal_AP_chest_X-ray.jpg" \
    -o "$SAMPLES_DIR/normal_chest_xray.jpg"

# CT scan slice (if available from public source)
# Note: Most CT images require data use agreements

echo ""
echo "✅ Downloaded sample images to $SAMPLES_DIR/"
echo ""
echo "Available samples:"
ls -la "$SAMPLES_DIR/"
echo ""
echo "Note: For real evaluation, you'll need to obtain datasets from:"
echo "  - NIH Chest X-ray: https://nihcc.app.box.com/v/ChestXray-NIHCC"
echo "  - CheXpert: https://stanfordmlgroup.github.io/competitions/chexpert/"
echo "  - MIMIC-CXR: https://physionet.org/content/mimic-cxr/2.0.0/"
echo "  - SLAKE VQA: https://huggingface.co/datasets/BoKelvin/SLAKE"
