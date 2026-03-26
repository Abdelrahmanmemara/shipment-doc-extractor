"""
Edge-case tests for the Shipment Document Extractor.

Budget: max 10 extract_from_text() calls (~$0.10 total, well under $0.20).
Run:  .venv/bin/python test_edge_cases.py
"""

import sys
import traceback
from models import DocumentType, ShipmentData
from extractor import extract_from_text

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

results: list[tuple[str, bool, str]] = []  # (name, passed, detail)


def check(name: str, condition: bool, detail: str = ""):
    """Record a single assertion without crashing."""
    results.append((name, condition, detail))
    tag = "PASS" if condition else "FAIL"
    msg = f"  [{tag}] {name}"
    if detail:
        msg += f"  -- {detail}"
    print(msg)


def print_summary():
    passed = sum(1 for _, ok, _ in results if ok)
    total = len(results)
    print("\n" + "=" * 60)
    print(f"SUMMARY: {passed}/{total} passed")
    if passed == total:
        print("All tests passed!")
    else:
        print("Failures:")
        for name, ok, detail in results:
            if not ok:
                print(f"  - {name}: {detail}")
    print("=" * 60)


# ===================================================================
# TEST 1  --  Bill of Lading detection + full field extraction
#             Also checks: port fields, carrier, vessel, incoterms
# ===================================================================
def test_bill_of_lading():
    print("\n--- Test 1: Bill of Lading (full fields) ---")
    text = """
    BILL OF LADING  No. MAEU-BL-2025-78341

    Date of Issue: 2025-11-15

    Shipper:
        Rotterdam Chemicals B.V.
        Havenstraat 12
        3011 Rotterdam, Netherlands

    Consignee:
        Shanghai Import Co., Ltd
        88 Pudong Avenue
        Shanghai, China

    Carrier: Maersk Line
    Vessel: Maersk Edinburgh
    Port of Loading: Rotterdam
    Port of Discharge: Shanghai

    Goods:
    1) 200 drums of Industrial Solvent, 4500 kg, HS 2901.10
    2) 50 pallets of Polymer Resin, 12000 kg, HS 3901.20

    Total Weight: 16500 kg
    Incoterms: FOB Rotterdam
    Declared Value: EUR 185,000.00
    """
    result = extract_from_text(text)

    check("BL: document_type", result.document_type == DocumentType.BILL_OF_LADING,
          f"got {result.document_type}")
    check("BL: document_number", result.document_number is not None and "78341" in result.document_number,
          f"got {result.document_number}")
    check("BL: date parsed", result.date is not None and result.date.startswith("2025-11-15"),
          f"got {result.date}")
    check("BL: shipper company", result.shipper is not None and "Rotterdam" in (result.shipper.company or ""),
          f"got {result.shipper}")
    check("BL: consignee country", result.consignee is not None and "China" in (result.consignee.country or ""),
          f"got {result.consignee}")
    check("BL: carrier", result.carrier is not None and "Maersk" in result.carrier,
          f"got {result.carrier}")
    check("BL: vessel", result.vessel_or_flight is not None and "Edinburgh" in result.vessel_or_flight,
          f"got {result.vessel_or_flight}")
    check("BL: port_of_loading", result.port_of_loading is not None and "Rotterdam" in result.port_of_loading,
          f"got {result.port_of_loading}")
    check("BL: port_of_discharge", result.port_of_discharge is not None and "Shanghai" in result.port_of_discharge,
          f"got {result.port_of_discharge}")
    check("BL: 2 cargo items", len(result.cargo_items) == 2,
          f"got {len(result.cargo_items)}")
    check("BL: HS code present", any(c.hs_code and "2901" in c.hs_code for c in result.cargo_items),
          f"hs_codes: {[c.hs_code for c in result.cargo_items]}")
    check("BL: total_weight_kg", result.total_weight_kg is not None and abs(result.total_weight_kg - 16500) < 1,
          f"got {result.total_weight_kg}")
    check("BL: incoterms", result.incoterms is not None and "FOB" in result.incoterms.upper(),
          f"got {result.incoterms}")
    check("BL: currency EUR", result.currency is not None and "EUR" in result.currency.upper(),
          f"got {result.currency}")
    check("BL: total_value", result.total_value is not None and abs(result.total_value - 185000) < 1,
          f"got {result.total_value}")
    check("BL: high confidence", result.extraction_confidence >= 0.8,
          f"got {result.extraction_confidence}")


# ===================================================================
# TEST 2  --  CMR detection
# ===================================================================
def test_cmr():
    print("\n--- Test 2: CMR Consignment Note ---")
    text = """
    CMR CONSIGNMENT NOTE  Nr. CMR-DE-2025-4412

    Datum: 08.03.2025

    Absender (Sender):
        Müller Maschinenbau GmbH
        Industrieweg 7, 40210 Düsseldorf, Germany

    Empfänger (Consignee):
        Van den Berg Logistics
        Keizersgracht 99, 1015 Amsterdam, Netherlands

    Carrier: DHL Freight
    Vehicle registration: DE-AB-1234

    Goods:
    - 1x CNC Milling Machine, 2350 kg

    Total Weight: 2350 kg
    """
    result = extract_from_text(text)

    check("CMR: document_type", result.document_type == DocumentType.CMR,
          f"got {result.document_type}")
    check("CMR: document_number", result.document_number is not None and "4412" in result.document_number,
          f"got {result.document_number}")
    check("CMR: shipper country DE", result.shipper is not None and "Germany" in (result.shipper.country or "").title(),
          f"got {result.shipper}")
    check("CMR: consignee city Amsterdam",
          result.consignee is not None and "Amsterdam" in (result.consignee.city or ""),
          f"got {result.consignee}")
    check("CMR: carrier DHL", result.carrier is not None and "DHL" in result.carrier.upper(),
          f"got {result.carrier}")


# ===================================================================
# TEST 3  --  Commercial Invoice + different currency (GBP) + large value
# ===================================================================
def test_commercial_invoice_gbp():
    print("\n--- Test 3: Commercial Invoice (GBP, large value) ---")
    text = """
    COMMERCIAL INVOICE
    Invoice No: INV-UK-88210
    Date: 28 February 2025

    Seller:
        British Steel Exports Ltd
        14 King's Road, London, United Kingdom

    Buyer:
        Al Jazeera Construction LLC
        PO Box 4410, Dubai, UAE

    Description of Goods:
    1. Structural steel beams (I-beam HEA 300) - 500 pcs - 125,000 kg - HS 7216.33
    2. Steel reinforcement bars (rebar 12mm) - 10,000 pcs - 78,500 kg - HS 7214.20
    3. Galvanized steel sheets (2mm) - 2,000 sheets - 44,000 kg - HS 7210.49

    Total Gross Weight: 247,500 kg
    Total Value: GBP 1,450,000.00
    Incoterms: CIF Dubai
    """
    result = extract_from_text(text)

    check("INV: document_type", result.document_type == DocumentType.COMMERCIAL_INVOICE,
          f"got {result.document_type}")
    check("INV: 3+ cargo items", len(result.cargo_items) >= 3,
          f"got {len(result.cargo_items)} items")
    check("INV: currency GBP", result.currency is not None and "GBP" in result.currency.upper(),
          f"got {result.currency}")
    check("INV: large total_value", result.total_value is not None and abs(result.total_value - 1450000) < 10,
          f"got {result.total_value}")
    check("INV: total_weight large", result.total_weight_kg is not None and abs(result.total_weight_kg - 247500) < 10,
          f"got {result.total_weight_kg}")
    check("INV: CIF incoterms", result.incoterms is not None and "CIF" in result.incoterms.upper(),
          f"got {result.incoterms}")
    check("INV: buyer country UAE",
          result.consignee is not None and "UAE" in (result.consignee.country or "").upper(),
          f"got {result.consignee}")


# ===================================================================
# TEST 4  --  Packing List detection
# ===================================================================
def test_packing_list():
    print("\n--- Test 4: Packing List ---")
    text = """
    PACKING LIST
    Reference: PL-2025-0091

    Shipper: Yamaha Motor Europe N.V., Schiphol, Netherlands
    Consignee: MotoWorld Imports, Lisbon, Portugal

    | Item | Qty | Description          | Net Weight |
    |------|-----|----------------------|------------|
    | 1    | 20  | Motorcycle Engines   | 1800 kg    |
    | 2    | 50  | Exhaust Systems      | 750 kg     |
    | 3    | 100 | Brake Assemblies     | 400 kg     |
    | 4    | 200 | Headlight Units      | 300 kg     |

    Total Net Weight: 3250 kg
    Total Packages: 45 pallets
    """
    result = extract_from_text(text)

    check("PL: document_type", result.document_type == DocumentType.PACKING_LIST,
          f"got {result.document_type}")
    check("PL: 4 cargo items", len(result.cargo_items) >= 4,
          f"got {len(result.cargo_items)}")
    check("PL: total_weight", result.total_weight_kg is not None and abs(result.total_weight_kg - 3250) < 10,
          f"got {result.total_weight_kg}")
    check("PL: shipper company Yamaha",
          result.shipper is not None and "Yamaha" in (result.shipper.company or ""),
          f"got {result.shipper}")


# ===================================================================
# TEST 5  --  Air Waybill detection + USD currency
# ===================================================================
def test_airway_bill():
    print("\n--- Test 5: Air Waybill (USD) ---")
    text = """
    AIR WAYBILL  AWB 074-12345678

    Date: 2025-06-01

    Shipper: PharmaCorp Inc., 200 Innovation Dr, Boston MA 02101, USA
    Consignee: EuroPharma GmbH, Berliner Str. 5, 60311 Frankfurt, Germany

    Carrier: Lufthansa Cargo
    Flight: LH8401
    Airport of Departure: BOS (Boston Logan)
    Airport of Destination: FRA (Frankfurt)

    Goods:
    - Temperature-controlled pharmaceuticals, 12 boxes, 180.5 kg, HS 3004.90

    Total Weight: 180.5 kg
    Declared Value: USD 320,000.00
    """
    result = extract_from_text(text)

    check("AWB: document_type", result.document_type == DocumentType.AIRWAY_BILL,
          f"got {result.document_type}")
    check("AWB: document_number has 074",
          result.document_number is not None and "074" in result.document_number,
          f"got {result.document_number}")
    check("AWB: flight parsed",
          result.vessel_or_flight is not None and "8401" in result.vessel_or_flight,
          f"got {result.vessel_or_flight}")
    check("AWB: currency USD", result.currency is not None and "USD" in result.currency.upper(),
          f"got {result.currency}")
    check("AWB: decimal weight 180.5",
          result.total_weight_kg is not None and abs(result.total_weight_kg - 180.5) < 0.1,
          f"got {result.total_weight_kg}")
    check("AWB: departure airport",
          result.port_of_loading is not None and "BOS" in result.port_of_loading.upper(),
          f"got {result.port_of_loading}")


# ===================================================================
# TEST 6  --  Minimal / sparse text  -->  low confidence expected
# ===================================================================
def test_minimal_text():
    print("\n--- Test 6: Minimal text (low confidence) ---")
    text = """
    Shipment ref 99021
    50 boxes to Warsaw
    """
    result = extract_from_text(text)

    check("MIN: returns a result", result is not None)
    check("MIN: confidence below 0.8", result.extraction_confidence < 0.8,
          f"got {result.extraction_confidence}")
    check("MIN: shipper is None or empty",
          result.shipper is None or result.shipper.company is None,
          f"got {result.shipper}")
    check("MIN: cargo_items has something", len(result.cargo_items) >= 1,
          f"got {len(result.cargo_items)}")


# ===================================================================
# TEST 7  --  Messy / noisy text with typos and mixed languages
# ===================================================================
def test_messy_noisy_text():
    print("\n--- Test 7: Messy/noisy text (typos, mixed languages) ---")
    text = """
    *** CONNOSSEMENTO / BILL OF LADNG ***  << note: typo intentional

    B/L nr: MSCU-99182-X
    Dta: 15/01/2025

    Mittente (shipper): Oliveira & Filhos Lda.
      Rua das Flores 22, 4000 Porto, PORTUGAL

    Destinatário (cnee): Fresh Foods Import BV
      Marconistraat 8, 3029 Rotterdam, NEDERLAND

    Nave/vessel: MSC Fantasia
    Porto di carico: Leixões
    Porto scarico: Rotterdam

    Merce:  150 palletten   olio d'oliva extra vergine
            totaal gewicht 9200 kgs
            HS-code 1509.10

    Waarde / value: EUR 74.500,00
    """
    result = extract_from_text(text)

    check("MESSY: detected as BL", result.document_type == DocumentType.BILL_OF_LADING,
          f"got {result.document_type}")
    check("MESSY: document_number found", result.document_number is not None and "99182" in result.document_number,
          f"got {result.document_number}")
    check("MESSY: shipper country Portugal",
          result.shipper is not None and "Portugal" in (result.shipper.country or "").title(),
          f"got {result.shipper}")
    check("MESSY: vessel MSC Fantasia",
          result.vessel_or_flight is not None and "Fantasia" in result.vessel_or_flight,
          f"got {result.vessel_or_flight}")
    check("MESSY: weight ~9200",
          result.total_weight_kg is not None and abs(result.total_weight_kg - 9200) < 50,
          f"got {result.total_weight_kg}")
    check("MESSY: value ~74500",
          result.total_value is not None and abs(result.total_value - 74500) < 100,
          f"got {result.total_value}")


# ===================================================================
# TEST 8  --  Missing critical fields (no shipper, no date, no value)
#             Combined with weight in lbs to test unit handling
# ===================================================================
def test_missing_fields_and_lbs():
    print("\n--- Test 8: Missing fields + weight in lbs ---")
    text = """
    COMMERCIAL INVOICE

    Consignee: Nordic Timber AS, Oslo, Norway

    1. Pine lumber planks, 500 pcs, 22,000 lbs
    2. Birch veneer sheets, 1000 pcs, 8,800 lbs

    Total weight: 30,800 lbs
    """
    result = extract_from_text(text)

    check("MISS: still returns a result", result is not None)
    check("MISS: detected as commercial invoice",
          result.document_type == DocumentType.COMMERCIAL_INVOICE,
          f"got {result.document_type}")
    check("MISS: shipper is None or empty",
          result.shipper is None or result.shipper.company is None,
          f"got {result.shipper}")
    check("MISS: date is None", result.date is None, f"got {result.date}")
    check("MISS: total_value is None", result.total_value is None, f"got {result.total_value}")
    check("MISS: consignee Norway",
          result.consignee is not None and "Norway" in (result.consignee.country or "").title(),
          f"got {result.consignee}")
    # Weight field is weight_kg -- the LLM may or may not convert lbs to kg.
    # Either way it should populate total_weight_kg with some numeric value.
    check("MISS: total_weight_kg is numeric",
          result.total_weight_kg is not None and result.total_weight_kg > 0,
          f"got {result.total_weight_kg}")
    check("MISS: 2 cargo items", len(result.cargo_items) >= 2,
          f"got {len(result.cargo_items)}")
    check("MISS: confidence < 0.9 (missing fields)",
          result.extraction_confidence < 0.9,
          f"got {result.extraction_confidence}")


# ===================================================================
# RUNNER
# ===================================================================
def main():
    print("=" * 60)
    print("EDGE CASE TESTS — Shipment Document Extractor")
    print("Budget: max 8 API calls (~$0.08)")
    print("=" * 60)

    tests = [
        ("Bill of Lading (full fields)", test_bill_of_lading),
        ("CMR Consignment Note", test_cmr),
        ("Commercial Invoice (GBP, large values, 3+ items)", test_commercial_invoice_gbp),
        ("Packing List (table format)", test_packing_list),
        ("Air Waybill (USD, decimals, flight)", test_airway_bill),
        ("Minimal text (low confidence)", test_minimal_text),
        ("Messy/noisy text (typos, mixed languages)", test_messy_noisy_text),
        ("Missing fields + lbs units", test_missing_fields_and_lbs),
    ]

    for label, fn in tests:
        try:
            fn()
        except Exception:
            print(f"\n  [ERROR] {label} raised an exception:")
            traceback.print_exc()
            results.append((f"{label} (exception)", False, "unhandled exception"))

    print_summary()

    # Exit code: 0 if all passed, 1 otherwise
    sys.exit(0 if all(ok for _, ok, _ in results) else 1)


if __name__ == "__main__":
    main()
