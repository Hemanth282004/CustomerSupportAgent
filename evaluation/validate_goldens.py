import json
from pathlib import Path

# Locate the golden dataset
BASE_DIR = Path(__file__).resolve().parent
GOLDEN_FILE= BASE_DIR / "goldens.json"

# Load the JSON file

with open(GOLDEN_FILE, "r", encoding="utf-8") as file:
    goldens = json.load(file)

# Validate the dataset
required_fields = {
    "id",
    "stage",
    "category",
    "input",
    "expected_action",
    "must_not"
}

for test_case in goldens:
    missing_fields = required_fields - test_case.keys()

    if missing_fields:
        raise ValueError(
            f"{test_case.get('id', 'Unknown')}: Missing fields {missing_fields}"
        )

# Display results
print(f"Total golden test cases: {len(goldens)}")

for test_case in goldens:
    print(f"{test_case['id']} | {test_case['category']} | {test_case['expected_action']}")