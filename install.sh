#!/bin/bash

# Installation script for catalogue-cli with all extras
# Handles compatibility issues automatically

set -e

echo "🚀 Installing catalogue-cli with all extra dependencies..."

# Check Python version
python_version=$(python --version 2>&1 | awk '{print $2}')
echo "📍 Python version: $python_version"

# Install core package first
echo "📦 Installing core package..."
pip install -e .

# Install numpy < 2.0 first to prevent conflicts
echo "🔢 Installing compatible numpy..."
pip install "numpy>=1.21.0,<2.0"

# Install whisperx manually to handle compatibility
echo "🎵 Installing whisperx..."
pip install whisperx==3.2.0 --no-deps
pip install faster-whisper torchaudio ctranslate2 "pyannote.audio==3.1.1"

# Install other extras
echo "🧠 Installing transformers..."
pip install "transformers>=4.0.0" "torch>=1.10.0"

echo "🧪 Installing test dependencies..."
pip install "pytest>=6.0" "pytest-cov>=2.0"

# Install missing dependencies
echo "🔧 Installing missing dependencies..."
pip install nltk pandas

echo "✅ Installation complete!"
echo "🧪 Testing imports..."

python -c "
try:
    import whisperx
    print('✅ whisperx imported successfully')
except Exception as e:
    print(f'❌ whisperx import failed: {e}')

try:
    import transformers
    print('✅ transformers imported successfully')
except Exception as e:
    print(f'❌ transformers import failed: {e}')

try:
    import pytest
    print('✅ pytest imported successfully')
except Exception as e:
    print(f'❌ pytest import failed: {e}')
"

echo "🎉 All done! Your catalogue-cli is ready to use."
