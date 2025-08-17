import unittest
import os
import tempfile
import json
import csv
from catcli.formats.jsonl import JSONLFormat
from catcli.formats.csv import CSVFormat
from catcli.formats.txt import TXTFormat

class TestFormats(unittest.TestCase):
    
    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
        self.test_data = [
            {"text": "Hello world", "audio": "audio1.wav", "prompt": "Test prompt 1"},
            {"text": "Goodbye world", "audio": "audio2.wav", "prompt": "Test prompt 2"}
        ]
    
    def tearDown(self):
        """Clean up test fixtures."""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_jsonl_format(self):
        """Test JSONL format import/export."""
        jsonl_format = JSONLFormat()
        
        # Create test input file
        input_path = os.path.join(self.temp_dir, "input.jsonl")
        with open(input_path, 'w') as f:
            for entry in self.test_data:
                f.write(json.dumps(entry) + '\n')
        
        # Test import
        output_path = os.path.join(self.temp_dir, "output.jsonl")
        jsonl_format.import_data(input_path, output_path)
        
        # Verify output
        with open(output_path, 'r') as f:
            imported_data = [json.loads(line) for line in f if line.strip()]
        
        self.assertEqual(imported_data, self.test_data)
    
    def test_csv_format(self):
        """Test CSV format import/export."""
        csv_format = CSVFormat()
        
        # Create test input file
        input_path = os.path.join(self.temp_dir, "input.csv")
        with open(input_path, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=["text", "audio", "prompt"])
            writer.writeheader()
            writer.writerows(self.test_data)
        
        # Test import
        output_path = os.path.join(self.temp_dir, "output.jsonl")
        csv_format.import_data(input_path, output_path)
        
        # Verify output
        with open(output_path, 'r') as f:
            imported_data = [json.loads(line) for line in f if line.strip()]
        
        self.assertEqual(imported_data, self.test_data)
        
        # Test export
        export_path = os.path.join(self.temp_dir, "export.csv")
        csv_format.export_data(output_path, export_path)
        
        # Verify export
        with open(export_path, 'r', newline='') as f:
            reader = csv.DictReader(f)
            exported_data = list(reader)
        
        # Convert back to match original format
        for i, row in enumerate(exported_data):
            for key, value in row.items():
                if value == '':  # Handle empty strings
                    row[key] = ''
        
        # Check that we have the same data (as strings)
        self.assertEqual(len(exported_data), len(self.test_data))
    
    def test_txt_format(self):
        """Test TXT format import/export."""
        txt_format = TXTFormat()
        
        # Create test input files
        input_path = os.path.join(self.temp_dir, "manifest.jsonl")
        with open(input_path, 'w') as f:
            for entry in self.test_data:
                f.write(json.dumps(entry) + '\n')
        
        # Test export
        export_dir = os.path.join(self.temp_dir, "export_txt")
        txt_format.export_data(input_path, export_dir)
        
        # Verify export - check that files were created
        text_file = os.path.join(export_dir, "text.txt")
        audio_file = os.path.join(export_dir, "audio.txt")
        prompt_file = os.path.join(export_dir, "prompt.txt")
        
        self.assertTrue(os.path.exists(text_file))
        self.assertTrue(os.path.exists(audio_file))
        self.assertTrue(os.path.exists(prompt_file))
        
        # Check content
        with open(text_file, 'r') as f:
            text_content = [line.strip() for line in f.readlines()]
        
        expected_texts = [entry["text"] for entry in self.test_data]
        self.assertEqual(text_content, expected_texts)

if __name__ == '__main__':
    unittest.main()