import unittest
import os
import tempfile
import json
import shutil
from catcli.core.versioning import VersionControl

class TestVersioning(unittest.TestCase):
    
    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
        self.golden_path = os.path.join(self.temp_dir, 'golden')
        os.makedirs(self.golden_path, exist_ok=True)
        
        # Create initial manifest file
        self.manifest_path = os.path.join(self.golden_path, 'manifest.jsonl')
        self.initial_data = [
            {"text": "Hello world", "audio": "audio1.wav"},
            {"text": "Goodbye world", "audio": "audio2.wav"}
        ]
        
        with open(self.manifest_path, 'w') as f:
            for entry in self.initial_data:
                f.write(json.dumps(entry) + '\n')
    
    def tearDown(self):
        """Clean up test fixtures."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_version_control_init(self):
        """Test version control initialization."""
        vc = VersionControl(self.golden_path)
        vc.init()
        
        # Check that git repo was created
        self.assertTrue(os.path.exists(os.path.join(self.golden_path, '.git')))
        
        # Check initial commit
        history = vc.get_history()
        self.assertEqual(len(history), 1)
        self.assertIn("Initial commit", history[0])
    
    def test_version_control_commit(self):
        """Test committing changes."""
        vc = VersionControl(self.golden_path)
        vc.init()
        
        # Modify the manifest
        updated_data = [
            {"text": "Hello world updated", "audio": "audio1.wav"},
            {"text": "Goodbye world updated", "audio": "audio2.wav"},
            {"text": "New entry", "audio": "audio3.wav"}
        ]
        
        with open(self.manifest_path, 'w') as f:
            for entry in updated_data:
                f.write(json.dumps(entry) + '\n')
        
        # Commit the changes
        vc.commit("Updated manifest with new data")
        
        # Check history
        history = vc.get_history()
        self.assertEqual(len(history), 2)
        self.assertIn("Updated manifest", history[0])
        self.assertIn("Initial commit", history[1])
    
    def test_version_control_checkout(self):
        """Test checking out a specific version."""
        vc = VersionControl(self.golden_path)
        vc.init()
        
        # Get initial commit hash
        history = vc.get_history()
        initial_commit = history[0].split(' - ')[0]  # Extract commit hash
        
        # Modify and commit
        with open(self.manifest_path, 'w') as f:
            f.write('{"text": "modified"}\n')
        vc.commit("Modified data")
        
        # Verify modification
        with open(self.manifest_path, 'r') as f:
            content = f.read()
        self.assertIn("modified", content)
        
        # Checkout initial version
        vc.checkout(initial_commit)
        
        # Verify we're back to original
        with open(self.manifest_path, 'r') as f:
            lines = f.readlines()
        
        self.assertEqual(len(lines), 2)
        self.assertEqual(json.loads(lines[0])["text"], "Hello world")
    
    def test_version_control_get_history(self):
        """Test getting commit history."""
        vc = VersionControl(self.golden_path)
        vc.init()
        
        # Make several commits
        for i in range(3):
            with open(self.manifest_path, 'w') as f:
                f.write(f'{{"text": "version {i}"}}\n')
            vc.commit(f"Commit {i}")
        
        # Check history
        history = vc.get_history()
        self.assertEqual(len(history), 4)  # Initial + 3 commits
        
        # Check that commits are in reverse chronological order
        for i, commit in enumerate(history[:3]):
            self.assertIn(f"Commit {2-i}", commit)  # 2, 1, 0

class TestVersionControlEdgeCases(unittest.TestCase):
    
    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
        self.golden_path = os.path.join(self.temp_dir, 'golden')
        os.makedirs(self.golden_path, exist_ok=True)
    
    def tearDown(self):
        """Clean up test fixtures."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_version_control_init_without_manifest(self):
        """Test version control initialization without manifest file."""
        vc = VersionControl(self.golden_path)
        vc.init()
        
        # Should create git repo but no commits
        self.assertTrue(os.path.exists(os.path.join(self.golden_path, '.git')))
        
        # History should be empty
        history = vc.get_history()
        self.assertEqual(len(history), 0)
    
    def test_version_control_with_existing_git_repo(self):
        """Test version control with existing git repository."""
        # Initialize git repo manually
        import git
        repo = git.Repo.init(self.golden_path)
        
        # Create and commit a file
        test_file = os.path.join(self.golden_path, 'test.txt')
        with open(test_file, 'w') as f:
            f.write('test content')
        repo.index.add(['test.txt'])
        repo.index.commit("Manual commit")
        
        # Now initialize version control
        vc = VersionControl(self.golden_path)
        vc.init()
        
        # Should use existing repo
        history = vc.get_history()
        self.assertEqual(len(history), 1)
        self.assertIn("Manual commit", history[0])

if __name__ == '__main__':
    unittest.main()