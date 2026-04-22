/**
 * CrimeSense AI — Dashboard Page
 * Renders KPI cards, charts, hotspot rankings, and activity feed.
 */

let chartInstances = {};

async function initDashboard() {
    try {
        const data = await apiFetch('/api/dashboard/stats');
        renderKPIs(data);
        renderCrimeTypeChart(data.crime_type_breakdown);
        renderRiskDistChart(data.risk_distribution);
        renderYearlyChart(data.yearly_trend);
        renderHourlyChart(data.hourly_distribution);
        renderDayChart(data.day_distribution);
        renderHotspots(data.hotspot_areas);
        renderActivityFeed(data.recent_incidents);
    } catch (err) {
        console.error('[Dashboard] Failed to load:', err);
    }
}

function renderKPIs(data) {
    animateCounter(document.getElementById('kpi-total'), data.total_incidents);
    animateCounter(document.getElementById('kpi-arrests'), data.total_arrests);
    animateCounter(document.getElementById('kpi-highrisk'), data.high_risk_count);
    animateCounter(document.getElementById('kpi-types'), data.unique_crime_types);
}

function renderCrimeTypeChart(breakdown) {
    const ctx = document.getElementById('chart-crime-type').getContext('2d');
    if (chartInstances['crimeType']) chartInstances['crimeType'].destroy();
    
    const colors = [
        '#6366f1', '#8b5cf6', '#a855f7', '#3b82f6', '#06b6d4',
        '#14b8a6', '#22c55e', '#eab308', '#f97316', '#ef4444'
    ];
    
    chartInstances['crimeType'] = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: breakdown.map(d => d.type),
            datasets: [{
                label: 'Incidents',
                data: breakdown.map(d => d.count),
                backgroundColor: colors.map(c => c + 'cc'),
                borderColor: colors,
                borderWidth: 1,
                borderRadius: 6,
                borderSkipped: false,
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            indexAxis: 'y',
            plugins: {
                legend: { display: false },
                tooltip: {
                    backgroundColor: 'rgba(17, 24, 39, 0.95)',
                    titleFont: { weight: '600' },
                    padding: 12,
                    cornerRadius: 8,
                    borderColor: 'rgba(255,255,255,0.1)',
                    borderWidth: 1,
                }
            },
            scales: {
                x: {
                    grid: { color: 'rgba(255,255,255,0.04)' },
                    ticks: { color: '#64748b' },
                },
                y: {
                    grid: { display: false },
                    ticks: {
                        color: '#94a3b8',
                        font: { size: 11, weight: '500' },
                    },
                }
            }
        }
    });
}

function renderRiskDistChart(dist) {
    const ctx = document.getElementById('chart-risk-dist').getContext('2d');
    if (chartInstances['riskDist']) chartInstances['riskDist'].destroy();
    
    chartInstances['riskDist'] = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: ['Critical', 'High', 'Medium', 'Low'],
            datasets: [{
                data: [dist.Critical, dist.High, dist.Medium, dist.Low],
                backgroundColor: [
                    'rgba(239, 68, 68, 0.8)',
                    'rgba(249, 115, 22, 0.8)',
                    'rgba(234, 179, 8, 0.8)',
                    'rgba(34, 197, 94, 0.8)',
                ],
                borderColor: ['#ef4444', '#f97316', '#eab308', '#22c55e'],
                borderWidth: 2,
                hoverOffset: 8,
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            cutout: '65%',
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: { padding: 16, usePointStyle: true },
                },
                tooltip: {
                    backgroundColor: 'rgba(17, 24, 39, 0.95)',
                    padding: 12,
                    cornerRadius: 8,
                }
            }
        }
    });
}

function renderYearlyChart(trend) {
    const ctx = document.getElementById('chart-yearly').getContext('2d');
    if (chartInstances['yearly']) chartInstances['yearly'].destroy();
    
    chartInstances['yearly'] = new Chart(ctx, {
        type: 'line',
        data: {
            labels: trend.map(d => d.year),
            datasets: [{
                label: 'Incidents',
                data: trend.map(d => d.count),
                borderColor: '#6366f1',
                backgroundColor: 'rgba(99, 102, 241, 0.1)',
                borderWidth: 2.5,
                fill: true,
                tension: 0.4,
                pointBackgroundColor: '#6366f1',
                pointBorderColor: '#fff',
                pointBorderWidth: 2,
                pointRadius: 4,
                pointHoverRadius: 7,
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: {
                    backgroundColor: 'rgba(17, 24, 39, 0.95)',
                    padding: 12,
                    cornerRadius: 8,
                }
            },
            scales: {
                x: { grid: { color: 'rgba(255,255,255,0.04)' } },
                y: { grid: { color: 'rgba(255,255,255,0.04)' }, beginAtZero: false },
            }
        }
    });
}

function renderHourlyChart(dist) {
    const ctx = document.getElementById('chart-hourly').getContext('2d');
    if (chartInstances['hourly']) chartInstances['hourly'].destroy();
    
    chartInstances['hourly'] = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: dist.map(d => `${d.hour}:00`),
            datasets: [{
                label: 'Incidents',
                data: dist.map(d => d.count),
                backgroundColor: dist.map(d => 
                    (d.hour >= 20 || d.hour <= 4) 
                        ? 'rgba(239, 68, 68, 0.6)' 
                        : 'rgba(99, 102, 241, 0.5)'
                ),
                borderRadius: 3,
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: {
                    backgroundColor: 'rgba(17, 24, 39, 0.95)',
                    padding: 12,
                    cornerRadius: 8,
                }
            },
            scales: {
                x: {
                    grid: { display: false },
                    ticks: { color: '#64748b', font: { size: 9 }, maxRotation: 0 },
                },
                y: { grid: { color: 'rgba(255,255,255,0.04)' } },
            }
        }
    });
}

function renderDayChart(dist) {
    const ctx = document.getElementById('chart-dow').getContext('2d');
    if (chartInstances['dow']) chartInstances['dow'].destroy();
    
    const colors = ['#6366f1', '#8b5cf6', '#a855f7', '#06b6d4', '#14b8a6', '#f97316', '#ef4444'];
    
    chartInstances['dow'] = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: dist.map(d => d.day.slice(0, 3)),
            datasets: [{
                label: 'Incidents',
                data: dist.map(d => d.count),
                backgroundColor: colors.map(c => c + 'aa'),
                borderColor: colors,
                borderWidth: 1,
                borderRadius: 5,
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: {
                    backgroundColor: 'rgba(17, 24, 39, 0.95)',
                    padding: 12,
                    cornerRadius: 8,
                    callbacks: {
                        title: (items) => dist[items[0].dataIndex].day,
                    }
                }
            },
            scales: {
                x: { grid: { display: false } },
                y: { grid: { color: 'rgba(255,255,255,0.04)' }, beginAtZero: true },
            }
        }
    });
}

function renderHotspots(areas) {
    const list = document.getElementById('hotspot-list');
    list.innerHTML = areas.map((area, i) => {
        const riskColor = area.risk_score >= 0.75 ? 'var(--critical)' :
                          area.risk_score >= 0.50 ? 'var(--high)' :
                          area.risk_score >= 0.25 ? 'var(--medium)' : 'var(--low)';
        const riskBg = area.risk_score >= 0.75 ? 'var(--critical-bg)' :
                       area.risk_score >= 0.50 ? 'var(--high-bg)' :
                       area.risk_score >= 0.25 ? 'var(--medium-bg)' : 'var(--low-bg)';
        
        return `
            <li class="hotspot-item">
                <div class="hotspot-rank">${i + 1}</div>
                <div class="hotspot-info">
                    <div class="hotspot-name">${area.area}</div>
                    <div class="hotspot-count">${area.count} incidents</div>
                </div>
                <div class="hotspot-score" style="background: ${riskBg}; color: ${riskColor};">
                    ${area.risk_score.toFixed(2)}
                </div>
            </li>
        `;
    }).join('');
}

function renderActivityFeed(incidents) {
    const feed = document.getElementById('activity-feed');
    feed.innerHTML = incidents.map(inc => `
        <div class="activity-item">
            <div class="activity-dot ${inc.risk_level}"></div>
            <div class="activity-details">
                <div class="activity-type">${inc.type}</div>
                <div class="activity-location">${inc.location}</div>
            </div>
            <div class="activity-meta">
                <span class="badge ${inc.risk_level}">${inc.risk_level}</span>
                <div class="activity-date">${inc.date}</div>
            </div>
        </div>
    `).join('');
}
