import json
import shutil

class JSONLFormat:
    def import_data(self, input_path: str, output_path: str):
        """Import data from JSONL format."""
        shutil.copy(input_path, output_path)

    def export_data(self, input_path: str, output_path: str):
        """Export data to JSONL format."""
        shutil.copy(input_path, output_path)