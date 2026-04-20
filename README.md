# CrimeSense AI
### Crime Intelligence & Predictive Analytics Platform for Law Enforcement

![Status](https://img.shields.io/badge/status-prototype-orange)
![Domain](https://img.shields.io/badge/domain-Public%20Safety%20%2F%20GovTech-darkgreen)
![Built For](https://img.shields.io/badge/built%20for-India-saffron)

---

## The Problem

Indian police departments operate without any real-time data intelligence.

- **FIRs are filed on paper.** Thousands of First Information Reports are written by hand every day — no digitization, no searchability, no way to query them.
- **No pattern recognition.** If three robberies happen in the same neighborhood across three different shifts, no officer sees the connection.
- **Purely reactive policing.** Resources are deployed after crimes occur, never where crimes are likely to occur next.
- **Data is locked in registers.** Every police station holds its own records in physical files with no central intelligence layer across stations, districts, or divisions.
- **No early warning system.** There is no mechanism to alert commanders when a threat pattern is forming — alerts only happen after something goes wrong.

The result: slow response, missed patterns, misallocated patrol resources, and preventable crimes that data could have stopped.

---

## The Solution

**CrimeSense AI** is a crime intelligence platform built specifically for police departments and law enforcement agencies. It digitizes, analyzes, and visualizes crime data — turning scattered paper records and siloed station data into a unified operational intelligence layer that commanders, investigators, and headquarters can all act on in real time.

---

## Features

### 1. Command Dashboard
The central nerve center of the platform. The dashboard gives commanders an at-a-glance view of everything happening across their jurisdiction — right now.

- **Live KPI Cards** — total incidents, active alerts, high-risk zones, and cases pending review update in real time. Each card shows a delta from the previous period so trends are immediately visible.
- **Incidents by Type Chart** — a real-time breakdown of crime categories (Theft, Assault, Burglary, Robbery, Vandalism) with weekly trend lines, so commanders can see which crime types are rising.
- **Risk Level Distribution** — a visual split of all current incidents by risk level (Critical, High, Medium, Low), helping prioritize where attention is needed.
- **Hotspot Area Rankings** — a ranked list of the highest-crime areas in the jurisdiction with incident counts and risk scores, updated continuously as new FIRs are filed.
- **Recent Activity Feed** — a live log of the last 10 incidents filed across all stations, with crime type, area, time, and severity — the fastest way to know what just happened.

---

### 2. Live Incident Map
An interactive, real-time geographic view of all crime activity across the jurisdiction.

- **Incident Pins** — every recorded crime is plotted on the map. Pin color reflects severity: red for critical, amber for high, blue for medium, grey for low.
- **Hotspot Overlay** — heat map layer shows areas of crime concentration over a selectable time window (last 24 hours, 7 days, 30 days). Commanders see density patterns, not just individual dots.
- **Area Drill-Down** — click any pin or zone to see all incidents in that area: crime type, time, risk score, and FIR reference number.
- **Cluster View** — at zoomed-out view, nearby incidents are clustered with a count badge. Zoom in to expand individual incidents.
- **Legend & Filter Controls** — filter the map by crime type, severity level, date range, or police station jurisdiction. Isolate exactly what you need to see.
- **Patrol Deployment Suggestions** — based on hotspot concentration, the map highlights where patrol units should be positioned for maximum coverage.

---

### 3. AI-Powered FIR Parser (NLP Engine)
The core AI feature of the platform. Eliminates manual data entry entirely.

- **Multilingual Input** — accepts FIR text in English, Hindi, and Marathi. Officers can type or paste exactly how they write — the AI handles the rest.
- **Automatic Entity Extraction** — the LLM reads the unstructured FIR text and extracts: Location, Crime Type, Date, Time, Suspect Description, Victim Details, and Weapon/Vehicle mentions.
- **Structured Record Generation** — extracted fields are auto-populated into a clean structured record with a unique Crime ID, ready for the database — no manual form filling.
- **Confidence Scoring** — each extracted field gets a confidence score. Fields below threshold are flagged for human review rather than auto-accepted, preventing bad data from entering the system.
- **Auto Risk Scoring** — based on crime type, time of day, location history, and suspect details, the system automatically calculates and attaches a risk score (0–1) to every new record.
- **NLP Performance Dashboard** — F1 scores per entity type (Location, Crime Type, Time, Date, Suspect) are tracked and visualized so the AI's accuracy is always measurable and auditable.
- **Processing Queue** — shows all FIRs currently being parsed, with their status, confidence level, and flagged fields requiring review.

---

### 4. Predictive Hotspot Analytics
Moves policing from reactive to proactive by forecasting where crime is likely to occur next.

- **Time-Series Crime Forecasting** — ML models trained on historical incident data predict crime volume by area for the next 24–72 hours. Displayed as a forecast chart with confidence bands.
- **Hotspot Probability Map** — areas are scored by probability of incident in the next shift. Officers can deploy proactively based on this output rather than waiting for something to happen.
- **Crime Type Prediction** — the model doesn't just predict where — it predicts what type of crime is likely, so the right unit (PCR, beat patrol, specialized squad) is dispatched.
- **Peak Time Analysis** — historical patterns broken down by day of week and hour of day for each area. Shows exactly when each zone is highest risk across a 7-day cycle.
- **Seasonal & Event Trends** — flags anomalies around festivals, public events, and seasonal patterns that historically correlate with crime spikes in the jurisdiction.
- **Model Accuracy Tracking** — prediction accuracy is measured against actual incidents after each period, keeping the model accountable and improving over time.

---

### 5. Alert Management System
A real-time threat alerting system that keeps every level of the hierarchy informed without information overload.

- **Severity-Ranked Alert Feed** — all active alerts are sorted by severity (Critical → High → Medium → Low) with color-coded badges. Critical alerts surface to the top automatically.
- **Alert Types** — covers multiple alert categories: new high-risk incident filed, hotspot threshold breach, repeat offender activity detected, unusual crime spike in an area, and system anomalies.
- **Alert Detail View** — each alert expands to show: triggering event, affected area, related incidents, recommended action, and time elapsed since trigger.
- **Acknowledge & Assign Workflow** — officers can acknowledge alerts, add notes, and assign them to specific units directly from the alert panel. Creates an audit trail of who saw what and when.
- **Alert History Chart** — a 7-day trend line of alert volume by severity level, so commanders can see if the threat environment is escalating or stabilizing.
- **Alert Distribution Breakdown** — doughnut chart showing the current split of alerts by severity, updated in real time as new alerts fire and existing ones are resolved.

---

### 6. Crime Records Database
A fully searchable, filterable database of every incident recorded across the jurisdiction.

- **Unified Record View** — all FIRs from all stations in one place. Each record shows: Crime ID, Type, Area, Date, Time, Risk Score, and Risk Level.
- **Multi-Field Search** — search by Crime ID, area name, crime type, suspect name, or any keyword from the FIR text.
- **Filter Controls** — filter the full dataset by crime type, risk level, date range, police station, or investigation status. Combine filters to narrow to exactly what you need.
- **Risk Score Column** — every record displays a numerical risk score (0–1) with a visual bar, so high-risk cases are immediately identifiable in any list view.
- **Add New Record** — officers can manually add records through a structured form when needed, with all required fields and automatic ID generation.
- **Export** — filtered record sets can be exported for reporting, court submissions, or inter-agency sharing.
- **Record Count** — always shows how many records match the current filter, so officers know the scope of what they're looking at.

---

### 7. Suspect & Incident Network Graph
A graph intelligence layer that reveals hidden connections across FIRs, suspects, and locations.

- **Node Types** — the graph plots three types of nodes: Incidents (FIR records), Suspects, and Locations. Edges between nodes represent direct connections found in the data.
- **Connection Detection** — automatically links incidents that share a suspect, a location, an MO (modus operandi), or a time window. Connections that no human would manually spot across hundreds of FIRs become visible instantly.
- **Component Analysis** — the graph is broken into connected components. A component is a cluster of incidents and suspects that are linked to each other. A large component means a coordinated or repeat-offender pattern.
- **Centrality Scoring** — nodes with many connections are flagged as high-centrality. A suspect appearing in 8 incidents across 3 areas has high centrality — the graph surfaces this automatically.
- **Isolated Node Detection** — incidents with no connections to other records are flagged as isolated, helping investigators distinguish one-off events from organized patterns.
- **Interactive Exploration** — click any node to see its full details and all its direct connections. Trace a suspect across incidents, or trace an area across suspects.

---

### 8. ML Model Management
A full model operations dashboard for managing, monitoring, and improving the AI prediction engine.

- **Model Version History** — every version of the prediction model is logged with: version number, training date, accuracy score, and status (Active / Archived). Full audit trail of how the model has evolved.
- **Accuracy & F1 Trend Chart** — line chart showing accuracy and F1 score across model versions over time. Makes it immediately clear whether the model is improving with each training run.
- **Confusion Matrix** — per-class breakdown of model predictions vs actual outcomes for each crime type. Shows exactly where the model confuses one crime type for another, guiding retraining priorities.
- **Precision & Recall by Class** — bar chart showing precision and recall separately for each crime type. Some classes may have high precision but lower recall — this view separates them.
- **Model Deployment Control** — activate a new model version or roll back to a previous one directly from the dashboard, without touching code or infrastructure.
- **Retraining Triggers** — the system flags when model accuracy drops below a threshold, prompting a retraining run with the latest incident data.

---

## Who It's For

**Police Commissioners' Offices** — jurisdiction-wide crime visibility and resource deployment intelligence.

**District & Division Commanders** — cross-station pattern detection and shift-level operational planning.

**Investigation Officers** — case linkage, suspect network mapping, and full FIR history lookup.

**State Police Headquarters** — aggregated analytics across districts for policy and resource allocation decisions.

---

## Tech Stack

| Layer | Technology |
|---|---|
| **Frontend** | React |
| **AI / NLP** | Anthropic Claude API — multilingual FIR parsing (English, Hindi, Marathi) |
| **ML Models** | Python, scikit-learn / XGBoost — crime prediction and hotspot scoring |
| **Backend** | FastAPI |
| **Database** | PostgreSQL + PostGIS (geospatial crime data) |
| **Maps** | Mapbox GL / Leaflet.js |
| **Charts** | Chart.js / Recharts |

---

## Current Status

This repository contains the **interactive UI prototype** (`crimesense.html`) — a fully navigable, single-file dashboard built to demonstrate the complete product vision.

To run: open `crimesense.html` in any modern browser. No installation, no server, no dependencies.

---

## Contact

Built in Nagpur, India.
Open an issue or reach out directly for pilot discussions or contributions.

---

*Solving a data problem that affects every police station in India.*
