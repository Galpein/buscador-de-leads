import csv
import re
import os

input_file = 'dataset_crawler-google-places_2026-02-09_11-25-38-929.csv'
output_file = 'peluquerias_sin_web_movil.csv'

def is_target_phone(phone_str):
    if not phone_str:
        return False
    # Remove non-digit characters
    digits = re.sub(r'\D', '', phone_str)
    
    # Remove country code 34 if present at start
    if digits.startswith('34') and len(digits) > 9:
        digits = digits[2:]
        
    # Check if it starts with 91
    if digits.startswith('91'):
        return False
        
    # Must be at least 9 digits (standard Spanish length)
    if len(digits) < 9:
        return False
        
    return True

results = []

if not os.path.exists(input_file):
    print(f"Error: Input file '{input_file}' not found.")
    exit(1)

with open(input_file, mode='r', encoding='utf-8-sig') as csvfile:
    # Handle potential dirty headers
    reader = csv.DictReader(csvfile)
    
    # Normalize headers (strip quotes and whitespace)
    fieldnames = [name.strip().strip('"') for name in reader.fieldnames]
    reader.fieldnames = fieldnames
    
    print(f"Columnas detectadas (normalizadas): {fieldnames}")
    
    for row in reader:
        website = row.get('website', '').strip()
        phone = row.get('phone', '').strip()
        
        # Condition 1: No website
        if website:
            continue
            
        # Condition 2: Phone is not fixed 91
        if is_target_phone(phone):
            results.append(row)

print(f"Total encontradas: {len(results)}")
print("-" * 50)
for res in results:
    print(f"{res['title']} | Tlf: {res['phone']}")

# Write to file
if results:
    keys = reader.fieldnames
    with open(output_file, 'w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=keys)
        writer.writeheader()
        writer.writerows(results)
    print("-" * 50)
    print(f"Resultados guardados en: {output_file}")
