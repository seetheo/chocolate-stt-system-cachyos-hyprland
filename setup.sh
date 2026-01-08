#!/bin/bash
# (Helper to get the Model)
mkdir -p model
cd model
echo "Downloading Vosk Model (This is ~1.5GB)..."
wget https://alphacephei.com/vosk/models/vosk-model-en-us-0.22.zip
unzip vosk-model-en-us-0.22.zip
mv vosk-model-en-us-0.22 base
rm vosk-model-en-us-0.22.zip
cd ..
echo "✅ Model Downloaded to model/base"