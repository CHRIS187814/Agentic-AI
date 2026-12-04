"""Write the auto-generated OpenAPI specification to openapi.json.

Run:  python export_openapi.py
"""
import json

from main import app

with open("openapi.json", "w", encoding="utf-8") as f:
    json.dump(app.openapi(), f, indent=2)
print("Saved openapi.json")
