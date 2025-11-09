/**
 * Drag & Drop funkcionalnost
 */

document.addEventListener('DOMContentLoaded', () => {
    const dropZone = document.getElementById('dropZone');

    // Prevent default drag behaviors on entire document
    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
        document.body.addEventListener(eventName, preventDefaults, false);
    });

    function preventDefaults(e) {
        e.preventDefault();
        e.stopPropagation();
    }

    // Highlight drop zone when dragging over it
    ['dragenter', 'dragover'].forEach(eventName => {
        dropZone.addEventListener(eventName, highlight, false);
    });

    ['dragleave', 'drop'].forEach(eventName => {
        dropZone.addEventListener(eventName, unhighlight, false);
    });

    // Handle dropped files
    dropZone.addEventListener('drop', handleDrop, false);

    // Click to select file
    dropZone.addEventListener('click', () => {
        document.getElementById('fileInput').click();
    });

    /**
     * Highlight drop zone
     */
    function highlight(e) {
        dropZone.classList.add('drag-over');
    }

    /**
     * Remove highlight
     */
    function unhighlight(e) {
        dropZone.classList.remove('drag-over');
    }

    /**
     * Handle dropped files
     */
    function handleDrop(e) {
        const dt = e.dataTransfer;
        const files = dt.files;

        if (files.length > 0) {
            handleFiles(files);
        }
    }

    /**
     * Handle selected files
     */
    function handleFiles(files) {
        const file = files[0]; // Take only first file

        // Validate file type
        const fileName = file.name.toLowerCase();
        if (!fileName.endsWith('.kml') && !fileName.endsWith('.kmz')) {
            alert('Molim vas odaberite KML ili KMZ fajl');
            return;
        }

        // Validate file size (500 MB max)
        const maxSize = 500 * 1024 * 1024;
        if (file.size > maxSize) {
            alert('Fajl je prevelik. Maksimalna veličina je 500 MB.');
            return;
        }

        // Set selected file
        setSelectedFile(file);
    }
});
