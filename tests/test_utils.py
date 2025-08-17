import unittest
import os
import tempfile
from catcli.utils.config import get_config
from catcli.utils.progress import progress_bar

class TestUtils(unittest.TestCase):
    
    def test_get_config_default(self):
        """Test getting config with defaults."""
        # Save original env var
        original_workdir = os.environ.get('CATCLI_WORKDIR')
        original_workers = os.environ.get('CATCLI_NUM_WORKERS')
        
        # Clear env vars for test
        if 'CATCLI_WORKDIR' in os.environ:
            del os.environ['CATCLI_WORKDIR']
        if 'CATCLI_NUM_WORKERS' in os.environ:
            del os.environ['CATCLI_NUM_WORKERS']
        
        try:
            config = get_config()
            
            # Check defaults
            self.assertIn('.catalogue-cli', config['workdir'])
            self.assertEqual(config['num_workers'], 8)
        finally:
            # Restore env vars
            if original_workdir:
                os.environ['CATCLI_WORKDIR'] = original_workdir
            if original_workers:
                os.environ['CATCLI_NUM_WORKERS'] = original_workers
    
    def test_get_config_env_override(self):
        """Test getting config with environment overrides."""
        # Save original env var
        original_workdir = os.environ.get('CATCLI_WORKDIR')
        original_workers = os.environ.get('CATCLI_NUM_WORKERS')
        
        try:
            # Set test env vars
            os.environ['CATCLI_WORKDIR'] = '/tmp/test_catalogue'
            os.environ['CATCLI_NUM_WORKERS'] = '4'
            
            config = get_config()
            
            # Check overrides
            self.assertEqual(config['workdir'], '/tmp/test_catalogue')
            self.assertEqual(config['num_workers'], 4)
        finally:
            # Restore env vars
            if original_workdir:
                os.environ['CATCLI_WORKDIR'] = original_workdir
            else:
                if 'CATCLI_WORKDIR' in os.environ:
                    del os.environ['CATCLI_WORKDIR']
                    
            if original_workers:
                os.environ['CATCLI_NUM_WORKERS'] = original_workers
            else:
                if 'CATCLI_NUM_WORKERS' in os.environ:
                    del os.environ['CATCLI_NUM_WORKERS']
    
    def test_progress_bar(self):
        """Test progress bar context manager."""
        # This is a basic test - in practice, you'd want to check
        # that the progress bar behaves correctly
        with progress_bar(10, "Testing") as pbar:
            self.assertIsNotNone(pbar)
            pbar.update(5)
            pbar.update(5)

if __name__ == '__main__':
    unittest.main()