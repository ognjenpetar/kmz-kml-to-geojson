/**
 * Glavna logika aplikacije
 */

// Globalne promenljive
let selectedFile = null;
let convertedGeoJSON = null;

// API Base URL
const API_BASE = 'http://localhost:5000/api';

/**
 * Inicijalizacija aplikacije
 */
document.addEventListener('DOMContentLoaded', () => {
    console.log('KML/KMZ to GeoJSON Converter - Loaded');

    // Setup event listeners
    setupEventListeners();

    // Check server health
    checkServerHealth();
});

/**
 * Setup event listeners
 */
function setupEventListeners() {
    const fileInput = document.getElementById('fileInput');
    const outputPath = document.getElementById('outputPath');

    // File input change
    fileInput.addEventListener('change', handleFileSelect);

    // Output path validation
    outputPath.addEventListener('blur', validatePath);
    outputPath.addEventListener('input', () => {
        // Clear validation message on input
        document.getElementById('pathValidation').textContent = '';
        document.getElementById('pathValidation').className = 'validation-message';
    });
}

/**
 * Check server health
 */
async function checkServerHealth() {
    try {
        const response = await fetch(`${API_BASE}/health`);
        const data = await response.json();

        if (data.status === 'ok') {
            console.log('Server is running:', data.service);
        }
    } catch (error) {
        console.error('Server is not responding:', error);
        showStatus('Greška: Server nije dostupan. Proveri da li je backend pokrenut.', 'error');
    }
}

/**
 * Handle file selection
 */
function handleFileSelect(event) {
    const file = event.target.files[0];
    if (file) {
        setSelectedFile(file);
    }
}

/**
 * Set selected file
 */
function setSelectedFile(file) {
    selectedFile = file;

    // Update UI
    document.getElementById('dropZone').style.display = 'none';
    document.getElementById('selectedFile').style.display = 'flex';
    document.getElementById('fileName').textContent = file.name;
    document.getElementById('fileSize').textContent = formatFileSize(file.size);

    // Enable convert button
    document.getElementById('convertBtn').disabled = false;

    // Auto-fill output filename if empty
    const outputFilename = document.getElementById('outputFilename');
    if (!outputFilename.value) {
        const baseName = file.name.replace(/\.(kml|kmz)$/i, '');
        outputFilename.value = `${baseName}.geojson`;
    }
}

/**
 * Remove selected file
 */
function removeFile() {
    selectedFile = null;

    // Update UI
    document.getElementById('dropZone').style.display = 'block';
    document.getElementById('selectedFile').style.display = 'none';
    document.getElementById('fileInput').value = '';

    // Disable convert button
    document.getElementById('convertBtn').disabled = true;

    // Hide status message
    document.getElementById('statusMessage').style.display = 'none';
}

/**
 * Browse for output path (Note: Browser security doesn't allow direct folder browsing)
 */
function browsePath() {
    // Browser limitation: Cannot open folder picker directly
    // User needs to manually type or paste the path
    alert('Napomena: Pretraživač ne dozvoljava direktan odabir foldera.\n\nMolim vas unesite putanju ručno.\n\nPrimer:\n- Windows: C:\\Users\\YourName\\Documents\n- Linux/Mac: /home/yourname/documents');

    // Focus on input
    document.getElementById('outputPath').focus();
}

/**
 * Validate output path
 */
async function validatePath() {
    const pathInput = document.getElementById('outputPath');
    const path = pathInput.value.trim();
    const validationMsg = document.getElementById('pathValidation');

    if (!path) {
        validationMsg.textContent = '';
        validationMsg.className = 'validation-message';
        return;
    }

    try {
        const response = await fetch(`${API_BASE}/validate-path`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ path })
        });

        const data = await response.json();

        if (data.valid) {
            validationMsg.textContent = '✓ Putanja je validna i dostupna za pisanje';
            validationMsg.className = 'validation-message success';
        } else if (!data.exists) {
            validationMsg.textContent = '⚠ Putanja ne postoji';
            validationMsg.className = 'validation-message error';
        } else if (!data.is_directory) {
            validationMsg.textContent = '⚠ Putanja nije direktorijum';
            validationMsg.className = 'validation-message error';
        } else if (!data.writable) {
            validationMsg.textContent = '⚠ Nemate dozvolu za pisanje u ovaj direktorijum';
            validationMsg.className = 'validation-message error';
        } else {
            validationMsg.textContent = '⚠ Putanja nije validna';
            validationMsg.className = 'validation-message error';
        }
    } catch (error) {
        console.error('Error validating path:', error);
        validationMsg.textContent = '⚠ Greška pri validaciji putanje';
        validationMsg.className = 'validation-message error';
    }
}

/**
 * Convert file to GeoJSON
 */
async function convertFile() {
    if (!selectedFile) {
        showStatus('Molim vas odaberite fajl', 'error');
        return;
    }

    // Get settings
    const outputPath = document.getElementById('outputPath').value.trim();
    const outputFilename = document.getElementById('outputFilename').value.trim();
    const autoDetectCyrillic = document.getElementById('autoDetectCyrillic').checked;
    const convertToLatin = document.getElementById('convertToLatin').checked;

    // Validate
    if (outputPath && !outputFilename) {
        showStatus('Molim vas unesite naziv fajla', 'error');
        return;
    }

    // Show progress
    showProgress(true);
    document.getElementById('convertBtn').disabled = true;

    try {
        // Create FormData
        const formData = new FormData();
        formData.append('file', selectedFile);
        formData.append('output_path', outputPath);
        formData.append('output_filename', outputFilename);
        formData.append('auto_detect_cyrillic', autoDetectCyrillic);
        formData.append('convert_to_latin', convertToLatin);

        // Simulate progress (actual progress tracking would require chunked upload)
        updateProgress(30);

        // Send request
        const response = await fetch(`${API_BASE}/convert`, {
            method: 'POST',
            body: formData
        });

        updateProgress(70);

        const data = await response.json();

        updateProgress(100);

        if (data.success) {
            convertedGeoJSON = data.geojson;

            // Show success message
            showStatus(`✓ ${data.message}`, 'success');

            // Update map info
            document.getElementById('featureCount').textContent = data.geojson.metadata.feature_count;
            document.getElementById('savedPath').textContent = data.saved_to || 'Nije sačuvano na disk';

            // Display map
            displayMap(convertedGeoJSON);

            // Hide progress
            setTimeout(() => {
                showProgress(false);
            }, 1000);
        } else {
            throw new Error(data.error || 'Greška pri konverziji');
        }
    } catch (error) {
        console.error('Conversion error:', error);
        showStatus(`✗ Greška: ${error.message}`, 'error');
        showProgress(false);
    } finally {
        document.getElementById('convertBtn').disabled = false;
    }
}

/**
 * Show/hide progress bar
 */
function showProgress(show) {
    const progressContainer = document.getElementById('progressContainer');
    progressContainer.style.display = show ? 'block' : 'none';

    if (!show) {
        updateProgress(0);
    }
}

/**
 * Update progress bar
 */
function updateProgress(percent) {
    const progressBar = document.getElementById('progressBar');
    const progressText = document.getElementById('progressText');

    progressBar.style.width = `${percent}%`;

    if (percent < 100) {
        progressText.textContent = `Konvertujem... ${percent}%`;
    } else {
        progressText.textContent = 'Završeno!';
    }
}

/**
 * Show status message
 */
function showStatus(message, type = 'info') {
    const statusMsg = document.getElementById('statusMessage');
    statusMsg.textContent = message;
    statusMsg.className = `status-message ${type}`;
    statusMsg.style.display = 'block';

    // Auto-hide after 10 seconds for success messages
    if (type === 'success') {
        setTimeout(() => {
            statusMsg.style.display = 'none';
        }, 10000);
    }
}

/**
 * Format file size
 */
function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';

    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));

    return Math.round((bytes / Math.pow(k, i)) * 100) / 100 + ' ' + sizes[i];
}
