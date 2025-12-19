import csv
import json

# Define file names
csv_file_path = 'india_code_data.csv'
json_file_path = 'india_code_data.json'

def convert_csv_to_json(csv_path, json_path):
    data = []
    
    try:
        # 1. Read the CSV file
        with open(csv_path, encoding='utf-8') as csvf:
            # DictReader automatically uses the first row (header) as keys
            csv_reader = csv.DictReader(csvf)
            
            for row in csv_reader:
                data.append(row)
        
        # 2. Write the JSON file
        with open(json_path, 'w', encoding='utf-8') as jsonf:
            # indent=4 makes the file human-readable
            json.dump(data, jsonf, indent=4, ensure_ascii=False)
            
        print(f"Successfully converted {csv_path} to {json_path}")
        
    except FileNotFoundError:
        print(f"Error: The file {csv_path} was not found.")
    except Exception as e:
        print(f"An error occurred: {e}")

# Run the conversion
convert_csv_to_json(csv_file_path, json_file_path)