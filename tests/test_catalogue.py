import unittest
import os
import tempfile
import json
import shutil
from catcli.core.catalogue import Catalogue

class TestCatalogue(unittest.TestCase):
    
    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
        self.catalogue_path = os.path.join(self.temp_dir, 'test_catalogue')
        os.makedirs(self.catalogue_path, exist_ok=True)
        
        # Create golden directory
        self.golden_path = os.path.join(self.catalogue_path, 'golden')
        os.makedirs(self.golden_path, exist_ok=True)
        
        # Create initial manifest
        self.manifest_path = os.path.join(self.catalogue_path, 'manifest.jsonl')
        self.initial_data = [
            {"text": "Hello world", "audio": "audio1.wav"},
            {"text": "Goodbye world", "audio": "audio2.wav"}
        ]
        
        with open(self.manifest_path, 'w') as f:
            for entry in self.initial_data:
                f.write(json.dumps(entry) + '\n')
        
        # Copy to golden
        shutil.copy(self.manifest_path, os.path.join(self.golden_path, 'manifest.jsonl'))
    
    def tearDown(self):
        """Clean up test fixtures."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_catalogue_init_version_control(self):
        """Test catalogue version control initialization."""
        catalogue = Catalogue(self.catalogue_path)
        catalogue.init_version_control()
        
        # Check that git repo was created
        self.assertTrue(os.path.exists(os.path.join(self.golden_path, '.git')))
    
    def test_catalogue_commit_version(self):
        """Test committing a new version."""
        catalogue = Catalogue(self.catalogue_path)
        catalogue.init_version_control()
        
        # Modify manifest
        updated_data = [
            {"text": "Updated hello", "audio": "audio1.wav"},
            {"text": "Updated goodbye", "audio": "audio2.wav"}
        ]
        
        with open(self.manifest_path, 'w') as f:
            for entry in updated_data:
                f.write(json.dumps(entry) + '\n')
        
        # Copy to golden and commit
        shutil.copy(self.manifest_path, os.path.join(self.golden_path, 'manifest.jsonl'))
        catalogue.commit_version("Updated version")
        
        # Check history
        versions = catalogue.list_versions()
        self.assertEqual(len(versions), 2)
        self.assertIn("Updated version", versions[0])
    
    def test_catalogue_list_versions(self):
        """Test listing catalogue versions."""
        catalogue = Catalogue(self.catalogue_path)
        catalogue.init_version_control()
        
        # Make several commits
        for i in range(3):
            with open(self.manifest_path, 'w') as f:
                f.write(f'{{"text": "version {i}"}}\n')
            shutil.copy(self.manifest_path, os.path.join(self.golden_path, 'manifest.jsonl'))
            catalogue.commit_version(f"Version {i}")
        
        # List versions
        versions = catalogue.list_versions()
        self.assertEqual(len(versions), 4)  # Initial + 3 commits
        
        # Check that versions are in reverse chronological order
        for i, version in enumerate(versions[:3]):
            self.assertIn(f"Version {2-i}", version)  # 2, 1, 0

if __name__ == '__main__':
    unittest.main()