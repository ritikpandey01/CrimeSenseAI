/**
 * CrimeSense AI — Live Incident Map
 * Leaflet.js map with crime markers, clustering, and heatmap overlay.
 */

window.crimeMap = null;
let markerClusterGroup = null;
let heatLayer = null;
let showMarkers = true;
let showHeatmap = false;

const MARKER_COLORS = {
    Critical: '#ef4444',
    High: '#f97316',
    Medium: '#eab308',
    Low: '#22c55e',
};

function createCircleIcon(riskLevel) {
    const color = MARKER_COLORS[riskLevel] || '#6366f1';
    return L.divIcon({
        className: 'custom-marker',
        html: `<div style="
            width: 12px; height: 12px;
            background: ${color};
            border: 2px solid rgba(255,255,255,0.8);
            border-radius: 50%;
            box-shadow: 0 0 8px ${color}88;
        "></div>`,
        iconSize: [12, 12],
        iconAnchor: [6, 6],
    });
}

async function initMap() {
    // Initialize Leaflet map centered on Chicago
    window.crimeMap = L.map('crime-map', {
        zoomControl: true,
        attributionControl: true,
    }).setView([41.8781, -87.6298], 11);
    
    // Dark tile layer
    L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png', {
        attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OSM</a> &copy; <a href="https://carto.com/">CARTO</a>',
        maxZoom: 19,
    }).addTo(window.crimeMap);
    
    // Create marker cluster group
    markerClusterGroup = L.markerClusterGroup({
        maxClusterRadius: 50,
        spiderfyOnMaxZoom: true,
        showCoverageOnHover: false,
        iconCreateFunction: function (cluster) {
            const count = cluster.getChildCount();
            let size = 'small';
            let diameter = 36;
            if (count > 100) { size = 'large'; diameter = 52; }
            else if (count > 30) { size = 'medium'; diameter = 44; }
            
            return L.divIcon({
                html: `<div style="
                    width: ${diameter}px; height: ${diameter}px;
                    background: rgba(99, 102, 241, 0.7);
                    border: 2px solid rgba(99, 102, 241, 0.9);
                    border-radius: 50%;
                    display: flex; align-items: center; justify-content: center;
                    font-family: 'Inter', sans-serif;
                    font-size: ${size === 'large' ? '13px' : '11px'};
                    font-weight: 700;
                    color: white;
                    box-shadow: 0 0 16px rgba(99, 102, 241, 0.4);
                ">${count}</div>`,
                className: 'marker-cluster-custom',
                iconSize: [diameter, diameter],
            });
        }
    });
    
    window.crimeMap.addLayer(markerClusterGroup);
    
    // Toggle buttons
    document.getElementById('btn-markers').addEventListener('click', () => {
        showMarkers = !showMarkers;
        document.getElementById('btn-markers').classList.toggle('active', showMarkers);
        if (showMarkers) {
            window.crimeMap.addLayer(markerClusterGroup);
        } else {
            window.crimeMap.removeLayer(markerClusterGroup);
        }
    });
    
    document.getElementById('btn-heatmap').addEventListener('click', () => {
        showHeatmap = !showHeatmap;
        document.getElementById('btn-heatmap').classList.toggle('active', showHeatmap);
        if (showHeatmap) {
            loadHeatmap();
        } else if (heatLayer) {
            window.crimeMap.removeLayer(heatLayer);
        }
    });
    
    // Filter handlers
    document.getElementById('map-filter-type').addEventListener('change', () => loadMapData());
    document.getElementById('map-filter-risk').addEventListener('change', () => loadMapData());
    
    // Load initial data
    loadMapData();
}

async function loadMapData() {
    const crimeType = document.getElementById('map-filter-type').value;
    const riskLevel = document.getElementById('map-filter-risk').value;
    
    const params = new URLSearchParams({
        crime_type: crimeType,
        risk_level: riskLevel,
        limit: 5000,
    });
    
    try {
        const data = await apiFetch(`/api/map/incidents?${params}`);
        renderMarkers(data.incidents);
        document.getElementById('map-count').textContent = data.total.toLocaleString();
        
        // Reload heatmap if active
        if (showHeatmap) loadHeatmap();
    } catch (err) {
        console.error('[Map] Failed to load:', err);
    }
}

function renderMarkers(incidents) {
    markerClusterGroup.clearLayers();
    
    incidents.forEach(inc => {
        const marker = L.marker([inc.lat, inc.lng], {
            icon: createCircleIcon(inc.risk_level),
        });
        
        marker.bindPopup(`
            <div class="popup-title">${inc.type}</div>
            <div class="popup-detail">
                <span class="popup-label">ID</span>
                <span class="popup-value">${inc.id}</span>
            </div>
            <div class="popup-detail">
                <span class="popup-label">Location</span>
                <span class="popup-value">${inc.location}</span>
            </div>
            <div class="popup-detail">
                <span class="popup-label">Date</span>
                <span class="popup-value">${inc.date}</span>
            </div>
            <div class="popup-detail">
                <span class="popup-label">Risk</span>
                <span class="popup-value">
                    <span class="badge ${inc.risk_level}">${inc.risk_level}</span>
                    ${inc.risk_score.toFixed(2)}
                </span>
            </div>
            <div class="popup-detail">
                <span class="popup-label">Arrest</span>
                <span class="popup-value">${inc.arrest ? '✅ Yes' : '❌ No'}</span>
            </div>
            ${inc.description ? `
            <div class="popup-detail">
                <span class="popup-label">Details</span>
                <span class="popup-value">${inc.description}</span>
            </div>` : ''}
        `, { maxWidth: 280 });
        
        markerClusterGroup.addLayer(marker);
    });
}

async function loadHeatmap() {
    const crimeType = document.getElementById('map-filter-type').value;
    const params = new URLSearchParams({ crime_type: crimeType });
    
    try {
        const data = await apiFetch(`/api/map/heatmap?${params}`);
        
        if (heatLayer) {
            window.crimeMap.removeLayer(heatLayer);
        }
        
        heatLayer = L.heatLayer(data.points, {
            radius: 20,
            blur: 25,
            maxZoom: 15,
            max: 1.0,
            gradient: {
                0.2: '#22c55e',
                0.4: '#eab308',
                0.6: '#f97316',
                0.8: '#ef4444',
                1.0: '#dc2626',
            }
        });
        
        window.crimeMap.addLayer(heatLayer);
    } catch (err) {
        console.error('[Map] Failed to load heatmap:', err);
    }
}
