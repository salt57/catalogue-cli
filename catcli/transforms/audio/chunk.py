import os
import numpy as np
import soundfile as sf
import librosa
import webrtcvad
from typing import List, Dict

def transform(entry: dict, chunk_duration: float = 30.0, **kwargs) -> list:
    """
    Chunk audio into segments with aligned text.
    
    Args:
        entry: Dictionary with 'audio' and 'text' keys
        chunk_duration: Duration of each chunk in seconds (default: 30.0)
        
    Returns:
        List of chunked entries with aligned audio and text
    """
    # Try to import whisperx alignment
    try:
        import whisperx
        use_whisper = True
    except ImportError:
        use_whisper = False
    
    # Load audio file
    if 'audio' not in entry or 'text' not in entry:
        return [entry]
    
    audio_path = entry['audio']
    if not os.path.exists(audio_path):
        raise FileNotFoundError(f"Audio file not found: {audio_path}")
    
    # Load audio
    audio_data, sample_rate = sf.read(audio_path)
    
    # Convert to mono if stereo
    if len(audio_data.shape) > 1:
        audio_data = np.mean(audio_data, axis=1)
    
    # Choose segmentation method
    if use_whisper:
        return _whisper_chunking(entry, audio_data, sample_rate)
    else:
        return _vad_chunking(entry, audio_data, sample_rate, chunk_duration)

def _whisper_chunking(entry: dict, audio_data: np.ndarray, sample_rate: int) -> List[Dict]:
    """
    Chunk audio using WhisperX forced alignment with ground truth text.
    """
    try:
        import whisperx
    except ImportError:
        # Fallback to VAD if WhisperX not available
        return _vad_chunking(entry, audio_data, sample_rate, 30.0)
    
    text = entry['text']
    audio_path = entry['audio']
    
    try:
        # Load whisperx alignment model
        model_a, metadata = whisperx.load_align_model(language_code="en", device="cpu")
        
        # Prepare segments - create a single segment with the entire ground truth text
        segments = [{
            "start": 0.0,
            "end": len(audio_data) / sample_rate,
            "text": text
        }]
        
        # Load audio for alignment
        audio = whisperx.load_audio(audio_path)
        
        # Perform forced alignment of ground truth text to audio
        result = whisperx.align(segments, model_a, metadata, audio, device="cpu")
        
        chunks = []
        if "segments" in result and result["segments"]:
            # Process aligned segments
            for i, segment in enumerate(result["segments"]):
                # If we have word-level alignments, create chunks from them
                if "words" in segment and segment["words"]:
                    words = segment["words"]
                    
                    # Group words into chunks based on target duration
                    current_chunk_words = []
                    current_chunk_start = None
                    current_chunk_end = 0
                    chunk_id = 0
                    
                    for word in words:
                        word_start = word["start"]
                        word_end = word["end"]
                        
                        # Initialize first chunk
                        if current_chunk_start is None:
                            current_chunk_start = word_start
                            
                        # Check if adding this word would exceed chunk duration
                        if word_end - current_chunk_start > 30.0 and current_chunk_words:  # 30s chunks
                            # Save current chunk
                            chunk_text = " ".join([w["word"] for w in current_chunk_words]).strip()
                            if chunk_text:
                                # Extract audio segment
                                start_sample = int(current_chunk_start * sample_rate)
                                end_sample = int(current_chunk_end * sample_rate)
                                audio_segment = audio_data[start_sample:end_sample]
                                
                                # Save chunked audio
                                chunk_filename = f"{os.path.splitext(audio_path)[0]}_chunk_{chunk_id}.wav"
                                sf.write(chunk_filename, audio_segment, sample_rate)
                                
                                # Create chunk entry
                                chunk = entry.copy()
                                chunk['audio'] = chunk_filename
                                chunk['text'] = chunk_text
                                chunk['chunk_id'] = chunk_id
                                chunk['start_time'] = current_chunk_start
                                chunk['end_time'] = current_chunk_end
                                chunks.append(chunk)
                                chunk_id += 1
                            
                            # Start new chunk with current word
                            current_chunk_words = [word]
                            current_chunk_start = word_start
                            current_chunk_end = word_end
                        else:
                            # Add word to current chunk
                            current_chunk_words.append(word)
                            current_chunk_end = word_end
                    
                    # Save final chunk
                    if current_chunk_words:
                        chunk_text = " ".join([w["word"] for w in current_chunk_words]).strip()
                        if chunk_text:
                            # Extract audio segment
                            start_sample = int(current_chunk_start * sample_rate)
                            end_sample = int(current_chunk_end * sample_rate)
                            audio_segment = audio_data[start_sample:end_sample]
                            
                            # Save chunked audio
                            chunk_filename = f"{os.path.splitext(audio_path)[0]}_chunk_{chunk_id}.wav"
                            sf.write(chunk_filename, audio_segment, sample_rate)
                            
                            # Create chunk entry
                            chunk = entry.copy()
                            chunk['audio'] = chunk_filename
                            chunk['text'] = chunk_text
                            chunk['chunk_id'] = chunk_id
                            chunk['start_time'] = current_chunk_start
                            chunk['end_time'] = current_chunk_end
                            chunks.append(chunk)
                else:
                    # If no word-level alignment, use the segment as is
                    start_sample = int(segment['start'] * sample_rate)
                    end_sample = int(segment['end'] * sample_rate)
                    audio_segment = audio_data[start_sample:end_sample]
                    
                    # Save chunked audio
                    chunk_filename = f"{os.path.splitext(audio_path)[0]}_chunk_0.wav"
                    sf.write(chunk_filename, audio_segment, sample_rate)
                    
                    # Create chunk entry
                    chunk = entry.copy()
                    chunk['audio'] = chunk_filename
                    chunk['text'] = segment['text']
                    chunk['chunk_id'] = 0
                    chunk['start_time'] = segment['start']
                    chunk['end_time'] = segment['end']
                    chunks.append(chunk)
        else:
            # Fallback if alignment failed
            return _vad_chunking(entry, audio_data, sample_rate, 30.0)
            
        return chunks
    except Exception as e:
        print(f"WhisperX alignment failed: {e}. Falling back to VAD segmentation.")
        return _vad_chunking(entry, audio_data, sample_rate, 30.0)

def _vad_chunking(entry: dict, audio_data: np.ndarray, sample_rate: int, chunk_duration: float) -> List[Dict]:
    """
    Chunk audio using VAD-based segmentation.
    """
    # Initialize VAD
    vad = webrtcvad.Vad(2)  # Aggressiveness mode 2
    
    # Convert sample rate to 16kHz if needed (VAD requirement)
    target_sr = 16000
    if sample_rate != target_sr:
        audio_data_16k = librosa.resample(y=audio_data, orig_sr=sample_rate, target_sr=target_sr)
        sample_rate_vad = target_sr
    else:
        audio_data_16k = audio_data
        sample_rate_vad = sample_rate
    
    # Convert to 16-bit PCM
    audio_data_16k = (audio_data_16k * 32767).astype(np.int16)
    
    # Frame duration in ms (10, 20, or 30 ms)
    frame_duration_ms = 30
    frame_samples = int(sample_rate_vad * frame_duration_ms / 1000)
    
    # Process audio in frames
    speech_segments = []
    current_segment_start = None
    
    for i in range(0, len(audio_data_16k) - frame_samples, frame_samples):
        frame = audio_data_16k[i:i + frame_samples]
        
        # Pad frame if needed
        if len(frame) < frame_samples:
            frame = np.pad(frame, (0, frame_samples - len(frame)), mode='constant')
        
        is_speech = vad.is_speech(frame.tobytes(), sample_rate_vad)
        
        if is_speech and current_segment_start is None:
            current_segment_start = i
        elif not is_speech and current_segment_start is not None:
            segment_end = i + frame_samples
            speech_segments.append((current_segment_start, segment_end))
            current_segment_start = None
    
    # Handle case where speech extends to the end
    if current_segment_start is not None:
        speech_segments.append((current_segment_start, len(audio_data_16k)))
    
    # Merge segments that are close together
    if speech_segments:
        merged_segments = [speech_segments[0]]
        for start, end in speech_segments[1:]:
            prev_start, prev_end = merged_segments[-1]
            # If segments are less than 0.5s apart, merge them
            if start - prev_end < 0.5 * sample_rate_vad:
                merged_segments[-1] = (prev_start, end)
            else:
                merged_segments.append((start, end))
        speech_segments = merged_segments
    
    # Convert samples to seconds (using original sample rate for output)
    segments_in_seconds = [(start/sample_rate_vad, end/sample_rate_vad) 
                          for start, end in speech_segments]
    
    # Create chunks based on target duration
    chunks = []
    chunk_id = 0
    
    for start_time, end_time in segments_in_seconds:
        segment_duration = end_time - start_time
        
        # If segment is shorter than chunk duration, use as is
        if segment_duration <= chunk_duration:
            # Extract audio segment
            start_sample = int(start_time * sample_rate)
            end_sample = int(end_time * sample_rate)
            audio_segment = audio_data[start_sample:end_sample]
            
            # Save chunked audio
            audio_path = entry['audio']
            chunk_filename = f"{os.path.splitext(audio_path)[0]}_chunk_{chunk_id}.wav"
            sf.write(chunk_filename, audio_segment, sample_rate)
            
            # Create chunk entry (use entire text for VAD)
            chunk = entry.copy()
            chunk['audio'] = chunk_filename
            chunk['text'] = entry['text']  # Use entire text for VAD
            chunk['chunk_id'] = chunk_id
            chunk['start_time'] = start_time
            chunk['end_time'] = end_time
            chunks.append(chunk)
            chunk_id += 1
        else:
            # Split long segments into chunks
            num_sub_chunks = int(np.ceil(segment_duration / chunk_duration))
            sub_chunk_duration = segment_duration / num_sub_chunks
            
            for i in range(num_sub_chunks):
                sub_start = start_time + i * sub_chunk_duration
                sub_end = min(start_time + (i + 1) * sub_chunk_duration, end_time)
                
                # Extract audio segment
                start_sample = int(sub_start * sample_rate)
                end_sample = int(sub_end * sample_rate)
                audio_segment = audio_data[start_sample:end_sample]
                
                # Save chunked audio
                audio_path = entry['audio']
                chunk_filename = f"{os.path.splitext(audio_path)[0]}_chunk_{chunk_id}.wav"
                sf.write(chunk_filename, audio_segment, sample_rate)
                
                # Create chunk entry (use entire text for VAD)
                chunk = entry.copy()
                chunk['audio'] = chunk_filename
                chunk['text'] = entry['text']  # Use entire text for VAD
                chunk['chunk_id'] = chunk_id
                chunk['start_time'] = sub_start
                chunk['end_time'] = sub_end
                chunks.append(chunk)
                chunk_id += 1
    
    # If no speech detected, create a single chunk with entire audio
    if not chunks:
        # Save entire audio as one chunk
        audio_path = entry['audio']
        chunk_filename = f"{os.path.splitext(audio_path)[0]}_chunk_0.wav"
        sf.write(chunk_filename, audio_data, sample_rate)
        
        # Create chunk entry
        chunk = entry.copy()
        chunk['audio'] = chunk_filename
        chunk['text'] = entry['text']
        chunk['chunk_id'] = 0
        chunk['start_time'] = 0.0
        chunk['end_time'] = len(audio_data) / sample_rate
        chunks.append(chunk)
    
    return chunks