#!/bin/bash
# (Helper to get the Model)
set -e  # Exit on any error

MODEL_URL="https://alphacephei.com/vosk/models/vosk-model-en-us-0.22.zip"
MODEL_DIR="model"
MODEL_FILE="vosk-model-en-us-0.22.zip"
EXTRACTED_DIR="vosk-model-en-us-0.22"
FINAL_DIR="base"

echo "🔍 Checking prerequisites..."

# Check for required tools
if ! command -v wget &> /dev/null; then
    echo "❌ 'wget' is not installed."
    echo "   Install with: sudo pacman -S wget"
    exit 1
fi

if ! command -v unzip &> /dev/null; then
    echo "❌ 'unzip' is not installed."
    echo "   Install with: sudo pacman -S unzip"
    exit 1
fi

# Check if model already exists
if [ -d "$MODEL_DIR/$FINAL_DIR" ]; then
    echo "⚠️  Model already exists at: $MODEL_DIR/$FINAL_DIR"
    read -p "Do you want to download again? This will replace the existing model. [y/N]: " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "✅ Skipping download. Using existing model."
        exit 0
    fi
    echo "🗑️  Removing existing model..."
    rm -rf "$MODEL_DIR/$FINAL_DIR"
fi

# Create model directory
echo "📁 Creating model directory..."
mkdir -p "$MODEL_DIR"
cd "$MODEL_DIR"

# Check for incomplete download
if [ -f "$MODEL_FILE" ]; then
    echo "⚠️  Found existing partial download: $MODEL_FILE"
    read -p "Resume download? [Y/n]: " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Nn]$ ]]; then
        echo "🔄 Resuming download..."
        WGET_FLAGS="-c"
    else
        echo "🗑️  Removing partial file..."
        rm -f "$MODEL_FILE"
        WGET_FLAGS=""
    fi
else
    WGET_FLAGS=""
fi

# Download model
echo "📥 Downloading Vosk Model (This is ~1.5GB)..."
echo "   URL: $MODEL_URL"
if ! wget $WGET_FLAGS --show-progress --progress=bar:force "$MODEL_URL"; then
    echo "❌ Failed to download model."
    echo "   Please check your internet connection and try again."
    rm -f "$MODEL_FILE"
    exit 1
fi

# Verify download
if [ ! -f "$MODEL_FILE" ]; then
    echo "❌ Downloaded file not found: $MODEL_FILE"
    exit 1
fi

# Extract model
echo "📦 Extracting model..."
if ! unzip -q "$MODEL_FILE"; then
    echo "❌ Failed to extract model. The downloaded file may be corrupted."
    rm -f "$MODEL_FILE"
    rm -rf "$EXTRACTED_DIR"
    exit 1
fi

# Verify extraction
if [ ! -d "$EXTRACTED_DIR" ]; then
    echo "❌ Extracted directory not found: $EXTRACTED_DIR"
    rm -f "$MODEL_FILE"
    exit 1
fi

# Rename to base
echo "🔄 Moving to final location..."
if [ -d "$FINAL_DIR" ]; then
    rm -rf "$FINAL_DIR"
fi
mv "$EXTRACTED_DIR" "$FINAL_DIR"

# Cleanup
echo "🧹 Cleaning up..."
rm -f "$MODEL_FILE"

# Verify final model
if [ ! -d "$FINAL_DIR" ]; then
    echo "❌ Failed to move model to final location."
    exit 1
fi

# Check for essential model files
if [ ! -f "$FINAL_DIR/graph/words.txt" ]; then
    echo "⚠️  Warning: Essential model file 'graph/words.txt' not found."
    echo "   The model may be incomplete."
fi

cd ..

echo "✅ Model successfully downloaded to: $MODEL_DIR/$FINAL_DIR"
echo "📊 Model size: $(du -sh "$MODEL_DIR/$FINAL_DIR" | cut -f1)"
echo "🎉 Setup complete!"