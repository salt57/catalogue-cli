import unittest
import os
from catcli.transforms.registry import TransformRegistry

class TestTransformRegistry(unittest.TestCase):
    
    def test_transform_discovery(self):
        """Test that transforms are properly discovered."""
        registry = TransformRegistry()
        
        # Check that we have some transforms
        transforms = registry.list_transforms()
        self.assertGreater(len(transforms), 0)
        
        # Check that known transforms are present
        transform_names = [t.replace('.', '_') for t in transforms]
        self.assertIn('text_lowercase', transform_names)
        self.assertIn('text_uppercase', transform_names)
        self.assertIn('text_normalize', transform_names)
        self.assertIn('audio_resample', transform_names)
    
    def test_get_transform(self):
        """Test getting a transform by name."""
        registry = TransformRegistry()
        
        # Get a known transform
        transform_func = registry.get_transform('text_lowercase')
        self.assertTrue(callable(transform_func))
        
        # Test that it works
        entry = {"text": "Hello World"}
        result = transform_func(entry)
        self.assertEqual(result["text"], "hello world")
    
    def test_unknown_transform(self):
        """Test handling of unknown transforms."""
        registry = TransformRegistry()
        
        # Should raise ValueError for unknown transform
        with self.assertRaises(ValueError):
            registry.get_transform('unknown_transform')

if __name__ == '__main__':
    unittest.main()