import os
import shutil
from typing import List
from catcli.utils.config import get_config
from catcli.utils.logging import get_logger
from catcli.core.catalogue import Catalogue
from catcli.transforms.registry import TransformRegistry
from catcli.formats.jsonl import JSONLFormat
from catcli.formats.csv import CSVFormat
from catcli.formats.txt import TXTFormat

class Repository:
    def __init__(self, workdir: str):
        self.workdir = workdir
        self.catalogues_dir = os.path.join(workdir, 'catalogues')
        self.logger = get_logger(__name__)
        self.transform_registry = TransformRegistry()
        self.formats = {
            'jsonl': JSONLFormat(),
            'csv': CSVFormat(),
            'txt': TXTFormat()
        }

    def init(self):
        """Initialize the repository."""
        os.makedirs(self.catalogues_dir, exist_ok=True)
        self.logger.info(f"Repository initialized at {self.workdir}")

    def add_catalogue(self, name: str, format: str, input_path: str):
        """Add a new catalogue."""
        catalogue_path = os.path.join(self.catalogues_dir, name)
        # Check if catalogue already exists
        if os.path.exists(catalogue_path):
            raise ValueError(f"Catalogue '{name}' already exists. Use --new-version to create a new version.")
        
        os.makedirs(catalogue_path, exist_ok=True)
        
        # Create golden directory
        golden_path = os.path.join(catalogue_path, 'golden')
        os.makedirs(golden_path, exist_ok=True)
        
        # Import data
        importer = self.formats[format]
        manifest_path = os.path.join(catalogue_path, 'manifest.jsonl')
        importer.import_data(input_path, manifest_path)
        
        # Copy to golden
        shutil.copy(manifest_path, os.path.join(golden_path, 'manifest.jsonl'))
        
        # Initialize version control
        catalogue = Catalogue(catalogue_path)
        catalogue.init_version_control()
        
        self.logger.info(f"Catalogue '{name}' added")
    
    def create_new_version(self, name: str, format: str, input_path: str):
        """Create a new version of an existing catalogue."""
        catalogue_path = os.path.join(self.catalogues_dir, name)
        
        # Check if catalogue exists
        if not os.path.exists(catalogue_path):
            raise ValueError(f"Catalogue '{name}' does not exist. Use 'add' command to create a new catalogue.")
        
        # Import new data
        importer = self.formats[format]
        manifest_path = os.path.join(catalogue_path, 'manifest.jsonl')
        importer.import_data(input_path, manifest_path)
        
        # Copy to golden
        golden_path = os.path.join(catalogue_path, 'golden')
        shutil.copy(manifest_path, os.path.join(golden_path, 'manifest.jsonl'))
        
        # Commit the new version
        catalogue = Catalogue(catalogue_path)
        catalogue.init_version_control()
        catalogue.commit_version(f"New version from {input_path}")
        
        self.logger.info(f"New version of catalogue '{name}' created")

    def list_catalogues(self) -> List[str]:
        """List all catalogues."""
        if not os.path.exists(self.catalogues_dir):
            return []
        return [name for name in os.listdir(self.catalogues_dir) 
                if os.path.isdir(os.path.join(self.catalogues_dir, name))]

    def apply_transform(self, catalogue_name: str, transform_name: str, output_name: str = None, **kwargs):
        """Apply a transformation to a catalogue."""
        catalogue_path = os.path.join(self.catalogues_dir, catalogue_name)
        if not os.path.exists(catalogue_path):
            raise ValueError(f"Catalogue '{catalogue_name}' does not exist")
        
        catalogue = Catalogue(catalogue_path)
        transform_func = self.transform_registry.get_transform(transform_name)
        
        if not output_name:
            output_name = f"{catalogue_name}_{transform_name}"
            
        output_path = os.path.join(self.catalogues_dir, output_name)
        os.makedirs(output_path, exist_ok=True)
        
        # Apply transform
        catalogue.apply_transform(transform_func, output_path, **kwargs)
        self.logger.info(f"Transform '{transform_name}' applied to '{catalogue_name}'")

    def export_catalogue(self, catalogue_name: str, format: str, output_path: str):
        """Export a catalogue in a specific format."""
        catalogue_path = os.path.join(self.catalogues_dir, catalogue_name)
        if not os.path.exists(catalogue_path):
            raise ValueError(f"Catalogue '{catalogue_name}' does not exist")
        
        exporter = self.formats[format]
        manifest_path = os.path.join(catalogue_path, 'manifest.jsonl')
        exporter.export_data(manifest_path, output_path)
        self.logger.info(f"Catalogue '{catalogue_name}' exported as {format}")

    def remove_catalogue(self, name: str):
        """Remove a catalogue."""
        catalogue_path = os.path.join(self.catalogues_dir, name)
        if os.path.exists(catalogue_path):
            shutil.rmtree(catalogue_path)
            self.logger.info(f"Catalogue '{name}' removed")
            return True
        else:
            self.logger.warning(f"Catalogue '{name}' does not exist")
            return False

    def list_versions(self, catalogue_name: str) -> List[str]:
        """List all versions of a catalogue."""
        catalogue_path = os.path.join(self.catalogues_dir, catalogue_name)
        if not os.path.exists(catalogue_path):
            raise ValueError(f"Catalogue '{catalogue_name}' does not exist")
        
        catalogue = Catalogue(catalogue_path)
        catalogue.init_version_control()
        return catalogue.list_versions()
    
    def revert_catalogue(self, catalogue_name: str, version: str):
        """Revert to a previous version."""
        catalogue_path = os.path.join(self.catalogues_dir, catalogue_name)
        if not os.path.exists(catalogue_path):
            raise ValueError(f"Catalogue '{catalogue_name}' does not exist")
        
        catalogue = Catalogue(catalogue_path)
        catalogue.init_version_control()
        catalogue.revert_to_version(version)
        self.logger.info(f"Catalogue '{catalogue_name}' reverted to version {version}")

    def compress_catalogue(self, catalogue_name: str, output_path: str):
        """Compress a catalogue."""
        catalogue_path = os.path.join(self.catalogues_dir, catalogue_name)
        if not os.path.exists(catalogue_path):
            raise ValueError(f"Catalogue '{catalogue_name}' does not exist")
        
        shutil.make_archive(output_path.replace('.tar.gz', ''), 'gztar', catalogue_path)
        self.logger.info(f"Catalogue '{catalogue_name}' compressed to {output_path}")

    def decompress_catalogue(self, archive_path: str, output_name: str):
        """Decompress a catalogue archive."""
        output_path = os.path.join(self.catalogues_dir, output_name)
        shutil.unpack_archive(archive_path, output_path)
        self.logger.info(f"Archive '{archive_path}' decompressed as '{output_name}'")