/**
 * Leaflet mapa i GeoJSON prikaz
 */

let map = null;
let geojsonLayer = null;

/**
 * Initialize map
 */
function initializeMap() {
    if (map) {
        return; // Already initialized
    }

    // Create map instance
    map = L.map('map').setView([44.8178, 20.4568], 7); // Centered on Serbia

    // Add OpenStreetMap tile layer
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
        maxZoom: 19
    }).addTo(map);

    console.log('Map initialized');
}

/**
 * Display GeoJSON on map
 */
function displayMap(geojsonData) {
    // Show map container
    document.getElementById('mapPlaceholder').style.display = 'none';
    document.getElementById('mapContainer').style.display = 'block';

    // Initialize map if not already done
    initializeMap();

    // Remove existing GeoJSON layer
    if (geojsonLayer) {
        map.removeLayer(geojsonLayer);
    }

    // Add GeoJSON layer
    geojsonLayer = L.geoJSON(geojsonData, {
        style: feature => {
            // Default style for polygons and lines
            return {
                color: '#667eea',
                weight: 3,
                opacity: 0.8,
                fillColor: '#667eea',
                fillOpacity: 0.3
            };
        },
        pointToLayer: (feature, latlng) => {
            // Custom marker for points
            return L.circleMarker(latlng, {
                radius: 8,
                fillColor: '#764ba2',
                color: '#fff',
                weight: 2,
                opacity: 1,
                fillOpacity: 0.8
            });
        },
        onEachFeature: (feature, layer) => {
            // Add popup with properties
            if (feature.properties) {
                const popupContent = createPopupContent(feature.properties);
                layer.bindPopup(popupContent);
            }

            // Add hover effect
            layer.on('mouseover', function() {
                if (feature.geometry.type === 'Point') {
                    this.setStyle({
                        fillColor: '#fc8181',
                        radius: 10
                    });
                } else {
                    this.setStyle({
                        color: '#fc8181',
                        weight: 5
                    });
                }
            });

            layer.on('mouseout', function() {
                geojsonLayer.resetStyle(this);
            });
        }
    }).addTo(map);

    // Fit map to bounds
    try {
        const bounds = geojsonLayer.getBounds();
        map.fitBounds(bounds, {
            padding: [50, 50],
            maxZoom: 15
        });
    } catch (error) {
        console.warn('Could not fit bounds:', error);
    }

    console.log(`Displayed ${geojsonData.features.length} features on map`);
}

/**
 * Create popup content from properties
 */
function createPopupContent(properties) {
    let html = '<div class="popup-content">';

    // Add name if exists
    if (properties.name) {
        html += `<h3 style="margin: 0 0 10px 0; color: #667eea;">${escapeHtml(properties.name)}</h3>`;
    }

    // Add description if exists
    if (properties.description) {
        html += `<p style="margin: 0 0 10px 0; color: #4a5568;">${escapeHtml(properties.description)}</p>`;
    }

    // Add other properties in a table
    const otherProps = Object.keys(properties).filter(key => key !== 'name' && key !== 'description');

    if (otherProps.length > 0) {
        html += '<table style="width: 100%; font-size: 0.9em; border-collapse: collapse;">';

        otherProps.forEach(key => {
            const value = properties[key];
            if (value !== null && value !== undefined && value !== '') {
                html += `
                    <tr style="border-bottom: 1px solid #e2e8f0;">
                        <td style="padding: 5px; font-weight: 600; color: #718096;">${escapeHtml(key)}:</td>
                        <td style="padding: 5px; color: #2d3748;">${escapeHtml(String(value))}</td>
                    </tr>
                `;
            }
        });

        html += '</table>';
    }

    html += '</div>';

    return html;
}

/**
 * Escape HTML to prevent XSS
 */
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

/**
 * Export map as image (bonus feature)
 */
function exportMapImage() {
    // This would require additional library like leaflet-image or html2canvas
    // For now, just a placeholder
    alert('Export mape kao slike - funkcionalnost koja može biti dodata u budućnosti');
}
