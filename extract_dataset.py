import csv
import re
from pathlib import Path

input_file = Path("extracted_text.txt")
output_file = Path("tractor_dataset.csv")

headers = [
    "ID", "Brand", "Model", "Year", "Age",
    "HP", "Hours", "Condition", "Trans",
    "Location", "Price (PKR)"
]

ignored = set(headers)
records = []
current_record = None

with open(input_file, "r", encoding="utf-8") as file:
    for line in file:
        value = line.strip()

        if not value:
            continue

        if value in ignored:
            continue

        if re.fullmatch(r"TR-\d+", value):
            if current_record:
                records.append(current_record)

            current_record = [value]

        elif current_record is not None:
            current_record.append(value)

if current_record:
    records.append(current_record)

valid_records = []
errors = []

for record in records:
    if len(record) == 11:
        valid_records.append(record)
    else:
        errors.append(record)

with open(output_file, "w", newline="", encoding="utf-8-sig") as file:
    writer = csv.writer(file)
    writer.writerow(headers)
    writer.writerows(valid_records)

print("\n========== DATASET REPORT ==========")
print("Total records found:", len(records))
print("Valid records:", len(valid_records))
print("Incomplete records:", len(errors))
print("CSV file created:", output_file.name)

if errors:
    print("\nFirst incomplete record:")
    print(errors[0])