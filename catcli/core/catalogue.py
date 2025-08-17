import os
import shutil
import json
from typing import Callable, Any, List
from catcli.core.versioning import VersionControl
from catcli.core.manifest import Manifest
from catcli.utils.progress import progress_bar
from catcli.utils.config import get_config
import multiprocessing as mp
from functools import partial

class Catalogue:
    def __init__(self, path: str):
        self.path = path
        self.manifest_path = os.path.join(path, 'manifest.jsonl')
        self.golden_path = os.path.join(path, 'golden')
        self.transforms_path = os.path.join(path, 'transforms')
        self.vc = VersionControl(self.golden_path)
        self.manifest = Manifest(self.manifest_path)
        self.config = get_config()

    def init_version_control(self):
        """Initialize version control for the golden set."""
        self.vc.init()
    
    def commit_version(self, message: str):
        """Commit a new version of the golden set."""
        self.vc.commit(message)

    def _apply_transform_to_entry(self, transform_func: Callable, entry: dict, **kwargs) -> List[dict]:
        """Apply transform to a single entry."""
        try:
            result = transform_func(entry, **kwargs)
            if isinstance(result, list):
                return result
            else:
                return [result]
        except Exception as e:
            print(f"Error processing entry: {e}")
            return [entry]  # Return original entry on error

    def apply_transform(self, transform_func: Callable[[dict], Any], output_path: str, **kwargs):
        """Apply a transformation to the catalogue with multiprocessing."""
        # Check if transform already exists
        if os.path.exists(output_path) and os.listdir(output_path):
            print("Transform already exists, skipping...")
            return

        os.makedirs(output_path, exist_ok=True)
        output_manifest_path = os.path.join(output_path, 'manifest.jsonl')
        
        # Process entries with multiprocessing
        entries = list(self.manifest.read())
        num_workers = self.config.get('num_workers', 8)
        
        # Create partial function with transform and kwargs
        process_func = partial(self._apply_transform_to_entry, transform_func, **kwargs)
        
        # Process entries in parallel
        with mp.Pool(processes=num_workers) as pool:
            with progress_bar(len(entries), "Applying transform") as pbar:
                with open(output_manifest_path, 'w') as f:
                    for i, entry in enumerate(entries):
                        results = process_func(entry)
                        for result in results:
                            f.write(json.dumps(result) + '\n')
                        pbar.update(1)
        
        print(f"Transform applied, results saved to {output_manifest_path}")

    def revert_to_version(self, version: str):
        """Revert the golden set to a previous version."""
        self.vc.checkout(version)
        # Copy reverted golden manifest back to main manifest
        shutil.copy(os.path.join(self.golden_path, 'manifest.jsonl'), self.manifest_path)
    
    def list_versions(self) -> List[str]:
        """List all versions of the catalogue."""
        return self.vc.get_history()