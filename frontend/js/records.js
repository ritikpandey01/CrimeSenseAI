/**
 * CrimeSense AI — Records Page
 * Searchable, filterable, paginated crime records table.
 */

let recordsState = {
    page: 1,
    perPage: 25,
    search: '',
    crimeType: '',
    riskLevel: '',
};

let searchTimeout = null;

async function initRecords() {
    // Load crime type filter options
    try {
        const data = await apiFetch('/api/records/crime-types');
        const select = document.getElementById('filter-crime-type');
        data.crime_types.forEach(type => {
            const opt = document.createElement('option');
            opt.value = type;
            opt.textContent = type;
            select.appendChild(opt);
        });
    } catch (err) {
        console.error('[Records] Failed to load crime types:', err);
    }
    
    // Search input with debounce
    document.getElementById('records-search').addEventListener('input', (e) => {
        clearTimeout(searchTimeout);
        searchTimeout = setTimeout(() => {
            recordsState.search = e.target.value;
            recordsState.page = 1;
            loadRecords();
        }, 400);
    });
    
    // Filter change handlers
    document.getElementById('filter-crime-type').addEventListener('change', (e) => {
        recordsState.crimeType = e.target.value;
        recordsState.page = 1;
        loadRecords();
    });
    
    document.getElementById('filter-risk-level').addEventListener('change', (e) => {
        recordsState.riskLevel = e.target.value;
        recordsState.page = 1;
        loadRecords();
    });
    
    // Also populate map filter with same crime types
    try {
        const data = await apiFetch('/api/records/crime-types');
        const mapSelect = document.getElementById('map-filter-type');
        if (mapSelect && mapSelect.options.length <= 1) {
            data.crime_types.forEach(type => {
                const opt = document.createElement('option');
                opt.value = type;
                opt.textContent = type;
                mapSelect.appendChild(opt);
            });
        }
    } catch (_) {}
    
    loadRecords();
}

async function loadRecords() {
    const { page, perPage, search, crimeType, riskLevel } = recordsState;
    const params = new URLSearchParams({
        page, per_page: perPage,
        search, crime_type: crimeType, risk_level: riskLevel,
    });
    
    try {
        const data = await apiFetch(`/api/records?${params}`);
        renderRecordsTable(data.records);
        renderPagination(data);
        document.getElementById('record-count').textContent = 
            `Showing ${data.records.length} of ${data.total.toLocaleString()} records`;
    } catch (err) {
        console.error('[Records] Failed to load:', err);
        document.getElementById('record-count').textContent = 'Error loading records';
    }
}

function renderRecordsTable(records) {
    const tbody = document.getElementById('records-tbody');
    
    if (records.length === 0) {
        tbody.innerHTML = `
            <tr>
                <td colspan="8" style="text-align: center; padding: 40px; color: var(--text-muted);">
                    No records found matching your filters
                </td>
            </tr>
        `;
        return;
    }
    
    tbody.innerHTML = records.map(rec => `
        <tr>
            <td style="font-family: 'JetBrains Mono', monospace; font-size: 0.78rem; color: var(--text-accent);">
                ${rec.crime_id}
            </td>
            <td>
                <strong>${rec.type}</strong>
                ${rec.description ? `<br><span style="font-size: 0.72rem; color: var(--text-muted);">${rec.description}</span>` : ''}
            </td>
            <td style="max-width: 200px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;">
                ${rec.location}
            </td>
            <td style="white-space: nowrap; font-size: 0.78rem; color: var(--text-secondary);">
                ${rec.date}
            </td>
            <td>
                <div class="risk-bar-cell">
                    <div class="risk-bar">
                        <div class="risk-bar-fill ${rec.risk_level}" style="width: ${rec.risk_score * 100}%;"></div>
                    </div>
                    <span style="font-size: 0.78rem; font-family: 'JetBrains Mono', monospace;">
                        ${rec.risk_score.toFixed(2)}
                    </span>
                </div>
            </td>
            <td><span class="badge ${rec.risk_level}">${rec.risk_level}</span></td>
            <td>
                ${rec.arrest 
                    ? '<span style="color: var(--success); font-weight: 600;">Yes</span>' 
                    : '<span style="color: var(--text-muted);">No</span>'
                }
            </td>
            <td style="text-align: center;">${rec.district}</td>
        </tr>
    `).join('');
}

function renderPagination(data) {
    const container = document.getElementById('records-pagination');
    const { page, total_pages, total } = data;
    
    if (total_pages <= 1) {
        container.innerHTML = '';
        return;
    }
    
    let html = '';
    
    // Prev button
    html += `<button ${page <= 1 ? 'disabled' : ''} onclick="goToPage(${page - 1})">← Prev</button>`;
    
    // Page numbers
    const range = getPageRange(page, total_pages);
    range.forEach(p => {
        if (p === '...') {
            html += `<span class="page-info">...</span>`;
        } else {
            html += `<button class="${p === page ? 'active' : ''}" onclick="goToPage(${p})">${p}</button>`;
        }
    });
    
    // Next button
    html += `<button ${page >= total_pages ? 'disabled' : ''} onclick="goToPage(${page + 1})">Next →</button>`;
    
    // Page info
    html += `<span class="page-info">Page ${page} of ${total_pages}</span>`;
    
    container.innerHTML = html;
}

function getPageRange(current, total) {
    if (total <= 7) return Array.from({ length: total }, (_, i) => i + 1);
    
    const pages = [];
    pages.push(1);
    
    if (current > 3) pages.push('...');
    
    const start = Math.max(2, current - 1);
    const end = Math.min(total - 1, current + 1);
    
    for (let i = start; i <= end; i++) pages.push(i);
    
    if (current < total - 2) pages.push('...');
    
    pages.push(total);
    return pages;
}

function goToPage(page) {
    recordsState.page = page;
    loadRecords();
    // Scroll to top of table
    document.getElementById('page-records').scrollIntoView({ behavior: 'smooth' });
}
