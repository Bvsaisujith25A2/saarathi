    // Configuration
    const CONFIG = {
        tirupati: {
            lat: 13.6288,
            lng: 79.4192,
            name: 'Tirupati'
        },
        defaultZoom: 12,
        clusterZoom: 13
    };

    let map = null;
    let markers = [];
    let infoWindow = null;
    let currentLocation = null;

    // Initialize map with Leaflet + OpenStreetMap
    function initMap() {
        try {
            console.log('Initializing Leaflet map...');
            console.log('Leaflet version:', L.version);
            
            map = L.map('map').setView([CONFIG.tirupati.lat, CONFIG.tirupati.lng], CONFIG.defaultZoom);

            // Add OpenStreetMap tiles (100% free, no API key needed)
            L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
                attribution: '© OpenStreetMap contributors',
                maxZoom: 19
            }).addTo(map);

            console.log('✓ Map initialized with OpenStreetMap');
            
            // Force map to refresh/invalidate size after a moment
            setTimeout(function() {
                map.invalidateSize();
            }, 100);
            
            loadTemples();
        } catch (error) {
            console.error('Error initializing map:', error);
            showStatus('⚠️ Failed to load map: ' + error.message, 'error');
        }
    }

    // Load temples from API
    function loadTemples(filters = {}) {
        showStatus('Loading temples...', 'loading');

        // Build API URL
        let url = '/api/temples/';
        const params = new URLSearchParams();

        if (filters.search) {
            params.append('search', filters.search);
        }

        if (filters.lat !== undefined && filters.lng !== undefined) {
            params.append('lat', filters.lat);
            params.append('lng', filters.lng);
        }

        if (filters.radius) {
            params.append('radius', filters.radius);
        }

        params.append('verified_only', 'true');

        if (params.toString()) {
            url += '?' + params.toString();
        }

        fetch(url)
            .then(response => {
                if (!response.ok) throw new Error('API request failed');
                return response.json();
            })
            .then(data => {
                clearMarkers();
                addMarkers(data.data);
                updateTempleCount(data.count);
                showStatus(`✓ Found ${data.count} temples`, 'success');
                console.log('✓ Loaded temples:', data.count);
            })
            .catch(error => {
                console.error('Error loading temples:', error);
                showStatus('⚠️ Error loading temples', 'error');
            });
    }

    // Add markers to map
    function addMarkers(temples) {
        if (!temples || temples.length === 0) {
            showStatus('No temples found', 'error');
            return;
        }

        temples.forEach(temple => {
            const iconColor = getMarkerColor(temple);

            const icon = L.divIcon({
                html: `
                    <div style="
                        background:${iconColor};
                        width:30px;
                        height:30px;
                        border-radius:50%;
                        border:3px solid white;
                        box-shadow:0 2px 5px rgba(0,0,0,0.3);
                        display:flex;
                        align-items:center;
                        justify-content:center;
                        font-size:16px;">
                        🕉️
                    </div>
                `,
                className: '',
                iconSize: [30, 30],
                iconAnchor: [15, 15]
            });

            const marker = L.marker(
                [temple.latitude, temple.longitude],
                { icon }
            ).addTo(map);

            const ratingDisplay = temple.rating
                ? `⭐ ${temple.rating} (${temple.reviews_count || 0} reviews)`
                : '⭐ Not rated';

            const distanceDisplay = temple.distance_km
                ? `<div style="margin-top:6px;color:#ff6b6b;font-weight:600;">
                     📍 ${temple.distance_km} km away
                   </div>`
                : '';

            const popupContent = `
                <div class="temple-popup">
                    <div class="temple-popup-title">${temple.name}</div>
                    <div class="temple-popup-info">
                        <div class="temple-popup-rating">${ratingDisplay}</div>
                        ${distanceDisplay}
                    </div>
                    <div class="temple-popup-address">
                        ${temple.address || ''}
                    </div>
                    <div class="temple-popup-action">
                        <a href="/temples/${temple.id}/">View Details →</a>
                    </div>
                </div>
            `;

            marker.bindPopup(popupContent);
            markers.push(marker);
        });

        console.log(`✓ Added ${temples.length} markers`);
    }

    // Get marker color based on rating
    function getMarkerColor(temple) {
        if (temple.rating >= 4.5) return '#d32f2f';      // Red
        else if (temple.rating >= 4.0) return '#f57c00';  // Orange
        else if (temple.rating >= 3.5) return '#fbc02d';  // Yellow
        else return '#1976d2';                            // Blue
    }

    // Clear all markers
    function clearMarkers() {
        markers.forEach(marker => {
            map.removeLayer(marker);
        });
        markers = [];
    }

    // Show status message
    function showStatus(message, type = 'info') {
        const statusEl = document.getElementById('status-message');
        statusEl.textContent = message;
        statusEl.className = `status-message show ${type}`;

        if (type !== 'loading') {
            setTimeout(() => {
                statusEl.classList.remove('show');
            }, 3000);
        }
    }

    // Get user location
    function getUserLocation() {
        if (navigator.geolocation) {
            navigator.geolocation.getCurrentPosition(
                function(position) {
                    currentLocation = {
                        lat: position.coords.latitude,
                        lng: position.coords.longitude
                    };
                    console.log('✓ Got user location:', currentLocation);
                    searchWithLocation();
                },
                function(error) {
                    console.warn('Geolocation error:', error);
                    showStatus('⚠️ Unable to get your location', 'error');
                }
            );
        }
    }

    // Search with current location
    function searchWithLocation() {
        if (!currentLocation) {
            showStatus('Please enable location access', 'error');
            return;
        }

        const templateName = document.getElementById('temple-search').value;
        const radius = document.getElementById('search-radius').value;

        loadTemples({
            lat: currentLocation.lat,
            lng: currentLocation.lng,
            radius: radius || 100,
            search: templateName
        });
    }

    // Reset search
    function resetSearch() {
        document.getElementById('temple-search').value = '';
        document.getElementById('search-radius').value = '';
        loadTemples();
    }

    // Event listeners
    document.getElementById('btn-search').addEventListener('click', searchWithLocation);
    document.getElementById('btn-reset').addEventListener('click', resetSearch);

    // Handle Enter key in search
    document.getElementById('temple-search').addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            searchWithLocation();
        }
    });

    // Initialize map when page loads
    document.addEventListener('DOMContentLoaded', function() {
        console.log('DOM loaded, checking Leaflet...');
        
        if (typeof L === 'undefined') {
            console.error('Leaflet library not loaded!');
            showStatus('⚠️ Map library failed to load', 'error');
            return;
        }
        
        console.log('Leaflet loaded successfully');
        initMap();
        getUserLocation();
    });
