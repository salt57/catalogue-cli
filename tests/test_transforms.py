import unittest
import os
import tempfile
import json
import numpy as np
import soundfile as sf
from catcli.transforms.text.lowercase import transform as lowercase_transform
from catcli.transforms.text.uppercase import transform as uppercase_transform
from catcli.transforms.text.normalize import transform as normalize_transform
from catcli.transforms.text.inverse_normalize import transform as inverse_normalize_transform
from catcli.transforms.audio.resample import transform as resample_transform
from catcli.transforms.audio.channel_mix import transform as channel_mix_transform
from catcli.transforms.audio.format_convert import transform as format_convert_transform

class TestTextTransforms(unittest.TestCase):
    
    def test_lowercase_transform(self):
        """Test lowercase text transformation."""
        entry = {"text": "Hello World!", "id": 1}
        result = lowercase_transform(entry)
        
        # Check that text is lowercased
        self.assertEqual(result["text"], "hello world!")
        
        # Check that other fields are preserved
        self.assertEqual(result["id"], 1)
        
        # Check that original entry is not modified
        self.assertEqual(entry["text"], "Hello World!")
    
    def test_uppercase_transform(self):
        """Test uppercase text transformation."""
        entry = {"text": "Hello World!", "id": 1}
        result = uppercase_transform(entry)
        
        # Check that text is uppercased
        self.assertEqual(result["text"], "HELLO WORLD!")
        
        # Check that other fields are preserved
        self.assertEqual(result["id"], 1)
        
        # Check that original entry is not modified
        self.assertEqual(entry["text"], "Hello World!")
    
    def test_normalize_transform(self):
        """Test text normalization transformation."""
        entry = {"text": "Hello, World! How are you?", "id": 1}
        result = normalize_transform(entry)
        
        # Check that punctuation is removed and text is lowercased
        self.assertEqual(result["text"], "hello world how are you")
        
        # Check that other fields are preserved
        self.assertEqual(result["id"], 1)
    
    def test_inverse_normalize_transform(self):
        """Test inverse text normalization transformation."""
        entry = {"text": "hello world how are you", "id": 1}
        result = inverse_normalize_transform(entry)
        
        # Check that text is capitalized and punctuated
        self.assertIn(result["text"][-1], ['.', '?', '!'])  # Ends with punctuation
        self.assertTrue(result["text"][0].isupper())  # First letter capitalized
        
        # Check that other fields are preserved
        self.assertEqual(result["id"], 1)
    
    def test_transforms_handle_missing_text(self):
        """Test that transforms handle entries without text field."""
        entry = {"id": 1, "audio": "test.wav"}
        
        # All text transforms should handle missing text gracefully
        result1 = lowercase_transform(entry)
        result2 = uppercase_transform(entry)
        result3 = normalize_transform(entry)
        result4 = inverse_normalize_transform(entry)
        
        # Entries should be unchanged except for being copied
        self.assertEqual(result1, entry)
        self.assertEqual(result2, entry)
        self.assertEqual(result3, entry)
        self.assertEqual(result4, entry)

class TestAudioTransforms(unittest.TestCase):
    
    def setUp(self):
        """Set up test fixtures."""
        # Create temporary audio file for testing
        self.temp_dir = tempfile.mkdtemp()
        self.audio_path = os.path.join(self.temp_dir, "test.wav")
        
        # Create dummy audio data (1 second of silence at 16kHz)
        sample_rate = 16000
        duration = 1.0
        t = np.linspace(0, duration, int(sample_rate * duration), False)
        audio_data = np.sin(440 * 2 * np.pi * t)  # 440 Hz sine wave
        sf.write(self.audio_path, audio_data, sample_rate)
    
    def tearDown(self):
        """Clean up test fixtures."""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_resample_transform(self):
        """Test audio resampling transformation."""
        entry = {"audio": self.audio_path, "text": "test", "id": 1}
        result = resample_transform(entry, sample_rate=22050)
        
        # Check that sample rate is set in metadata
        self.assertEqual(result["sample_rate"], 22050)
        
        # Check that other fields are preserved
        self.assertEqual(result["text"], "test")
        self.assertEqual(result["id"], 1)
        self.assertEqual(result["audio"], self.audio_path)
    
    def test_channel_mix_transform(self):
        """Test audio channel mixing transformation."""
        entry = {"audio": self.audio_path, "text": "test", "id": 1}
        result = channel_mix_transform(entry, channels=2)
        
        # Check that channels are set in metadata
        self.assertEqual(result["channels"], 2)
        
        # Check that other fields are preserved
        self.assertEqual(result["text"], "test")
        self.assertEqual(result["id"], 1)
        self.assertEqual(result["audio"], self.audio_path)
    
    def test_format_convert_transform(self):
        """Test audio format conversion transformation."""
        entry = {"audio": self.audio_path, "text": "test", "id": 1}
        result = format_convert_transform(entry, format="mp3")
        
        # Check that format is set and filename is updated
        self.assertEqual(result["format"], "mp3")
        self.assertTrue(result["audio"].endswith(".mp3"))
        
        # Check that other fields are preserved
        self.assertEqual(result["text"], "test")
        self.assertEqual(result["id"], 1)

if __name__ == '__main__':
    unittest.main()