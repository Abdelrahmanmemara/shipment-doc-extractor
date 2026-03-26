# Project 1: Shipment Document Extractor

## Overview
A Python application that takes logistics documents (Bill of Lading, CMR forms, commercial invoices, packing lists) and extracts key data fields into structured JSON using the Claude API.

**Real-world value**: A freight forwarder processing 300 docs/month, with one person spending 3 hours/day on manual data entry, saves 50+ hours/month. At EUR 25/hr that's EUR 1,250/month saved.

## What This Project Covers
- Calling the Claude API with PDF/image input
- Prompt engineering for structured data extraction
- Pydantic models for output validation
- Handling multi-page documents and confidence thresholds
- FastAPI endpoint for client integration

## Project Structure
```
document_extractor/
├── models.py          # Pydantic schemas (ShipmentData, Address, CargoItem, etc.)
├── extractor.py       # Core extraction logic (Claude API calls)
├── api.py             # FastAPI endpoints (/extract/document, /extract/text, /health)
├── test_extractor.py  # Test script with sample documents
├── samples/           # Sample logistics documents for testing
├── .env               # API keys (never commit)
├── requirements.txt
└── README.md          # Portfolio write-up for logistics managers
```

## Tech Stack
- **Python 3.11+**
- **anthropic** — Claude API client
- **pydantic** — output schema validation
- **fastapi + uvicorn** — API layer
- **python-dotenv** — env management
- **python-multipart** — file upload handling

## Key Decisions
- Use Claude's vision/document capabilities for PDF and image input
- Pydantic enforces strict output schema — no malformed JSON reaches the client
- Extraction confidence score (0.0–1.0) included in every response
- API accepts PDF, PNG, JPG uploads

## Portfolio Deliverables
- [ ] Public GitHub repo with README, sample docs, full code
- [ ] 2-min Loom demo: Bill of Lading in, JSON out
- [ ] Screenshot of extracted JSON for 3 different document types
- [ ] 200-word case write-up: problem, approach, result, time saved
