from extractor import extract_from_text
import json


# Test 1: Bill of Lading style email
print("=" * 60)
print("TEST 1: Bill of Lading (text)")
print("=" * 60)

bol_text = """
From: Rotterdam Freight BV
Consignee: Maersk Logistics Amsterdam
Vessel: MSC Gulsun
Departure: 15 March 2026, Port of Rotterdam
Arrival: Port of Shanghai
Cargo: 24 pallets frozen fish, 12,400 kg
HS Code: 0303.89
Incoterms: CIF
Total value: EUR 48,000
BOL Number: RTM-SHA-2026-0042
"""

result = extract_from_text(bol_text)
print(json.dumps(result.model_dump(), indent=2))
print(f"Confidence: {result.extraction_confidence:.0%}")


# Test 2: Commercial Invoice
print("\n" + "=" * 60)
print("TEST 2: Commercial Invoice (text)")
print("=" * 60)

invoice_text = """
COMMERCIAL INVOICE
Invoice Number: INV-2026-1847
Date: 22 March 2026

Seller: Dutch Fresh Exports B.V.
        Havenstraat 42, 3011 Rotterdam, Netherlands

Buyer: Shanghai Cold Chain Ltd
       88 Pudong Avenue, Shanghai, China

Description of Goods:
- 500 cartons of Gouda cheese, 5,000 kg, HS 0406.90
- 200 cartons of butter, 2,000 kg, HS 0405.10

Total weight: 7,000 kg
Currency: EUR
Total value: 62,500.00
Incoterms: FOB Rotterdam
"""

result2 = extract_from_text(invoice_text)
print(json.dumps(result2.model_dump(), indent=2))
print(f"Confidence: {result2.extraction_confidence:.0%}")


# Test 3: CMR (road transport)
print("\n" + "=" * 60)
print("TEST 3: CMR Consignment Note (text)")
print("=" * 60)

cmr_text = """
CMR CONSIGNMENT NOTE
CMR Number: CMR-NL-DE-0394

Sender: Logistics Park Venlo B.V.
        Industrieweg 12, 5928 Venlo, Netherlands

Consignee: Hamburg Distribution GmbH
           Hafenstrasse 7, 20457 Hamburg, Germany

Carrier: TransEurope Trucking B.V.
Place of loading: Venlo, Netherlands
Place of delivery: Hamburg, Germany
Date of shipment: 20 March 2026

Goods: 18 pallets automotive parts, 8,200 kg
       HS Code: 8708.99

Special instructions: Temperature controlled, max 25°C
"""

result3 = extract_from_text(cmr_text)
print(json.dumps(result3.model_dump(), indent=2))
print(f"Confidence: {result3.extraction_confidence:.0%}")


# Summary
print("\n" + "=" * 60)
print("SUMMARY")
print("=" * 60)
for name, r in [("Bill of Lading", result), ("Commercial Invoice", result2), ("CMR Note", result3)]:
    print(f"{name:20s} | Type: {r.document_type.value:20s} | Confidence: {r.extraction_confidence:.0%}")
