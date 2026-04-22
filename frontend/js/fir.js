/**
 * CrimeSense AI — FIR Parser Page
 * AI-powered NLP extraction from raw FIR text.
 */

async function initFIR() {
    // Load sample FIR buttons
    try {
        const data = await apiFetch('/api/fir/samples');
        const container = document.getElementById('sample-buttons');
        container.innerHTML = data.samples.map((sample, i) => `
            <button class="btn btn-outline btn-sm" onclick="loadSampleFIR(${i})">
                ${sample.title}
            </button>
        `).join('');
        
        // Store samples globally
        window._firSamples = data.samples;
    } catch (err) {
        console.error('[FIR] Failed to load samples:', err);
    }
    
    // Parse button
    document.getElementById('btn-parse-fir').addEventListener('click', parseFIR);
    
    // Clear button
    document.getElementById('btn-clear-fir').addEventListener('click', () => {
        document.getElementById('fir-input').value = '';
        document.getElementById('fir-output').innerHTML = `
            <div class="fir-results-empty" id="fir-empty-state">
                <div class="empty-icon">🔬</div>
                <div>Paste a FIR text and click <strong>Parse FIR</strong></div>
                <div style="font-size: 0.78rem;">The AI will extract Crime Type, Location, Date, Suspect Details, and compute a Risk Score</div>
            </div>
        `;
    });
    
    // Allow Ctrl+Enter to parse
    document.getElementById('fir-input').addEventListener('keydown', (e) => {
        if (e.ctrlKey && e.key === 'Enter') parseFIR();
    });
}

function loadSampleFIR(index) {
    if (window._firSamples && window._firSamples[index]) {
        document.getElementById('fir-input').value = window._firSamples[index].text;
    }
}

async function parseFIR() {
    const text = document.getElementById('fir-input').value.trim();
    if (!text) {
        alert('Please paste or type FIR text first.');
        return;
    }
    
    const btn = document.getElementById('btn-parse-fir');
    btn.disabled = true;
    btn.textContent = '⏳ Parsing...';
    
    // Show loading in output
    document.getElementById('fir-output').innerHTML = `
        <div class="loading-spinner">
            <div class="spinner"></div>
            <div>Analyzing FIR text with NLP engine...</div>
        </div>
    `;
    
    try {
        const result = await apiFetch('/api/fir/parse', {
            method: 'POST',
            body: JSON.stringify({ text }),
        });
        
        renderFIRResults(result);
    } catch (err) {
        console.error('[FIR] Parse failed:', err);
        document.getElementById('fir-output').innerHTML = `
            <div class="fir-results-empty">
                <div class="empty-icon">❌</div>
                <div>Failed to parse FIR text</div>
                <div style="font-size: 0.78rem;">Please check the server connection and try again.</div>
            </div>
        `;
    } finally {
        btn.disabled = false;
        btn.textContent = '🤖 Parse FIR';
    }
}

function getConfidenceClass(score) {
    if (score >= 0.7) return 'confidence-high';
    if (score >= 0.4) return 'confidence-medium';
    return 'confidence-low';
}

function getConfidenceLabel(score) {
    if (score >= 0.7) return 'High';
    if (score >= 0.4) return 'Medium';
    return 'Low';
}

function renderFIRResults(result) {
    const output = document.getElementById('fir-output');
    let html = '';
    
    // ── Crime Type ──
    if (result.crime_type) {
        html += `
            <div class="entity-card">
                <div class="entity-header">
                    <span class="entity-label">🔴 Crime Type</span>
                    <span class="confidence-badge ${getConfidenceClass(result.crime_type_confidence)}">
                        ${(result.crime_type_confidence * 100).toFixed(0)}% ${getConfidenceLabel(result.crime_type_confidence)}
                    </span>
                </div>
                <div class="entity-value">${result.crime_type}</div>
            </div>
        `;
    }
    
    // ── Location ──
    if (result.location) {
        html += `
            <div class="entity-card">
                <div class="entity-header">
                    <span class="entity-label">📍 Location</span>
                    <span class="confidence-badge ${getConfidenceClass(result.location_confidence)}">
                        ${(result.location_confidence * 100).toFixed(0)}% ${getConfidenceLabel(result.location_confidence)}
                    </span>
                </div>
                <div class="entity-value">${result.location}</div>
            </div>
        `;
    }
    
    // ── Date & Time ──
    if (result.date || result.time) {
        html += `
            <div class="entity-card">
                <div class="entity-header">
                    <span class="entity-label">📅 Date & Time</span>
                    <span class="confidence-badge ${getConfidenceClass(result.date_confidence || result.time_confidence || 0)}">
                        ${(Math.max(result.date_confidence || 0, result.time_confidence || 0) * 100).toFixed(0)}%
                    </span>
                </div>
                <div class="entity-value">
                    ${result.date || 'Not detected'}
                    ${result.time ? ` at ${result.time}` : ''}
                </div>
            </div>
        `;
    }
    
    // ── Suspect Details ──
    if (result.suspect_details && Object.keys(result.suspect_details).length > 0) {
        const details = result.suspect_details;
        html += `
            <div class="entity-card">
                <div class="entity-header">
                    <span class="entity-label">🧑 Suspect Details</span>
                    <span class="confidence-badge ${getConfidenceClass(result.suspect_confidence)}">
                        ${(result.suspect_confidence * 100).toFixed(0)}% ${getConfidenceLabel(result.suspect_confidence)}
                    </span>
                </div>
                <div class="suspect-details">
                    ${Object.entries(details).map(([key, value]) => `
                        <div class="suspect-detail-item">
                            <span class="detail-label">${key}:</span>
                            <span>${value}</span>
                        </div>
                    `).join('')}
                </div>
            </div>
        `;
    }
    
    // ── Risk Score Gauge ──
    const riskColor = result.risk_score >= 0.75 ? 'var(--critical)' :
                      result.risk_score >= 0.50 ? 'var(--high)' :
                      result.risk_score >= 0.25 ? 'var(--medium)' : 'var(--low)';
    
    html += `
        <div class="card" style="padding: 16px;">
            <div class="card-header">
                <span class="card-title">⚠️ Risk Assessment</span>
                <span class="badge ${result.risk_level}">${result.risk_level}</span>
            </div>
            <div class="risk-gauge">
                <div class="gauge-bar">
                    <div class="gauge-fill" style="width: ${result.risk_score * 100}%; background: ${riskColor};"></div>
                </div>
                <div class="gauge-value" style="color: ${riskColor};">${result.risk_score.toFixed(2)}</div>
            </div>
        </div>
    `;
    
    // ── Explanation ──
    if (result.explanation && result.explanation.length > 0) {
        html += `
            <div class="card" style="padding: 16px;">
                <div class="card-header">
                    <span class="card-title">💡 AI Explanation</span>
                </div>
                <div class="explanation-list">
                    ${result.explanation.map(exp => `
                        <div class="explanation-item">
                            <span class="exp-icon">▸</span>
                            <span>${exp}</span>
                        </div>
                    `).join('')}
                </div>
            </div>
        `;
    }
    
    output.innerHTML = html;
    
    // Animate the gauge fill
    setTimeout(() => {
        const fill = output.querySelector('.gauge-fill');
        if (fill) {
            fill.style.width = `${result.risk_score * 100}%`;
        }
    }, 50);
}
