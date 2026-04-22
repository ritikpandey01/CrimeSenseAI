"""
CrimeSenseAI — FIR Parser Routes
API endpoint for parsing raw FIR text into structured records.
"""

from fastapi import APIRouter
from pydantic import BaseModel
from backend.services.nlp_parser import parse_fir, SAMPLE_FIRS

router = APIRouter(prefix="/api/fir", tags=["FIR Parser"])


class FIRInput(BaseModel):
    text: str


@router.post("/parse")
def parse_fir_text(fir: FIRInput):
    """Parse raw FIR text and return structured extraction with explanations."""
    if not fir.text.strip():
        return {"error": "FIR text cannot be empty"}

    result = parse_fir(fir.text)
    return result


@router.get("/samples")
def get_sample_firs():
    """Return sample FIR texts for demo purposes."""
    return {"samples": SAMPLE_FIRS}
