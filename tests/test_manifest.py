import unittest
import os
import tempfile
import json
from catcli.core.manifest import Manifest

class TestManifest(unittest.TestCase):
    
    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
        self.test_data = [
            {"text": "Hello world", "audio": "audio1.wav"},
            {"text": "Goodbye world", "audio": "audio2.wav"}
        ]
    
    def tearDown(self):
        """Clean up test fixtures."""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_manifest_read(self):
        """Test reading from manifest."""
        # Create test manifest file
        manifest_path = os.path.join(self.temp_dir, "manifest.jsonl")
        with open(manifest_path, 'w') as f:
            for entry in self.test_data:
                f.write(json.dumps(entry) + '\n')
        
        manifest = Manifest(manifest_path)
        entries = list(manifest.read())
        
        self.assertEqual(len(entries), 2)
        self.assertEqual(entries[0]["text"], "Hello world")
        self.assertEqual(entries[1]["text"], "Goodbye world")
    
    def test_manifest_write(self):
        """Test writing to manifest."""
        manifest_path = os.path.join(self.temp_dir, "manifest.jsonl")
        manifest = Manifest(manifest_path)
        
        # Write test data
        manifest.write(iter(self.test_data))
        
        # Read it back
        with open(manifest_path, 'r') as f:
            lines = f.readlines()
        
        self.assertEqual(len(lines), 2)
        self.assertEqual(json.loads(lines[0]), self.test_data[0])
        self.assertEqual(json.loads(lines[1]), self.test_data[1])

if __name__ == '__main__':
    unittest.main()