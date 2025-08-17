import os
import importlib.util
from typing import Callable, Dict

class TransformRegistry:
    def __init__(self):
        self.transforms: Dict[str, Callable] = {}
        self._discover_transforms()

    def _discover_transforms(self):
        """Dynamically discover and register transforms."""
        transforms_dir = os.path.dirname(__file__)
        
        for root, dirs, files in os.walk(transforms_dir):
            for file in files:
                if file.endswith('.py') and not file.startswith('__'):
                    module_path = os.path.join(root, file)
                    relative_path = os.path.relpath(module_path, transforms_dir)
                    module_name = relative_path.replace(os.path.sep, '.')[:-3]
                    
                    try:
                        # Import the module
                        spec = importlib.util.spec_from_file_location(
                            f"catcli.transforms.{module_name}", 
                            module_path
                        )
                        module = importlib.util.module_from_spec(spec)
                        spec.loader.exec_module(module)
                        
                        # Register transform function if it exists
                        if hasattr(module, 'transform'):
                            transform_name = module_name.replace('.','_')
                            self.transforms[transform_name] = module.transform
                    except Exception as e:
                        print(f"Warning: Could not load transform from {file}: {e}")

    def get_transform(self, name: str) -> Callable:
        """Get a transform by name."""
        if name in self.transforms:
            return self.transforms[name]
        raise ValueError(f"Transform '{name}' not found")

    def list_transforms(self):
        """List all available transforms."""
        return list(self.transforms.keys())