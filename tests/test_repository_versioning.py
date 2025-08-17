import unittest
import os
import tempfile
import json
import shutil
from catcli.core.repository import Repository

class TestRepositoryVersioning(unittest.TestCase):
    
    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
        self.repo = Repository(self.temp_dir)
        self.repo.init()
        
        # Create test data
        self.test_data_dir = tempfile.mkdtemp()
        self.test_file = os.path.join(self.test_data_dir, 'test_data.jsonl')
        self.test_data = [
            {"text": "Hello world", "audio": "audio1.wav"},
            {"text": "Goodbye world", "audio": "audio2.wav"}
        ]
        
        with open(self.test_file, 'w') as f:
            for entry in self.test_data:
                f.write(json.dumps(entry) + '\n')
    
    def tearDown(self):
        """Clean up test fixtures."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
        shutil.rmtree(self.test_data_dir, ignore_errors=True)
    
    def test_repository_add_catalogue(self):
        """Test adding a new catalogue."""
        self.repo.add_catalogue("test_catalogue", "jsonl", self.test_file)
        
        # Check that catalogue was created
        catalogue_path = os.path.join(self.temp_dir, 'catalogues', 'test_catalogue')
        self.assertTrue(os.path.exists(catalogue_path))
        
        # Check that golden directory exists
        golden_path = os.path.join(catalogue_path, 'golden')
        self.assertTrue(os.path.exists(golden_path))
        
        # Check that manifest exists
        manifest_path = os.path.join(catalogue_path, 'manifest.jsonl')
        self.assertTrue(os.path.exists(manifest_path))
        
        # Check that git repo was initialized
        self.assertTrue(os.path.exists(os.path.join(golden_path, '.git')))
    
    def test_repository_create_new_version(self):
        """Test creating a new version of an existing catalogue."""
        # First add a catalogue
        self.repo.add_catalogue("test_catalogue", "jsonl", self.test_file)
        
        # Create updated test data
        updated_file = os.path.join(self.test_data_dir, 'updated_data.jsonl')
        updated_data = [
            {"text": "Hello world updated", "audio": "audio1.wav"},
            {"text": "Goodbye world updated", "audio": "audio2.wav"},
            {"text": "New entry", "audio": "audio3.wav"}
        ]
        
        with open(updated_file, 'w') as f:
            for entry in updated_data:
                f.write(json.dumps(entry) + '\n')
        
        # Create new version
        self.repo.create_new_version("test_catalogue", "jsonl", updated_file)
        
        # Check versions
        versions = self.repo.list_versions("test_catalogue")
        print(versions)
        self.assertEqual(len(versions), 2)
        self.assertIn("New version from", versions[0])
    
    def test_repository_list_versions(self):
        """Test listing versions of a catalogue."""
        # Add a catalogue
        self.repo.add_catalogue("test_catalogue", "jsonl", self.test_file)
        
        # Create new version
        updated_file = os.path.join(self.test_data_dir, 'updated_data.jsonl')
        updated_data = [
            {"text": "Updated data", "audio": "audio1.wav"}
        ]
        
        with open(updated_file, 'w') as f:
            for entry in updated_data:
                f.write(json.dumps(entry) + '\n')
        
        self.repo.create_new_version("test_catalogue", "jsonl", updated_file)
        
        # List versions
        versions = self.repo.list_versions("test_catalogue")
        self.assertEqual(len(versions), 2)
    
    def test_repository_revert_catalogue(self):
        """Test reverting a catalogue to a previous version."""
        # Add a catalogue
        self.repo.add_catalogue("test_catalogue", "jsonl", self.test_file)
        
        # Get initial version hash
        versions = self.repo.list_versions("test_catalogue")
        initial_version = versions[0].split(' - ')[0]  # Extract commit hash
        
        # Create new version
        updated_file = os.path.join(self.test_data_dir, 'updated_data.jsonl')
        updated_data = [
            {"text": "Updated data", "audio": "audio1.wav"}
        ]
        
        with open(updated_file, 'w') as f:
            for entry in updated_data:
                f.write(json.dumps(entry) + '\n')
        
        self.repo.create_new_version("test_catalogue", "jsonl", updated_file)
        
        # Verify update
        catalogue_path = os.path.join(self.temp_dir, 'catalogues', 'test_catalogue')
        manifest_path = os.path.join(catalogue_path, 'manifest.jsonl')
        
        with open(manifest_path, 'r') as f:
            lines = f.readlines()
        self.assertEqual(len(lines), 1)
        self.assertIn("Updated data", lines[0])
        
        # Revert to initial version
        self.repo.revert_catalogue("test_catalogue", initial_version)
        
        # Verify revert
        with open(manifest_path, 'r') as f:
            lines = f.readlines()
        self.assertEqual(len(lines), 2)
        self.assertIn("Hello world", lines[0])
    
    def test_repository_add_catalogue_existing_error(self):
        """Test that adding an existing catalogue raises an error."""
        # Add a catalogue
        self.repo.add_catalogue("test_catalogue", "jsonl", self.test_file)
        
        # Try to add the same catalogue again
        with self.assertRaises(ValueError) as context:
            self.repo.add_catalogue("test_catalogue", "jsonl", self.test_file)
        
        self.assertIn("already exists", str(context.exception))
    
    def test_repository_create_new_version_nonexistent_error(self):
        """Test that creating a new version of non-existent catalogue raises an error."""
        with self.assertRaises(ValueError) as context:
            self.repo.create_new_version("nonexistent", "jsonl", self.test_file)
        
        self.assertIn("does not exist", str(context.exception))

if __name__ == '__main__':
    unittest.main()