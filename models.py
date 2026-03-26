from pydantic import BaseModel, Field
from typing import Optional
from enum import Enum


class DocumentType(str, Enum):
    BILL_OF_LADING = "bill_of_lading"
    CMR = "cmr"
    COMMERCIAL_INVOICE = "commercial_invoice"
    PACKING_LIST = "packing_list"
    AIRWAY_BILL = "airway_bill"
    UNKNOWN = "unknown"


class Address(BaseModel):
    company: Optional[str] = None
    street: Optional[str] = None
    city: Optional[str] = None
    country: Optional[str] = None
    postal_code: Optional[str] = None


class CargoItem(BaseModel):
    description: str
    quantity: Optional[float] = None
    unit: Optional[str] = None
    weight_kg: Optional[float] = None
    hs_code: Optional[str] = None


class ShipmentData(BaseModel):
    document_type: DocumentType
    document_number: Optional[str] = None
    date: Optional[str] = Field(None, description="ISO format: YYYY-MM-DD")

    shipper: Optional[Address] = None
    consignee: Optional[Address] = None
    carrier: Optional[str] = None

    vessel_or_flight: Optional[str] = None
    port_of_loading: Optional[str] = None
    port_of_discharge: Optional[str] = None

    cargo_items: list[CargoItem] = []
    total_weight_kg: Optional[float] = None

    incoterms: Optional[str] = None
    currency: Optional[str] = None
    total_value: Optional[float] = None

    extraction_confidence: float = Field(
        ..., ge=0.0, le=1.0,
        description="Confidence in the extraction: 0.0 to 1.0"
    )
