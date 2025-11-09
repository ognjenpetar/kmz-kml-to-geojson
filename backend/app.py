"""
Flask backend za KML/KMZ to GeoJSON konverter
"""
import os
import logging
import tempfile
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from werkzeug.utils import secure_filename

from converter import KMLToGeoJSONConverter

# Logging setup
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Flask app setup
app = Flask(__name__, static_folder='../frontend', static_url_path='')
CORS(app)

# Configuration
UPLOAD_FOLDER = tempfile.gettempdir()
ALLOWED_EXTENSIONS = {'kml', 'kmz'}
MAX_FILE_SIZE = 500 * 1024 * 1024  # 500 MB

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_FILE_SIZE


def allowed_file(filename):
    """Provera da li je fajl dozvoljen"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/')
def index():
    """Serve frontend"""
    return send_from_directory(app.static_folder, 'index.html')


@app.route('/api/convert', methods=['POST'])
def convert_file():
    """
    Konvertuje KML/KMZ fajl u GeoJSON

    Očekuje:
    - 'file': KML/KMZ fajl
    - 'output_path': Putanja za čuvanje (opciono)
    - 'output_filename': Naziv fajla (opciono)
    - 'auto_detect_cyrillic': Boolean (default: true)
    - 'convert_to_latin': Boolean (default: false)

    Returns:
    - GeoJSON FeatureCollection
    """
    try:
        # Provera da li je fajl poslat
        if 'file' not in request.files:
            return jsonify({'error': 'Nije poslat fajl'}), 400

        file = request.files['file']

        if file.filename == '':
            return jsonify({'error': 'Nije odabran fajl'}), 400

        if not allowed_file(file.filename):
            return jsonify({'error': 'Nije dozvoljen tip fajla. Koristi .kml ili .kmz'}), 400

        # Sačuvaj uploaded fajl privremeno
        filename = secure_filename(file.filename)
        temp_input_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(temp_input_path)

        logger.info(f"Primljen fajl: {filename}")

        # Parsuj parametre
        auto_detect_cyrillic = request.form.get('auto_detect_cyrillic', 'true').lower() == 'true'
        convert_to_latin = request.form.get('convert_to_latin', 'false').lower() == 'true'
        output_path = request.form.get('output_path', '')
        output_filename = request.form.get('output_filename', '')

        # Kreiraj konverter
        converter = KMLToGeoJSONConverter(
            auto_detect_cyrillic=auto_detect_cyrillic,
            convert_to_latin=convert_to_latin
        )

        # Odredi output putanju
        final_output_path = None
        if output_path and output_filename:
            final_output_path = os.path.join(output_path, output_filename)
            if not output_filename.endswith('.geojson'):
                final_output_path += '.geojson'

        # Konvertuj
        geojson_data = converter.convert(temp_input_path, final_output_path)

        # Obriši privremeni fajl
        try:
            os.remove(temp_input_path)
        except:
            pass

        logger.info(f"Konverzija uspešna: {len(geojson_data['features'])} features")

        return jsonify({
            'success': True,
            'geojson': geojson_data,
            'saved_to': final_output_path if final_output_path else None,
            'message': f'Konvertovano {geojson_data["metadata"]["feature_count"]} features'
        })

    except Exception as e:
        logger.error(f"Greška pri konverziji: {e}", exc_info=True)
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/validate-path', methods=['POST'])
def validate_path():
    """
    Validira da li putanja postoji i da li ima dozvole za pisanje

    Očekuje:
    - 'path': Putanja za validaciju

    Returns:
    - valid: Boolean
    - exists: Boolean
    - writable: Boolean
    """
    try:
        data = request.get_json()
        path = data.get('path', '')

        if not path:
            return jsonify({'valid': False, 'message': 'Putanja nije zadata'})

        # Proveri da li postoji
        exists = os.path.exists(path)

        # Proveri da li je direktorijum
        is_directory = os.path.isdir(path) if exists else False

        # Proveri da li ima dozvole za pisanje
        writable = os.access(path, os.W_OK) if exists else False

        # Ako ne postoji, proveri parent direktorijum
        if not exists:
            parent = os.path.dirname(path)
            if parent and os.path.exists(parent):
                writable = os.access(parent, os.W_OK)

        return jsonify({
            'valid': is_directory and writable,
            'exists': exists,
            'is_directory': is_directory,
            'writable': writable,
            'message': 'Putanja je validna' if (is_directory and writable) else 'Putanja nije validna'
        })

    except Exception as e:
        logger.error(f"Greška pri validaciji putanje: {e}")
        return jsonify({
            'valid': False,
            'error': str(e)
        }), 500


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'ok',
        'service': 'KML/KMZ to GeoJSON Converter'
    })


if __name__ == '__main__':
    # Pokreni Flask development server
    logger.info("Pokretanje KML/KMZ to GeoJSON Converter servera...")
    logger.info("Otvori http://localhost:5000 u browseru")
    app.run(debug=True, host='0.0.0.0', port=5000)
