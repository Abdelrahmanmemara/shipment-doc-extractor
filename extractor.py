import anthropic
import base64
import json
from pathlib import Path
from models import ShipmentData
from dotenv import load_dotenv

load_dotenv()
client = anthropic.Anthropic()

SYSTEM_PROMPT = """You are an expert logistics document analyst.
Extract all relevant shipment data from the document provided.
Return ONLY valid JSON matching the schema exactly.
If a field is not present in the document, return null for that field.
For extraction_confidence: 0.9+ means all key fields found,
0.7-0.9 means most fields found, below 0.7 means partial extraction."""


def extract_from_pdf(file_path: str) -> ShipmentData:
    """Extract shipment data from a PDF or image document."""
    file_bytes = Path(file_path).read_bytes()
    file_b64 = base64.standard_b64encode(file_bytes).decode("utf-8")

    suffix = Path(file_path).suffix.lower()
    media_type = {
        ".pdf": "application/pdf",
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".webp": "image/webp",
    }.get(suffix, "application/pdf")

    schema = ShipmentData.model_json_schema()

    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=2000,
        system=SYSTEM_PROMPT,
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "document" if suffix == ".pdf" else "image",
                        "source": {
                            "type": "base64",
                            "media_type": media_type,
                            "data": file_b64,
                        },
                    },
                    {
                        "type": "text",
                        "text": (
                            "Extract all shipment data from this document.\n"
                            f"Return JSON matching this schema exactly:\n{json.dumps(schema, indent=2)}"
                        ),
                    },
                ],
            }
        ],
    )

    raw_json = response.content[0].text.strip()
    if raw_json.startswith("```"):
        raw_json = raw_json.split("```")[1]
        if raw_json.startswith("json"):
            raw_json = raw_json[4:]

    return ShipmentData.model_validate_json(raw_json)


def extract_from_text(text: str) -> ShipmentData:
    """Extract shipment data from plain text (e.g. email body)."""
    schema = ShipmentData.model_json_schema()

    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=2000,
        system=SYSTEM_PROMPT,
        messages=[
            {
                "role": "user",
                "content": (
                    f"Extract shipment data from this text:\n\n{text}\n\n"
                    f"Return JSON matching this schema exactly:\n{json.dumps(schema, indent=2)}"
                ),
            }
        ],
    )

    raw_json = response.content[0].text.strip()
    if raw_json.startswith("```"):
        raw_json = raw_json.split("```")[1]
        if raw_json.startswith("json"):
            raw_json = raw_json[4:]

    return ShipmentData.model_validate_json(raw_json)
