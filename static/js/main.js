/* ALPHA ENT SARL - JavaScript Principal */

document.addEventListener('DOMContentLoaded', function () {
    initSidebar();
    initFlashMessages();
    initGlobalSearch();
    initDataTables();
    initTooltips();
    initConfirmDialogs();
    initCharts();
});

// ===== SIDEBAR =====
function initSidebar() {
    const sidebar = document.getElementById('sidebar');
    const mainWrapper = document.getElementById('mainWrapper');
    const toggleBtn = document.getElementById('sidebarToggle');
    const mobileBtn = document.getElementById('mobileMenuBtn');

    if (!sidebar) return;

    // Desktop collapse
    const isCollapsed = localStorage.getItem('sidebarCollapsed') === 'true';
    if (isCollapsed) {
        sidebar.classList.add('collapsed');
        mainWrapper && mainWrapper.classList.add('expanded');
    }

    if (toggleBtn) {
        toggleBtn.addEventListener('click', () => {
            sidebar.classList.toggle('collapsed');
            mainWrapper && mainWrapper.classList.toggle('expanded');
            const collapsed = sidebar.classList.contains('collapsed');
            localStorage.setItem('sidebarCollapsed', collapsed);
            toggleBtn.querySelector('i').className = collapsed ? 'bi bi-chevron-right' : 'bi bi-chevron-left';
        });
    }

    // Mobile open/close
    if (mobileBtn) {
        mobileBtn.addEventListener('click', () => {
            sidebar.classList.toggle('mobile-open');
        });
    }

    // Close sidebar on outside click (mobile)
    document.addEventListener('click', (e) => {
        if (window.innerWidth <= 768 && sidebar.classList.contains('mobile-open')) {
            if (!sidebar.contains(e.target) && !mobileBtn.contains(e.target)) {
                sidebar.classList.remove('mobile-open');
            }
        }
    });
}

// ===== FLASH MESSAGES =====
function initFlashMessages() {
    const flashes = document.querySelectorAll('.flash');
    flashes.forEach(flash => {
        setTimeout(() => {
            flash.style.opacity = '0';
            flash.style.transform = 'translateY(-8px)';
            flash.style.transition = 'all 0.4s ease';
            setTimeout(() => flash.remove(), 400);
        }, 5000);
    });
}

// ===== GLOBAL SEARCH =====
function initGlobalSearch() {
    const searchInput = document.getElementById('globalSearch');
    if (!searchInput) return;

    let timeout;
    searchInput.addEventListener('input', function () {
        clearTimeout(timeout);
        const q = this.value.trim();
        if (q.length < 2) { hideSearchResults(); return; }
        timeout = setTimeout(() => performSearch(q), 300);
    });

    document.addEventListener('click', (e) => {
        if (!searchInput.contains(e.target)) hideSearchResults();
    });

    searchInput.addEventListener('keydown', (e) => {
        if (e.key === 'Escape') { hideSearchResults(); searchInput.value = ''; }
    });
}

function performSearch(q) {
    fetch(`/api/v1/search?q=${encodeURIComponent(q)}`, {
        headers: { 'Accept': 'application/json' }
    })
        .then(r => r.json())
        .then(data => showSearchResults(data, q))
        .catch(() => { });
}

function showSearchResults(data, q) {
    let dropdown = document.getElementById('searchDropdown');
    if (!dropdown) {
        dropdown = document.createElement('div');
        dropdown.id = 'searchDropdown';
        dropdown.style.cssText = `
            position:absolute; top:100%; left:0; right:0;
            background:white; border-radius:12px; box-shadow:0 10px 40px rgba(0,0,0,0.15);
            z-index:9999; max-height:400px; overflow-y:auto;
            border:1px solid #e2e8f0; margin-top:4px;
        `;
        const topbarSearch = document.querySelector('.topbar-search');
        if (topbarSearch) {
            topbarSearch.style.position = 'relative';
            topbarSearch.appendChild(dropdown);
        }
    }

    const results = data.results || [];
    if (results.length === 0) {
        dropdown.innerHTML = `<div style="padding:16px; text-align:center; color:#94a3b8;">Aucun résultat pour "${q}"</div>`;
        return;
    }

    dropdown.innerHTML = results.map(r => `
        <a href="${r.url}" style="display:flex;align-items:center;gap:12px;padding:12px 16px;text-decoration:none;color:#1e293b;border-bottom:1px solid #f1f5f9;transition:background 0.15s;" 
           onmouseover="this.style.background='#f8fafc'" onmouseout="this.style.background='white'">
            <span style="width:32px;height:32px;border-radius:8px;background:#e8f0fe;display:flex;align-items:center;justify-content:center;font-size:14px;">${r.icon}</span>
            <div>
                <div style="font-weight:600;font-size:13px;">${r.label}</div>
                <div style="font-size:11px;color:#94a3b8;">${r.type}</div>
            </div>
        </a>
    `).join('');
}

function hideSearchResults() {
    const dropdown = document.getElementById('searchDropdown');
    if (dropdown) dropdown.remove();
}

// ===== DATA TABLES =====
function initDataTables() {
    // Filtrage côté client pour les petites tables
    const filterInputs = document.querySelectorAll('[data-filter-table]');
    filterInputs.forEach(input => {
        const tableId = input.dataset.filterTable;
        const table = document.getElementById(tableId);
        if (!table) return;

        input.addEventListener('input', function () {
            const q = this.value.toLowerCase();
            const rows = table.querySelectorAll('tbody tr');
            rows.forEach(row => {
                const text = row.textContent.toLowerCase();
                row.style.display = text.includes(q) ? '' : 'none';
            });
        });
    });

    // Tri des colonnes
    document.querySelectorAll('.sortable').forEach(th => {
        th.style.cursor = 'pointer';
        th.addEventListener('click', function () {
            const table = this.closest('table');
            const col = Array.from(this.parentElement.children).indexOf(this);
            const rows = Array.from(table.querySelectorAll('tbody tr'));
            const dir = this.dataset.dir === 'asc' ? -1 : 1;
            this.dataset.dir = dir === 1 ? 'asc' : 'desc';

            rows.sort((a, b) => {
                const aVal = a.children[col]?.textContent.trim() || '';
                const bVal = b.children[col]?.textContent.trim() || '';
                return aVal.localeCompare(bVal, 'fr', { numeric: true }) * dir;
            });

            const tbody = table.querySelector('tbody');
            rows.forEach(r => tbody.appendChild(r));

            // Icône de tri
            table.querySelectorAll('th').forEach(t => t.querySelector('.sort-icon') && t.querySelector('.sort-icon').remove());
            const icon = document.createElement('i');
            icon.className = `sort-icon bi bi-arrow-${dir === 1 ? 'up' : 'down'} ms-1`;
            icon.style.fontSize = '11px';
            this.appendChild(icon);
        });
    });
}

// ===== TOOLTIPS =====
function initTooltips() {
    document.querySelectorAll('[data-tooltip]').forEach(el => {
        el.addEventListener('mouseenter', function (e) {
            const tip = document.createElement('div');
            tip.className = 'tooltip-popup';
            tip.textContent = this.dataset.tooltip;
            tip.style.cssText = `
                position:fixed; background:#1e293b; color:white; padding:6px 10px;
                border-radius:6px; font-size:12px; z-index:9999; pointer-events:none;
                white-space:nowrap; box-shadow:0 4px 12px rgba(0,0,0,0.2);
            `;
            document.body.appendChild(tip);
            const rect = this.getBoundingClientRect();
            tip.style.left = rect.left + rect.width / 2 - tip.offsetWidth / 2 + 'px';
            tip.style.top = rect.top - tip.offsetHeight - 8 + 'px';
            this._tooltip = tip;
        });
        el.addEventListener('mouseleave', function () {
            this._tooltip && this._tooltip.remove();
        });
    });
}

// ===== CONFIRM DIALOGS =====
function initConfirmDialogs() {
    document.querySelectorAll('[data-confirm]').forEach(el => {
        el.addEventListener('click', function (e) {
            const msg = this.dataset.confirm || 'Êtes-vous sûr de vouloir effectuer cette action ?';
            if (!confirm(msg)) e.preventDefault();
        });
    });
}

// ===== CHARTS (Chart.js) =====
function initCharts() {
    if (typeof Chart === 'undefined') return;

    Chart.defaults.font.family = 'Inter, sans-serif';
    Chart.defaults.color = '#64748b';

    // CA Evolution Chart
    const caCanvas = document.getElementById('caEvolutionChart');
    if (caCanvas) {
        const labels = JSON.parse(caCanvas.dataset.labels || '[]');
        const values = JSON.parse(caCanvas.dataset.values || '[]');
        new Chart(caCanvas, {
            type: 'line',
            data: {
                labels,
                datasets: [{
                    label: 'Chiffre d\'Affaires (FCFA)',
                    data: values,
                    borderColor: '#1a3a5c',
                    backgroundColor: 'rgba(26,58,92,0.08)',
                    borderWidth: 2.5,
                    pointBackgroundColor: '#f97316',
                    pointRadius: 4,
                    fill: true,
                    tension: 0.4
                }]
            },
            options: {
                responsive: true, maintainAspectRatio: false,
                plugins: { legend: { display: false } },
                scales: {
                    y: { grid: { color: '#f1f5f9' }, ticks: { callback: v => formatCurrency(v) } },
                    x: { grid: { display: false } }
                }
            }
        });
    }

    // Interventions par statut
    const intCanvas = document.getElementById('interventionsChart');
    if (intCanvas) {
        const labels = JSON.parse(intCanvas.dataset.labels || '[]');
        const values = JSON.parse(intCanvas.dataset.values || '[]');
        new Chart(intCanvas, {
            type: 'doughnut',
            data: {
                labels,
                datasets: [{
                    data: values,
                    backgroundColor: ['#1a3a5c', '#f97316', '#10b981', '#f59e0b', '#ef4444'],
                    borderWidth: 2, borderColor: '#fff'
                }]
            },
            options: {
                responsive: true, maintainAspectRatio: false,
                plugins: {
                    legend: { position: 'bottom', labels: { padding: 16, font: { size: 12 } } }
                },
                cutout: '65%'
            }
        });
    }

    // Bar chart CA par source
    const sourceCanvas = document.getElementById('caSourceChart');
    if (sourceCanvas) {
        const labels = JSON.parse(sourceCanvas.dataset.labels || '[]');
        const values = JSON.parse(sourceCanvas.dataset.values || '[]');
        new Chart(sourceCanvas, {
            type: 'bar',
            data: {
                labels,
                datasets: [{
                    data: values,
                    backgroundColor: ['#1a3a5c', '#f97316', '#10b981', '#3b82f6'],
                    borderRadius: 6,
                    borderSkipped: false
                }]
            },
            options: {
                responsive: true, maintainAspectRatio: false,
                plugins: { legend: { display: false } },
                scales: {
                    y: { grid: { color: '#f1f5f9' }, ticks: { callback: v => formatCurrency(v) } },
                    x: { grid: { display: false } }
                }
            }
        });
    }
}

// ===== UTILITIES =====
function formatCurrency(value) {
    if (value >= 1000000) return (value / 1000000).toFixed(1) + 'M F';
    if (value >= 1000) return (value / 1000).toFixed(0) + 'K F';
    return value.toLocaleString('fr-FR') + ' F';
}

function formatNumber(n) {
    return parseInt(n).toLocaleString('fr-FR');
}

// Formulaire AJAX
function submitForm(formId, successCallback) {
    const form = document.getElementById(formId);
    if (!form) return;
    form.addEventListener('submit', async function (e) {
        e.preventDefault();
        const btn = form.querySelector('[type="submit"]');
        const originalText = btn.innerHTML;
        btn.innerHTML = '<i class="bi bi-hourglass-split"></i> Traitement...';
        btn.disabled = true;
        try {
            const resp = await fetch(form.action, {
                method: form.method || 'POST',
                body: new FormData(form),
                headers: { 'X-Requested-With': 'XMLHttpRequest' }
            });
            const data = await resp.json();
            if (data.success) {
                successCallback && successCallback(data);
            } else {
                showNotification(data.message || 'Une erreur est survenue.', 'danger');
            }
        } catch (err) {
            showNotification('Erreur réseau. Veuillez réessayer.', 'danger');
        } finally {
            btn.innerHTML = originalText;
            btn.disabled = false;
        }
    });
}

// Notification toast
function showNotification(message, type = 'info') {
    const container = document.querySelector('.flash-container') || (() => {
        const c = document.createElement('div');
        c.className = 'flash-container';
        document.querySelector('.main-content')?.prepend(c);
        return c;
    })();
    const flash = document.createElement('div');
    flash.className = `flash flash-${type}`;
    flash.innerHTML = `<i class="bi bi-check-circle-fill"></i>${message}<button class="flash-close" onclick="this.parentElement.remove()">×</button>`;
    container.appendChild(flash);
    setTimeout(() => flash.remove(), 5000);
}

// Copier dans le presse-papiers
function copyToClipboard(text) {
    navigator.clipboard.writeText(text).then(() => showNotification('Copié !', 'success'));
}

// Confirmation modal
function confirmAction(message, callback) {
    if (confirm(message)) callback();
}

// Date picker formatter
function formatDate(dateStr) {
    if (!dateStr) return '';
    const d = new Date(dateStr);
    return d.toLocaleDateString('fr-FR');
}

// Export table to CSV
function exportTableCSV(tableId, filename) {
    const table = document.getElementById(tableId);
    if (!table) return;
    const rows = Array.from(table.querySelectorAll('tr'));
    const csv = rows.map(row =>
        Array.from(row.querySelectorAll('th, td'))
            .map(cell => '"' + cell.textContent.trim().replace(/"/g, '""') + '"')
            .join(',')
    ).join('\n');
    const blob = new Blob(['\ufeff' + csv], { type: 'text/csv;charset=utf-8;' });
    const link = document.createElement('a');
    link.href = URL.createObjectURL(blob);
    link.download = (filename || 'export') + '.csv';
    link.click();
}

// Chargement dynamique de contenu
async function loadContent(url, targetId) {
    const target = document.getElementById(targetId);
    if (!target) return;
    target.innerHTML = '<div style="text-align:center;padding:20px;"><i class="bi bi-hourglass-split"></i> Chargement...</div>';
    try {
        const resp = await fetch(url, { headers: { 'X-Requested-With': 'XMLHttpRequest' } });
        target.innerHTML = await resp.text();
    } catch {
        target.innerHTML = '<div class="empty-state"><i class="bi bi-exclamation-triangle"></i><p>Erreur de chargement</p></div>';
    }
}
