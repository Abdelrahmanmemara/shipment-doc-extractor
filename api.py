from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
import tempfile
import os
from extractor import extract_from_pdf, extract_from_text
from models import ShipmentData

app = FastAPI(
    title="Shipment Document Extractor API",
    description="Extract structured data from logistics documents using AI",
    version="1.0.0",
)


@app.post("/extract/document", response_model=ShipmentData)
async def extract_document(file: UploadFile = File(...)):
    """Upload a PDF, PNG, JPG, or WEBP shipment document and get structured JSON back."""
    allowed_types = [
        "application/pdf",
        "image/png",
        "image/jpeg",
        "image/webp",
    ]
    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type: {file.content_type}. Only PDF, PNG, JPG, WEBP supported.",
        )

    with tempfile.NamedTemporaryFile(
        delete=False, suffix=os.path.splitext(file.filename)[1]
    ) as tmp:
        content = await file.read()
        tmp.write(content)
        tmp_path = tmp.name

    try:
        result = extract_from_pdf(tmp_path)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        os.unlink(tmp_path)


@app.post("/extract/text", response_model=ShipmentData)
async def extract_text(body: dict):
    """Extract shipment data from plain text or email body."""
    text = body.get("text", "")
    if not text:
        raise HTTPException(status_code=400, detail="'text' field is required")
    try:
        return extract_from_text(text)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/health")
def health():
    return {"status": "ok"}
