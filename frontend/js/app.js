/**
 * CrimeSense AI — App Router & Utilities
 * Handles SPA navigation and shared API helpers.
 */

const API_BASE = '';  // Same origin

// ── API Helper ──
async function apiFetch(endpoint, options = {}) {
    try {
        const res = await fetch(`${API_BASE}${endpoint}`, {
            headers: { 'Content-Type': 'application/json' },
            ...options,
        });
        if (!res.ok) throw new Error(`API Error: ${res.status}`);
        return await res.json();
    } catch (err) {
        console.error(`[API] ${endpoint}:`, err);
        throw err;
    }
}

// ── Number Formatting ──
function formatNumber(num) {
    if (num >= 1000000) return (num / 1000000).toFixed(1) + 'M';
    if (num >= 1000) return (num / 1000).toFixed(1) + 'K';
    return num.toLocaleString();
}

// ── Animated Counter ──
function animateCounter(element, target, duration = 1200) {
    const start = 0;
    const startTime = performance.now();
    
    function update(currentTime) {
        const elapsed = currentTime - startTime;
        const progress = Math.min(elapsed / duration, 1);
        const eased = 1 - Math.pow(1 - progress, 3); // ease-out cubic
        const current = Math.round(start + (target - start) * eased);
        element.textContent = formatNumber(current);
        
        if (progress < 1) {
            requestAnimationFrame(update);
        }
    }
    
    requestAnimationFrame(update);
}

// ── Chart.js Global Config ──
Chart.defaults.color = '#94a3b8';
Chart.defaults.borderColor = 'rgba(255, 255, 255, 0.06)';
Chart.defaults.font.family = "'Inter', sans-serif";
Chart.defaults.font.size = 11;
Chart.defaults.plugins.legend.labels.usePointStyle = true;
Chart.defaults.plugins.legend.labels.pointStyle = 'circle';
Chart.defaults.plugins.legend.labels.padding = 16;

// ── Risk Level Colors ──
const RISK_COLORS = {
    Critical: { bg: 'rgba(239, 68, 68, 0.8)', border: '#ef4444' },
    High: { bg: 'rgba(249, 115, 22, 0.8)', border: '#f97316' },
    Medium: { bg: 'rgba(234, 179, 8, 0.8)', border: '#eab308' },
    Low: { bg: 'rgba(34, 197, 94, 0.8)', border: '#22c55e' },
};

// ── SPA Router ──
const pages = ['dashboard', 'records', 'map', 'fir'];
let currentPage = 'dashboard';
let pageInitialized = {};

function navigateTo(page) {
    if (!pages.includes(page)) return;
    
    // Update nav
    document.querySelectorAll('.nav-item').forEach(item => {
        item.classList.toggle('active', item.dataset.page === page);
    });
    
    // Update pages
    document.querySelectorAll('.page').forEach(section => {
        section.classList.toggle('active', section.id === `page-${page}`);
    });
    
    currentPage = page;
    window.location.hash = page;
    
    // Initialize page on first visit
    if (!pageInitialized[page]) {
        pageInitialized[page] = true;
        switch (page) {
            case 'dashboard': initDashboard(); break;
            case 'records': initRecords(); break;
            case 'map': initMap(); break;
            case 'fir': initFIR(); break;
        }
    }
    
    // Re-trigger map resize if navigating to map
    if (page === 'map' && window.crimeMap) {
        setTimeout(() => window.crimeMap.invalidateSize(), 100);
    }
}

// ── Initialize Navigation ──
document.addEventListener('DOMContentLoaded', () => {
    // Nav click handlers
    document.querySelectorAll('.nav-item').forEach(item => {
        item.addEventListener('click', (e) => {
            e.preventDefault();
            navigateTo(item.dataset.page);
        });
    });
    
    // Handle hash navigation
    const hash = window.location.hash.slice(1);
    if (pages.includes(hash)) {
        navigateTo(hash);
    } else {
        navigateTo('dashboard');
    }
});

// Handle back/forward
window.addEventListener('hashchange', () => {
    const hash = window.location.hash.slice(1);
    if (pages.includes(hash)) {
        navigateTo(hash);
    }
});
