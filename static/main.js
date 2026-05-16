// Initialise map
const map = L.map('map').setView([39.9526, -75.1652], 16);

L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    maxZoom: 18,
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
}).addTo(map);

// State
let allPoints = [];
let markers = {};

// Utility: severity color
function severityColor(severity) {
    if (severity >= 4) return '#e74c3c';
    if (severity >= 3) return '#f39c12';
    return '#2ecc71';
}

// Render points
function renderPoints(points) {
    // Clear existing markers
    Object.values(markers).forEach(m => map.removeLayer(m));
    markers = {};

    points.forEach(p => {
        const color = severityColor(p.severity);
        const marker = L.circleMarker([p.lat, p.lng], {
            radius: 8,
            fillColor: color,
            color: '#333',
            weight: 1,
            opacity: 1,
            fillOpacity: 0.8
        }).addTo(map);

        marker.bindPopup(`
            <b>${p.name}</b><br>
            Category: ${p.category}<br>
            Severity: ${p.severity}/5<br>
            Status: ${p.status}<br>
            ${p.description ? `<p>${p.description}</p>` : ''}
        `);

        marker.on('click', function() {
            highlightListItem(p.id);
        });

        markers[p.id] = marker;
    });
}

// Sidebar list
function buildList(points) {
    const listEl = document.getElementById('point-list');
    listEl.innerHTML = '';
    points.forEach(p => {
        const li = document.createElement('li');
        li.dataset.id = p.id;
        li.innerHTML = `
            <span class="severity-dot" style="background:${severityColor(p.severity)}"></span>
            <div class="point-info">
                <strong>${p.name}</strong><br>
                <span class="category">${p.category}</span> · 
                <span class="severity-text">Severity ${p.severity}</span> · 
                <span class="status">${p.status}</span>
            </div>
        `;
        li.addEventListener('click', function() {
            const id = parseInt(this.dataset.id);
            const marker = markers[id];
            if (marker) {
                map.setView(marker.getLatLng(), 17);
                marker.openPopup();
                highlightListItem(id);
            }
        });
        listEl.appendChild(li);
    });
}

function highlightListItem(id) {
    document.querySelectorAll('#point-list li').forEach(li => {
        li.classList.toggle('active', parseInt(li.dataset.id) === id);
    });
}

// Filters
function applyFilters() {
    const selectedCategories = Array.from(
        document.getElementById('filter-category').selectedOptions
    ).map(opt => opt.value);
    const minSeverity = parseInt(document.getElementById('filter-severity').value);

    let filtered = allPoints;
    if (selectedCategories.length > 0) {
        filtered = filtered.filter(p => selectedCategories.includes(p.category));
    }
    filtered = filtered.filter(p => p.severity >= minSeverity);

    buildList(filtered);
    renderPoints(filtered);
}

document.getElementById('filter-category').addEventListener('change', applyFilters);
document.getElementById('filter-severity').addEventListener('input', function() {
    document.getElementById('severity-value').textContent = this.value;
    applyFilters();
});

// Fetch data
fetch('/api/points')
    .then(res => res.json())
    .then(data => {
        allPoints = data;
        buildList(data);
        renderPoints(data);
    });

// Click to set coordinates
let clickMarker = null;
map.on('click', function(e) {
    const lat = e.latlng.lat.toFixed(6);
    const lng = e.latlng.lng.toFixed(6);
    document.getElementById('point-lat').value = lat;
    document.getElementById('point-lng').value = lng;
    if (clickMarker) map.removeLayer(clickMarker);
    clickMarker = L.marker(e.latlng).addTo(map);
});

// Add point form
document.getElementById('add-point-form').addEventListener('submit', function(e) {
    e.preventDefault();
    const data = {
        lat: parseFloat(document.getElementById('point-lat').value),
        lng: parseFloat(document.getElementById('point-lng').value),
        name: document.getElementById('point-name').value,
        category: document.getElementById('point-category').value,
        severity: parseInt(document.getElementById('point-severity').value),
        description: document.getElementById('point-description').value
    };

    fetch('/api/points', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify(data)
    })
    .then(res => res.json())
    .then(newPoint => {
        allPoints.unshift(newPoint);
        applyFilters();
        this.reset();
        if (clickMarker) map.removeLayer(clickMarker);
    })
    .catch(err => alert('Failed to submit: ' + err));
});
