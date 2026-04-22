"""
CrimeSenseAI — Records Routes
Provides paginated, searchable, filterable crime records.
"""

from fastapi import APIRouter, Query
from backend.data_loader import get_data, get_crime_types

router = APIRouter(prefix="/api/records", tags=["Records"])


@router.get("")
def get_records(
    page: int = Query(1, ge=1),
    per_page: int = Query(25, ge=5, le=100),
    search: str = Query("", description="Search across Case Number, Block, Crime Type"),
    crime_type: str = Query("", description="Filter by crime type"),
    risk_level: str = Query("", description="Filter by risk level"),
):
    """Return paginated crime records with search and filter support."""
    df = get_data()

    # Apply filters
    if search:
        search_lower = search.lower()
        mask = (
            df["Case Number"].str.lower().str.contains(search_lower, na=False) |
            df["Block"].str.lower().str.contains(search_lower, na=False) |
            df["Primary Type"].str.lower().str.contains(search_lower, na=False) |
            df["CrimeID"].str.lower().str.contains(search_lower, na=False) |
            df["Description"].str.lower().str.contains(search_lower, na=False)
        )
        df = df[mask]

    if crime_type:
        df = df[df["Primary Type"] == crime_type]

    if risk_level:
        df = df[df["RiskLevel"] == risk_level]

    total = len(df)
    total_pages = max(1, (total + per_page - 1) // per_page)
    page = min(page, total_pages)

    start = (page - 1) * per_page
    end = start + per_page
    page_data = df.iloc[start:end]

    records = []
    for _, row in page_data.iterrows():
        records.append({
            "crime_id": row["CrimeID"],
            "case_number": row["Case Number"],
            "type": row["Primary Type"],
            "description": row["Description"],
            "location": row["Block"],
            "location_desc": row["Location Description"],
            "date": row["DateStr"],
            "risk_score": float(row["RiskScore"]),
            "risk_level": row["RiskLevel"],
            "arrest": bool(row["Arrest"]),
            "domestic": bool(row["Domestic"]),
            "district": int(row["District"]),
        })

    return {
        "records": records,
        "total": total,
        "page": page,
        "per_page": per_page,
        "total_pages": total_pages,
    }


@router.get("/crime-types")
def list_crime_types():
    """Return all unique crime types for filter dropdowns."""
    return {"crime_types": get_crime_types()}
