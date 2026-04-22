"""
CrimeSenseAI — Dashboard Routes
Provides aggregated statistics for the command dashboard.
"""

from fastapi import APIRouter
from backend.data_loader import get_data

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])


@router.get("/stats")
def get_dashboard_stats():
    """Return all dashboard statistics in a single call."""
    df = get_data()

    total_incidents = len(df)
    total_arrests = int(df["Arrest"].sum())
    total_domestic = int(df["Domestic"].sum())

    # Risk level distribution
    risk_dist = df["RiskLevel"].value_counts().to_dict()
    risk_distribution = {
        "Critical": risk_dist.get("Critical", 0),
        "High": risk_dist.get("High", 0),
        "Medium": risk_dist.get("Medium", 0),
        "Low": risk_dist.get("Low", 0),
    }

    # High risk count
    high_risk_count = risk_distribution["Critical"] + risk_distribution["High"]

    # Crime type breakdown (top 10)
    crime_types = (
        df["Primary Type"]
        .value_counts()
        .head(10)
        .to_dict()
    )
    crime_type_breakdown = [
        {"type": k, "count": int(v)} for k, v in crime_types.items()
    ]

    # Unique crime types count
    unique_crime_types = df["Primary Type"].nunique()

    # Yearly trend
    yearly_trend = (
        df.groupby("Year")
        .size()
        .sort_index()
        .to_dict()
    )
    yearly_trend_data = [
        {"year": int(k), "count": int(v)} for k, v in yearly_trend.items()
    ]

    # Top hotspot areas (by Block prefix — take first part of address)
    df_blocks = df.copy()
    df_blocks["Area"] = df_blocks["Block"].str.extract(r'\d+XX\s+(.*)', expand=False).fillna(df_blocks["Block"])
    top_areas = (
        df_blocks["Area"]
        .value_counts()
        .head(8)
        .to_dict()
    )
    hotspot_areas = [
        {
            "area": k,
            "count": int(v),
            "risk_score": round(
                float(df_blocks[df_blocks["Area"] == k]["RiskScore"].mean()), 2
            ),
        }
        for k, v in top_areas.items()
    ]

    # Recent incidents (last 15)
    recent = df.head(15)
    recent_incidents = []
    for _, row in recent.iterrows():
        recent_incidents.append({
            "crime_id": row["CrimeID"],
            "type": row["Primary Type"],
            "location": row["Block"],
            "date": row["DateStr"],
            "risk_level": row["RiskLevel"],
            "risk_score": float(row["RiskScore"]),
            "arrest": bool(row["Arrest"]),
        })

    # Hourly distribution (for peak time analysis)
    hourly = df["Hour"].value_counts().sort_index().to_dict()
    hourly_distribution = [
        {"hour": int(k), "count": int(v)} for k, v in hourly.items()
    ]

    # Day of week distribution
    dow_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    dow = df["DayOfWeek"].value_counts()
    day_distribution = [
        {"day": d, "count": int(dow.get(d, 0))} for d in dow_order
    ]

    return {
        "total_incidents": total_incidents,
        "total_arrests": total_arrests,
        "total_domestic": total_domestic,
        "high_risk_count": high_risk_count,
        "unique_crime_types": unique_crime_types,
        "risk_distribution": risk_distribution,
        "crime_type_breakdown": crime_type_breakdown,
        "yearly_trend": yearly_trend_data,
        "hotspot_areas": hotspot_areas,
        "recent_incidents": recent_incidents,
        "hourly_distribution": hourly_distribution,
        "day_distribution": day_distribution,
    }
