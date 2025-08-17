"""Audio transformation modules."""

# Ensure webrtcvad is available
try:
    import webrtcvad
    VAD_AVAILABLE = True
except ImportError:
    VAD_AVAILABLE = False
    print("Warning: webrtcvad not available. VAD-based chunking will not work.")

# Check for WhisperX alignment
try:
    import whisperx
    WHISPER_AVAILABLE = True
except ImportError:
    WHISPER_AVAILABLE = False

import warnings
warnings.filterwarnings("ignore", category=UserWarning, module='webrtcvad')