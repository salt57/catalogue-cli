import json
from typing import Iterator, Dict

class Manifest:
    def __init__(self, path: str):
        self.path = path

    def read(self) -> Iterator[Dict]:
        """Read entries from the manifest."""
        with open(self.path, 'r') as f:
            for line in f:
                if line.strip():
                    yield json.loads(line)

    def write(self, entries: Iterator[Dict]):
        """Write entries to the manifest."""
        with open(self.path, 'w') as f:
            for entry in entries:
                f.write(json.dumps(entry) + '\n')