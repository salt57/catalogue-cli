# Catalogue CLI

A CLI tool for end-to-end data processing and cataloguing with support for audio transcription, text processing, and data transformations.

## Installation

### Requirements
- Python 3.8-3.12 (Python 3.13 not yet supported by whisperx)
- Virtual environment recommended

### Quick Install (Recommended)

```bash
# Clone the repository
git clone https://github.com/yourusername/catalogue-cli.git
cd catalogue-cli

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Run installation script (handles compatibility issues)
./install.sh
```

### Manual Install

```bash
# Install with all extras
pip install -e ".[whisper,test,inverse_norm]"

# Note: On Python 3.13 or with numpy 2.0+, manual dependency management may be required
```

### Alternative Install Methods

**Option 1: Using requirements file**
```bash
pip install -r requirements-full.txt
pip install -e .
```

**Option 2: Core installation only**
```bash
pip install -e .
```

## Extra Dependencies

- **`whisper`**: Adds WhisperX for advanced speech transcription and speaker diarization
- **`inverse_norm`**: Adds transformers library for text normalization and processing
- **`test`**: Adds pytest and coverage tools for testing

## Usage

```bash
# Basic usage
catcli --help

# Run tests
pytest
```

## Development

This package is installed in editable mode, so changes to the source code will be reflected immediately.

## Compatibility Notes

- WhisperX currently requires Python <3.13 and numpy <2.0
- Some deprecation warnings from torchaudio are expected
- All functionality works despite warnings

## Features

- Add catalogues with text, audio, and prompt fields
- Apply transformations to catalogues
- Version control for golden sets
- Export in multiple formats (JSONL, CSV, TXT)
- Compress and decompress catalogues
- Multiprocessing support
- Dynamic transform discovery
