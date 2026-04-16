// Configuration
const API_BASE_URL = 'http://localhost:5000';
const REFRESH_INTERVAL = 5000; // 5 seconds

// Chart Instance
let tempChart;

// State
let currentCity = 'Delhi';

/**
 * Initialize the dashboard
 */
document.addEventListener('DOMContentLoaded', () => {
    initChart();
    fetchAllCapitals(); // Initial fetch for overview
    fetchDashboardData();
    setupEventListeners();
    
    // Auto Refresh
    setInterval(() => {
        fetchAllCapitals();
        fetchDashboardData();
    }, REFRESH_INTERVAL);
});

/**
 * Set up DOM Event Listeners
 */
function setupEventListeners() {
    const mobileToggle = document.getElementById('mobile-toggle');
    const sidebar = document.querySelector('.sidebar');
    
    if (mobileToggle) {
        mobileToggle.addEventListener('click', () => {
            sidebar.classList.toggle('open');
        });
    }

    const searchBtn = document.getElementById('search-btn');
    const searchInput = document.getElementById('city-search');

    const performSearch = async () => {
        const city = searchInput.value.trim();
        if (city) {
            currentCity = city;
            updateStatusIndicator('Fetching...', 'online');
            try {
                const response = await fetch(`${API_BASE_URL}/fetch`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ city: currentCity })
                });
                if (response.ok) {
                    fetchDashboardData();
                    fetchAllCapitals();
                }
            } catch (err) {
                console.error("Search error:", err);
                fetchDashboardData();
            }
        }
    };

    searchBtn.addEventListener('click', performSearch);
    searchInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') performSearch();
    });

    document.addEventListener('click', (e) => {
        if (window.innerWidth <= 768 && !sidebar.contains(e.target) && !mobileToggle.contains(e.target)) {
            sidebar.classList.remove('open');
        }
    });
}

/**
 * Fetch all capitals for the overview grid
 */
async function fetchAllCapitals() {
    try {
        const response = await fetch(`${API_BASE_URL}/all_latest`);
        if (!response.ok) throw new Error('Backend error');
        const data = await response.json();
        updateCapitalsGrid(data);
    } catch (error) {
        console.error('Error fetching all capitals:', error);
    }
}

/**
 * Update the Live Overview Grid
 */
function updateCapitalsGrid(data) {
    const grid = document.getElementById('capitals-grid');
    if (!grid) return;
    
    grid.innerHTML = '';
    
    data.forEach(record => {
        const card = document.createElement('div');
        card.className = 'mini-weather-card';
        card.innerHTML = `
            <div class="mini-header">
                <span class="mini-city">${record.city}</span>
                <span class="mini-icon">${getWeatherIconMarkup(record.weather)}</span>
            </div>
            <div class="mini-temp">${Math.round(record.temperature)}°C</div>
            <div class="mini-footer">
                <span>${record.weather}</span>
                <span>${record.humidity}% Hum</span>
            </div>
        `;
        
        // Add click event to show in main card
        card.addEventListener('click', () => {
            currentCity = record.city;
            fetchDashboardData();
            window.scrollTo({ top: 0, behavior: 'smooth' });
        });
        
        grid.appendChild(card);
    });
    
    lucide.createIcons();
}

/**
 * Initialize Chart.js
 */
function initChart() {
    const ctx = document.getElementById('tempChart').getContext('2d');
    const gradient = ctx.createLinearGradient(0, 0, 0, 400);
    gradient.addColorStop(0, 'rgba(59, 130, 246, 0.5)');
    gradient.addColorStop(1, 'rgba(59, 130, 246, 0)');

    tempChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: [],
            datasets: [{
                label: 'Temperature (°C)',
                data: [],
                borderColor: '#3b82f6',
                borderWidth: 3,
                backgroundColor: gradient,
                fill: true,
                tension: 0.4,
                pointBackgroundColor: '#3b82f6',
                pointBorderColor: '#fff',
                pointHoverRadius: 6,
                pointRadius: 4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: {
                    backgroundColor: '#1e293b',
                    titleColor: '#f8fafc',
                    bodyColor: '#f8fafc',
                    padding: 12,
                    cornerRadius: 8,
                    displayColors: false
                }
            },
            scales: {
                y: {
                    grid: { color: 'rgba(255, 255, 255, 0.05)', drawBorder: false },
                    ticks: { color: '#94a3b8', font: { family: 'Outfit', size: 12 } }
                },
                x: {
                    grid: { display: false },
                    ticks: { color: '#94a3b8', font: { family: 'Outfit', size: 12 } }
                }
            }
        }
    });
}

/**
 * Fetch Main Dashboard Data
 */
async function fetchDashboardData() {
    updateStatusIndicator('Updating...', 'online');
    try {
        const response = await fetch(`${API_BASE_URL}/data?city=${currentCity}`);
        if (!response.ok) throw new Error('Backend error');
        const data = await response.json();
        if (Array.isArray(data) && data.length > 0) {
            updateUI(data[0]); 
            updateTable(data);
            updateChart(data);
            updateStatusIndicator('Live', 'online');
            hideError();
        } else {
            updateStatusIndicator('No Data', 'offline');
        }
    } catch (error) {
        console.error('Fetch error:', error);
        showError('Backend Connection Failed');
        updateStatusIndicator('Offline', 'offline');
    }
}

function updateUI(record) {
    if (!record) return;
    document.getElementById('city-name').textContent = record.city;
    document.getElementById('temperature').textContent = Math.round(record.temperature);
    document.getElementById('humidity').textContent = record.humidity + '%';
    document.getElementById('weather-condition').textContent = record.weather;
    document.getElementById('last-updated').textContent = formatTimestamp(record.timestamp);
    document.getElementById('wind-speed').textContent = record.wind_speed + ' km/h';
    updateWeatherIcon(record.weather);
}

function updateTable(data) {
    const tableBody = document.getElementById('logs-body');
    if (!tableBody) return;
    tableBody.innerHTML = '';
    data.forEach(record => {
        const row = document.createElement('tr');
        row.innerHTML = `
            <td>${record.city}</td>
            <td><strong>${record.temperature}°C</strong></td>
            <td>${record.humidity}%</td>
            <td><span class="weather-pill">${record.weather}</span></td>
            <td>${formatTimestamp(record.timestamp)}</td>
        `;
        tableBody.appendChild(row);
    });
}

function updateChart(data) {
    const chartData = [...data].reverse();
    tempChart.data.labels = chartData.map(r => formatTimeOnly(r.timestamp));
    tempChart.data.datasets[0].data = chartData.map(r => r.temperature);
    tempChart.update();
}

function updateWeatherIcon(condition) {
    const container = document.getElementById('weather-icon-container');
    if (container) {
        container.innerHTML = getWeatherIconMarkup(condition);
        lucide.createIcons();
    }
}

function getWeatherIconMarkup(condition) {
    let iconName = 'cloud-sun';
    const cond = (condition || '').toLowerCase();
    if (cond.includes('clear') || cond.includes('sun')) iconName = 'sun';
    else if (cond.includes('cloud')) iconName = 'cloud';
    else if (cond.includes('rain') || cond.includes('drizzle')) iconName = 'cloud-rain';
    else if (cond.includes('storm') || cond.includes('thunder')) iconName = 'cloud-lightning';
    else if (cond.includes('snow')) iconName = 'cloud-snow';
    return `<i data-lucide="${iconName}"></i>`;
}

function formatTimestamp(ts) {
    if (!ts) return '--:--:--';
    try {
        const isoStr = ts.toString().replace(' ', 'T');
        const date = new Date(isoStr);
        if (isNaN(date.getTime())) return ts;
        return date.toLocaleString();
    } catch (e) {
        return ts;
    }
}

function formatTimeOnly(ts) {
    if (!ts) return '';
    try {
        const isoStr = ts.toString().replace(' ', 'T');
        const date = new Date(isoStr);
        if (isNaN(date.getTime())) return '';
        return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    } catch (e) {
        return '';
    }
}

function updateStatusIndicator(text, status) {
    const dot = document.querySelector('.status-dot');
    const label = document.getElementById('update-status');
    if (label && dot) {
        label.textContent = text;
        dot.className = `status-dot ${status}`;
    }
}

function showError(msg) {
    const toast = document.getElementById('error-toast');
    if (toast) {
        toast.querySelector('span').textContent = msg;
        toast.classList.remove('hidden');
        setTimeout(() => toast.classList.add('show'), 100);
        setTimeout(hideError, 5000);
    }
}

function hideError() {
    const toast = document.getElementById('error-toast');
    if (toast && toast.classList.contains('show')) {
        toast.classList.remove('show');
        setTimeout(() => toast.classList.add('hidden'), 300);
    }
}
