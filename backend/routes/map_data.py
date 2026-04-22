"""
CrimeSenseAI — Map Data Routes
Provides geographic incident data for the live crime map.
"""

from fastapi import APIRouter, Query
from backend.data_loader import get_data

router = APIRouter(prefix="/api/map", tags=["Map"])


@router.get("/incidents")
def get_map_incidents(
    crime_type: str = Query("", description="Filter by crime type"),
    risk_level: str = Query("", description="Filter by risk level"),
    limit: int = Query(5000, ge=100, le=10000),
):
    """Return geo-coded incidents for map markers."""
    df = get_data()

    if crime_type:
        df = df[df["Primary Type"] == crime_type]

    if risk_level:
        df = df[df["RiskLevel"] == risk_level]

    # Limit for map performance
    if len(df) > limit:
        df = df.head(limit)

    incidents = []
    for _, row in df.iterrows():
        incidents.append({
            "id": row["CrimeID"],
            "lat": float(row["Latitude"]),
            "lng": float(row["Longitude"]),
            "type": row["Primary Type"],
            "description": row["Description"],
            "location": row["Block"],
            "location_desc": row["Location Description"],
            "date": row["DateStr"],
            "risk_level": row["RiskLevel"],
            "risk_score": float(row["RiskScore"]),
            "arrest": bool(row["Arrest"]),
        })

    return {
        "incidents": incidents,
        "total": len(incidents),
    }


@router.get("/heatmap")
def get_heatmap_data(
    crime_type: str = Query("", description="Filter by crime type"),
):
    """Return lat/lng/intensity data for heatmap layer."""
    df = get_data()

    if crime_type:
        df = df[df["Primary Type"] == crime_type]

    # Return all points with intensity based on risk score
    points = []
    for _, row in df.iterrows():
        points.append([
            float(row["Latitude"]),
            float(row["Longitude"]),
            float(row["RiskScore"]),
        ])

    return {"points": points}
