"""
CrimeSenseAI — Data Loader Module
Loads, samples, and preprocesses Chicago crime CSV data.
Provides accessor functions for all route modules.
"""

import pandas as pd
import numpy as np
import os
import json
import hashlib
from pathlib import Path

# Global data store
_crime_data: pd.DataFrame = None
_stats_cache: dict = None

# Crime type to severity mapping (0.0 - 1.0)
CRIME_SEVERITY = {
    "HOMICIDE": 1.0,
    "CRIM SEXUAL ASSAULT": 0.95,
    "KIDNAPPING": 0.93,
    "ARSON": 0.90,
    "HUMAN TRAFFICKING": 0.90,
    "ROBBERY": 0.85,
    "ASSAULT": 0.80,
    "BATTERY": 0.75,
    "WEAPONS VIOLATION": 0.75,
    "SEX OFFENSE": 0.70,
    "BURGLARY": 0.65,
    "MOTOR VEHICLE THEFT": 0.60,
    "STALKING": 0.60,
    "OFFENSE INVOLVING CHILDREN": 0.60,
    "THEFT": 0.50,
    "NARCOTICS": 0.45,
    "CRIMINAL DAMAGE": 0.40,
    "PROSTITUTION": 0.35,
    "DECEPTIVE PRACTICE": 0.35,
    "CRIMINAL TRESPASS": 0.30,
    "OTHER OFFENSE": 0.30,
    "PUBLIC PEACE VIOLATION": 0.25,
    "INTERFERENCE WITH PUBLIC OFFICER": 0.25,
    "INTIMIDATION": 0.20,
    "GAMBLING": 0.15,
    "LIQUOR LAW VIOLATION": 0.15,
    "OBSCENITY": 0.10,
    "NON-CRIMINAL": 0.05,
}

RISK_LEVELS = {
    (0.75, 1.01): "Critical",
    (0.50, 0.75): "High",
    (0.25, 0.50): "Medium",
    (0.00, 0.25): "Low",
}


def _compute_risk_score(row: pd.Series) -> float:
    """Compute risk score based on crime type severity and time-of-day factor."""
    base = CRIME_SEVERITY.get(row["Primary Type"], 0.30)

    # Nighttime crimes (10 PM - 5 AM) get a slight boost
    hour = row.get("Hour", 12)
    if hour >= 22 or hour <= 5:
        base = min(base + 0.05, 1.0)

    # Domestic incidents get a slight boost
    if row.get("Domestic") == True:
        base = min(base + 0.03, 1.0)

    return round(base, 2)


def _get_risk_level(score: float) -> str:
    """Map risk score to risk level label."""
    for (lo, hi), level in RISK_LEVELS.items():
        if lo <= score < hi:
            return level
    return "Medium"


def load_data(sample_size: int = 50000) -> pd.DataFrame:
    """
    Load Chicago crime CSV data, sample, and preprocess.
    Caches the processed data for fast subsequent loads.
    """
    global _crime_data, _stats_cache

    if _crime_data is not None:
        return _crime_data

    project_root = Path(__file__).parent.parent
    cache_path = project_root / "backend" / ".data_cache.json"

    # Check if cached data exists
    if cache_path.exists():
        print("[DataLoader] Loading from cache...")
        _crime_data = pd.read_json(cache_path)
        print(f"[DataLoader] Loaded {len(_crime_data)} records from cache.")
        return _crime_data

    # Find the most recent CSV file
    data_dir = project_root / "data"
    csv_file = data_dir / "Chicago_Crimes_2012_to_2017.csv"

    if not csv_file.exists():
        # Try any CSV
        csv_files = list(data_dir.glob("*.csv"))
        if not csv_files:
            raise FileNotFoundError(f"No CSV files found in {data_dir}")
        csv_file = csv_files[-1]

    print(f"[DataLoader] Reading {csv_file.name} (this may take a moment)...")

    # Read only needed columns for efficiency
    usecols = [
        "ID", "Case Number", "Date", "Block", "Primary Type",
        "Description", "Location Description", "Arrest", "Domestic",
        "Beat", "District", "Ward", "Community Area", "Year",
        "Latitude", "Longitude"
    ]

    df = pd.read_csv(csv_file, usecols=usecols, low_memory=False)
    print(f"[DataLoader] Read {len(df)} raw records.")

    # Drop rows without coordinates
    df = df.dropna(subset=["Latitude", "Longitude"])
    df = df[df["Latitude"] != 0]

    # Sample if needed
    if len(df) > sample_size:
        df = df.sample(n=sample_size, random_state=42)
        print(f"[DataLoader] Sampled {sample_size} records.")

    # Parse dates
    df["Date"] = pd.to_datetime(df["Date"], format="mixed", dayfirst=False)
    df["Hour"] = df["Date"].dt.hour
    df["DayOfWeek"] = df["Date"].dt.day_name()
    df["Month"] = df["Date"].dt.month
    df["DateStr"] = df["Date"].dt.strftime("%m/%d/%Y %I:%M %p")

    # Compute risk scores
    df["RiskScore"] = df.apply(_compute_risk_score, axis=1)
    df["RiskLevel"] = df["RiskScore"].apply(_get_risk_level)

    # Generate CrimeSense IDs
    df = df.reset_index(drop=True)
    df["CrimeID"] = df.index.map(lambda i: f"CS-{i+1:05d}")

    # Clean up
    df["Block"] = df["Block"].fillna("Unknown")
    df["Description"] = df["Description"].fillna("")
    df["Location Description"] = df["Location Description"].fillna("")
    df["District"] = df["District"].fillna(0).astype(int)
    df["Arrest"] = df["Arrest"].astype(bool)
    df["Domestic"] = df["Domestic"].astype(bool)

    # Sort by date descending
    df = df.sort_values("Date", ascending=False).reset_index(drop=True)

    _crime_data = df

    # Cache to JSON
    print("[DataLoader] Caching processed data...")
    cache_df = df.copy()
    cache_df["Date"] = cache_df["Date"].astype(str)
    cache_df.to_json(cache_path, orient="records", indent=None)
    print(f"[DataLoader] Cached {len(_crime_data)} records.")

    return _crime_data


def get_data() -> pd.DataFrame:
    """Get the loaded crime data. Loads if not already loaded."""
    if _crime_data is None:
        load_data()
    return _crime_data


def get_crime_types() -> list:
    """Get list of unique crime types."""
    df = get_data()
    return sorted(df["Primary Type"].unique().tolist())
