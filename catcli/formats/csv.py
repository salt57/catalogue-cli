import csv
import json

class CSVFormat:
    def import_data(self, input_path: str, output_path: str):
        """Import data from CSV format."""
        with open(input_path, 'r', newline='', encoding='utf-8') as csvfile:
            reader = csv.DictReader(csvfile)
            with open(output_path, 'w') as jsonlfile:
                for row in reader:
                    jsonlfile.write(json.dumps(row) + '\n')

    def export_data(self, input_path: str, output_path: str):
        """Export data to CSV format."""
        with open(input_path, 'r') as jsonlfile:
            # Read first entry to get fieldnames
            first_line = jsonlfile.readline()
            if not first_line:
                return
            fieldnames = list(json.loads(first_line).keys())
            jsonlfile.seek(0)
            
            with open(output_path, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()
                for line in jsonlfile:
                    entry = json.loads(line)
                    writer.writerow(entry)