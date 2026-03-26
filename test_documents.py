"""Test the extractor against real sample logistics documents."""

from extractor import extract_from_pdf
import json
from pathlib import Path

SAMPLES_DIR = Path("samples")

documents = [
    ("Bill of Lading", "bill_of_lading_sample.pdf"),
    ("CMR Consignment Note", "cmr_consignment_note_sample.pdf"),
    ("Commercial Invoice", "commercial_invoice_sample.pdf"),
    ("Packing List", "packing_list_sample.pdf"),
]

results = []

for name, filename in documents:
    filepath = SAMPLES_DIR / filename
    if not filepath.exists():
        print(f"SKIP: {filename} not found")
        continue

    print("=" * 60)
    print(f"TESTING: {name} ({filename})")
    print("=" * 60)

    try:
        result = extract_from_pdf(str(filepath))
        output = result.model_dump()
        print(json.dumps(output, indent=2))
        print(f"\nConfidence: {result.extraction_confidence:.0%}")
        print(f"Document type detected: {result.document_type.value}")
        print(f"Shipper: {result.shipper.company if result.shipper else 'Not found'}")
        print(f"Consignee: {result.consignee.company if result.consignee else 'Not found'}")
        print(f"Cargo items: {len(result.cargo_items)}")
        results.append((name, "PASS", result.extraction_confidence, result.document_type.value))
    except Exception as e:
        print(f"\nERROR: {e}")
        results.append((name, "FAIL", 0, str(e)[:60]))

    print()

# Summary
print("=" * 60)
print("SUMMARY")
print("=" * 60)
print(f"{'Document':<25} {'Status':<8} {'Confidence':<12} {'Detected Type'}")
print("-" * 70)
for name, status, confidence, doc_type in results:
    conf_str = f"{confidence:.0%}" if isinstance(confidence, float) else "N/A"
    print(f"{name:<25} {status:<8} {conf_str:<12} {doc_type}")

passed = sum(1 for _, s, _, _ in results if s == "PASS")
print(f"\n{passed}/{len(results)} documents extracted successfully")
