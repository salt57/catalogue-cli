import json
import os

class TXTFormat:
    def import_data(self, input_path: str, output_path: str):
        """Import data from TXT format (assumes one key per file)."""
        # This is a simplified implementation
        # In practice, you'd need to know which files correspond to which keys
        entries = []
        base_dir = os.path.dirname(input_path)
        
        # Look for text, audio, prompt files
        for key in ['text', 'audio', 'prompt']:
            key_file = os.path.join(base_dir, f"{key}.txt")
            if os.path.exists(key_file):
                with open(key_file, 'r', encoding='utf-8') as f:
                    lines = f.readlines()
                # Assuming each line corresponds to an entry
                for i, line in enumerate(lines):
                    if i >= len(entries):
                        entries.append({})
                    entries[i][key] = line.strip()
        
        with open(output_path, 'w') as f:
            for entry in entries:
                f.write(json.dumps(entry) + '\n')

    def export_data(self, input_path: str, output_path: str):
        """Export data to TXT format (one file per key)."""
        os.makedirs(output_path, exist_ok=True)
        
        # Read all entries
        entries = []
        with open(input_path, 'r') as f:
            for line in f:
                entries.append(json.loads(line))
        
        # Get all unique keys
        keys = set()
        for entry in entries:
            keys.update(entry.keys())
        
        # Write each key to a separate file
        for key in keys:
            key_file = os.path.join(output_path, f"{key}.txt")
            with open(key_file, 'w', encoding='utf-8') as f:
                for entry in entries:
                    value = entry.get(key, '')
                    # Convert non-string values to JSON strings
                    if not isinstance(value, str):
                        value = json.dumps(value)
                    f.write(value + '\n')
