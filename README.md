# Shipment Document Extractor

**Automatically extract structured data from logistics documents using AI.**

A freight forwarder processing 300 shipment documents per month typically has one person spending 3 hours per day on manual data entry. This tool reads a Bill of Lading, CMR form, commercial invoice, or packing list and returns clean, structured JSON in seconds — saving 50+ hours per month.

## What It Does

Upload any logistics document (PDF, image, or plain text) and get back structured data:

- Document type identification (Bill of Lading, CMR, Commercial Invoice, Packing List, Airway Bill)
- Shipper and consignee details (company, address, city, country)
- Carrier, vessel/flight, ports of loading and discharge
- Cargo details (description, quantity, weight, HS codes)
- Incoterms, currency, total value
- Confidence score so you know when to review manually

### Before & After

| Before | After |
|--------|-------|
| Open PDF in viewer | Upload to API |
| Read each field manually | AI extracts all fields |
| Type into spreadsheet/ERP | Get structured JSON instantly |
| 10-15 minutes per document | 3 seconds per document |
| Human errors in data entry | Consistent, validated output |

## How to Run

### 1. Clone and install

```bash
git clone https://github.com/Abdelrahmanmemara/shipment-doc-extractor.git
cd shipment-doc-extractor
uv sync
```

### 2. Add your API key

```bash
echo "ANTHROPIC_API_KEY=your_key_here" > .env
```

Get your key from [console.anthropic.com](https://console.anthropic.com).

### 3. Start the API

```bash
.venv/bin/uvicorn api:app --reload
```

Open [http://localhost:8000/docs](http://localhost:8000/docs) for the interactive API interface.

### 4. Try it out

**Upload a document:**
```bash
curl -X POST http://localhost:8000/extract/document \
  -F "file=@your_document.pdf;type=application/pdf"
```

**Extract from text:**
```bash
curl -X POST http://localhost:8000/extract/text \
  -H "Content-Type: application/json" \
  -d '{"text": "BOL Number: RTM-2026-001\nFrom: Rotterdam Freight BV\nTo: Shanghai Cold Chain Ltd\nCargo: 24 pallets frozen fish, 12400 kg"}'
```

## Example Output

```json
{
  "document_type": "bill_of_lading",
  "document_number": "2109992723",
  "date": "2021-09-13",
  "shipper": {
    "company": "Example Pick Up Company",
    "street": "123 Pick Up Street",
    "city": "Vancouver",
    "country": "Canada"
  },
  "consignee": {
    "company": "Example Delivery Company",
    "street": "123 Delivery Street",
    "city": "Toronto",
    "country": "Canada"
  },
  "carrier": "EXAMPLE CARRIER",
  "cargo_items": [
    {
      "description": "Example Goods",
      "quantity": 1.0,
      "unit": "Pallet",
      "weight_kg": 136.08
    }
  ],
  "total_weight_kg": 136.08,
  "extraction_confidence": 0.9
}
```

## Supported Document Types

| Document | What Gets Extracted |
|----------|-------------------|
| Bill of Lading | Shipper, consignee, vessel, ports, cargo, weight |
| CMR Consignment Note | Sender, receiver, carrier, loading/delivery points |
| Commercial Invoice | Buyer, seller, goods, value, currency, incoterms |
| Packing List | Items, quantities, weights, dimensions |
| Airway Bill | Shipper, consignee, flight, airports, cargo |

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/extract/document` | Upload PDF, PNG, JPG, or WEBP |
| POST | `/extract/text` | Send plain text or email body |
| GET | `/health` | Health check |

## Tech Stack

- **Python 3.11** with FastAPI
- **Claude API** (Anthropic) for document understanding
- **Pydantic** for output validation

## Demo Video

[Watch the 2-minute demo](#) <!-- Replace with your Loom link -->

---

Built by [Abdelrahman](https://github.com/Abdelrahmanmemara) as part of an AI consultancy portfolio focused on logistics automation for Dutch SMEs.
