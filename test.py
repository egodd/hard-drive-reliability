import json
import sys

import requests

base_url = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:9696"

with open("examples.json") as f:
    examples = json.load(f)

for name, drive in examples.items():
    response = requests.post(f"{base_url}/predict", json=drive, timeout=120)
    print(name, response.json())