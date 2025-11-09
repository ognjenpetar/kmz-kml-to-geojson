"""
Konverter za KML/KMZ u GeoJSON format
Čuva sve atribute i podržava srpsku ćirilicu
"""
import os
import json
import zipfile
import logging
from io import BytesIO
from typing import Dict, List, Any, Optional
from xml.etree import ElementTree as ET

from lxml import etree
from fastkml import kml
from fastkml.geometry import Geometry
import geojson
from pyproj import Transformer

from encodings import EncodingHandler

logger = logging.getLogger(__name__)


class KMLToGeoJSONConverter:
    """Konverter KML/KMZ fajlova u GeoJSON format"""

    # KML namespace
    KML_NS = '{http://www.opengis.net/kml/2.2}'

    def __init__(self, auto_detect_cyrillic=True, convert_to_latin=False):
        """
        Inicijalizacija konvertera

        Args:
            auto_detect_cyrillic: Automatski detektuj encoding
            convert_to_latin: Konvertuj ćirilicu u latinicu
        """
        self.auto_detect_cyrillic = auto_detect_cyrillic
        self.convert_to_latin = convert_to_latin
        self.encoding_handler = EncodingHandler()

        # Transformer za koordinate (većina KML je već WGS84, ali za svaki slučaj)
        self.transformer = Transformer.from_crs("EPSG:4326", "EPSG:4326", always_xy=True)

    def convert(self, file_path: str, output_path: Optional[str] = None) -> Dict[str, Any]:
        """
        Konvertuje KML/KMZ fajl u GeoJSON

        Args:
            file_path: Putanja do KML/KMZ fajla
            output_path: Opciona putanja za čuvanje GeoJSON fajla

        Returns:
            Dict sa GeoJSON strukturom
        """
        try:
            logger.info(f"Započinjem konverziju: {file_path}")

            # Učitaj i parsuj KML
            kml_content = self._load_file(file_path)

            # Detektuj i normalizuj encoding
            if self.auto_detect_cyrillic:
                if isinstance(kml_content, bytes):
                    kml_content = self.encoding_handler.decode_content(kml_content)

            # Parsuj KML
            features = self._parse_kml(kml_content)

            # Kreiraj GeoJSON FeatureCollection
            feature_collection = {
                "type": "FeatureCollection",
                "features": features,
                "metadata": {
                    "source": os.path.basename(file_path),
                    "feature_count": len(features),
                    "crs": "EPSG:4326"
                }
            }

            # Sačuvaj ako je output_path dat
            if output_path:
                self._save_geojson(feature_collection, output_path)

            logger.info(f"Konverzija završena: {len(features)} features")
            return feature_collection

        except Exception as e:
            logger.error(f"Greška pri konverziji: {e}", exc_info=True)
            raise

    def _load_file(self, file_path: str) -> bytes:
        """
        Učitava KML ili KMZ fajl

        Args:
            file_path: Putanja do fajla

        Returns:
            bytes: KML sadržaj
        """
        if file_path.lower().endswith('.kmz'):
            return self._extract_kmz(file_path)
        else:
            with open(file_path, 'rb') as f:
                return f.read()

    def _extract_kmz(self, kmz_path: str) -> bytes:
        """
        Ekstraktuje KML iz KMZ arhive

        Args:
            kmz_path: Putanja do KMZ fajla

        Returns:
            bytes: KML sadržaj
        """
        logger.info(f"Ekstrahujem KMZ: {kmz_path}")

        with zipfile.ZipFile(kmz_path, 'r') as kmz:
            # Pronađi prvi .kml fajl u arhivi
            kml_files = [f for f in kmz.namelist() if f.lower().endswith('.kml')]

            if not kml_files:
                raise ValueError("Nije pronađen KML fajl u KMZ arhivi")

            # Uzmi prvi KML fajl (obično je doc.kml)
            kml_file = kml_files[0]
            logger.info(f"Pronađen KML fajl: {kml_file}")

            return kmz.read(kml_file)

    def _parse_kml(self, kml_content: str) -> List[Dict]:
        """
        Parsira KML sadržaj i ekstraktuje features

        Args:
            kml_content: KML sadržaj (string)

        Returns:
            List sa GeoJSON features
        """
        features = []

        try:
            # Parsuj sa lxml za bolju kontrolu
            if isinstance(kml_content, str):
                kml_content = kml_content.encode('utf-8')

            root = etree.fromstring(kml_content)

            # Pronađi sve Placemark elemente
            placemarks = root.xpath('//kml:Placemark', namespaces={'kml': 'http://www.opengis.net/kml/2.2'})

            logger.info(f"Pronađeno {len(placemarks)} Placemark elemenata")

            for placemark in placemarks:
                feature = self._parse_placemark(placemark)
                if feature:
                    features.append(feature)

        except Exception as e:
            logger.error(f"Greška pri parsiranju KML: {e}", exc_info=True)
            # Pokušaj sa fastkml kao fallback
            features = self._parse_with_fastkml(kml_content)

        return features

    def _parse_placemark(self, placemark) -> Optional[Dict]:
        """
        Parsira pojedinačni Placemark element

        Args:
            placemark: lxml Element

        Returns:
            Dict sa GeoJSON Feature ili None
        """
        try:
            properties = {}

            # Ekstraktuj name
            name_elem = placemark.find('.//{http://www.opengis.net/kml/2.2}name')
            if name_elem is not None and name_elem.text:
                name = self._normalize_text(name_elem.text)
                properties['name'] = name

            # Ekstraktuj description
            desc_elem = placemark.find('.//{http://www.opengis.net/kml/2.2}description')
            if desc_elem is not None and desc_elem.text:
                desc = self._normalize_text(desc_elem.text)
                properties['description'] = desc

            # Ekstraktuj ExtendedData (custom atributi)
            extended_data = self._parse_extended_data(placemark)
            properties.update(extended_data)

            # Ekstraktuj geometriju
            geometry = self._parse_geometry(placemark)

            if not geometry:
                logger.warning(f"Placemark bez geometrije: {properties.get('name', 'Unknown')}")
                return None

            # Kreiraj GeoJSON Feature
            feature = {
                "type": "Feature",
                "geometry": geometry,
                "properties": properties
            }

            return feature

        except Exception as e:
            logger.error(f"Greška pri parsiranju Placemark: {e}")
            return None

    def _parse_extended_data(self, placemark) -> Dict:
        """
        Parsira ExtendedData element i ekstraktuje custom atribute

        Args:
            placemark: lxml Element

        Returns:
            Dict sa atributima
        """
        attributes = {}

        extended_data = placemark.find('.//{http://www.opengis.net/kml/2.2}ExtendedData')
        if extended_data is not None:
            # Data elementi
            for data in extended_data.findall('.//{http://www.opengis.net/kml/2.2}Data'):
                name = data.get('name')
                value_elem = data.find('.//{http://www.opengis.net/kml/2.2}value')

                if name and value_elem is not None and value_elem.text:
                    value = self._normalize_text(value_elem.text)
                    attributes[name] = value

            # SchemaData elementi (za kompleksnije strukture)
            for schema_data in extended_data.findall('.//{http://www.opengis.net/kml/2.2}SchemaData'):
                for simple_data in schema_data.findall('.//{http://www.opengis.net/kml/2.2}SimpleData'):
                    name = simple_data.get('name')
                    if name and simple_data.text:
                        value = self._normalize_text(simple_data.text)
                        attributes[name] = value

        return attributes

    def _parse_geometry(self, placemark) -> Optional[Dict]:
        """
        Parsira geometriju iz Placemark-a

        Args:
            placemark: lxml Element

        Returns:
            Dict sa GeoJSON geometrijom ili None
        """
        # Point
        point = placemark.find('.//{http://www.opengis.net/kml/2.2}Point')
        if point is not None:
            return self._parse_point(point)

        # LineString
        linestring = placemark.find('.//{http://www.opengis.net/kml/2.2}LineString')
        if linestring is not None:
            return self._parse_linestring(linestring)

        # Polygon
        polygon = placemark.find('.//{http://www.opengis.net/kml/2.2}Polygon')
        if polygon is not None:
            return self._parse_polygon(polygon)

        # MultiGeometry
        multigeometry = placemark.find('.//{http://www.opengis.net/kml/2.2}MultiGeometry')
        if multigeometry is not None:
            return self._parse_multigeometry(multigeometry)

        return None

    def _parse_point(self, point_elem) -> Dict:
        """Parsira Point geometriju"""
        coords_elem = point_elem.find('.//{http://www.opengis.net/kml/2.2}coordinates')
        if coords_elem is not None and coords_elem.text:
            coords = self._parse_coordinates(coords_elem.text)
            if coords:
                return {
                    "type": "Point",
                    "coordinates": coords[0]
                }
        return None

    def _parse_linestring(self, linestring_elem) -> Dict:
        """Parsira LineString geometriju"""
        coords_elem = linestring_elem.find('.//{http://www.opengis.net/kml/2.2}coordinates')
        if coords_elem is not None and coords_elem.text:
            coords = self._parse_coordinates(coords_elem.text)
            if coords:
                return {
                    "type": "LineString",
                    "coordinates": coords
                }
        return None

    def _parse_polygon(self, polygon_elem) -> Dict:
        """Parsira Polygon geometriju"""
        rings = []

        # Outer boundary
        outer_boundary = polygon_elem.find('.//{http://www.opengis.net/kml/2.2}outerBoundaryIs')
        if outer_boundary is not None:
            linear_ring = outer_boundary.find('.//{http://www.opengis.net/kml/2.2}LinearRing')
            if linear_ring is not None:
                coords_elem = linear_ring.find('.//{http://www.opengis.net/kml/2.2}coordinates')
                if coords_elem is not None and coords_elem.text:
                    coords = self._parse_coordinates(coords_elem.text)
                    if coords:
                        rings.append(coords)

        # Inner boundaries (holes)
        for inner_boundary in polygon_elem.findall('.//{http://www.opengis.net/kml/2.2}innerBoundaryIs'):
            linear_ring = inner_boundary.find('.//{http://www.opengis.net/kml/2.2}LinearRing')
            if linear_ring is not None:
                coords_elem = linear_ring.find('.//{http://www.opengis.net/kml/2.2}coordinates')
                if coords_elem is not None and coords_elem.text:
                    coords = self._parse_coordinates(coords_elem.text)
                    if coords:
                        rings.append(coords)

        if rings:
            return {
                "type": "Polygon",
                "coordinates": rings
            }
        return None

    def _parse_multigeometry(self, multigeometry_elem) -> Dict:
        """Parsira MultiGeometry"""
        geometries = []

        for child in multigeometry_elem:
            tag = child.tag.replace('{http://www.opengis.net/kml/2.2}', '')

            if tag == 'Point':
                geom = self._parse_point(child)
            elif tag == 'LineString':
                geom = self._parse_linestring(child)
            elif tag == 'Polygon':
                geom = self._parse_polygon(child)
            else:
                continue

            if geom:
                geometries.append(geom)

        if not geometries:
            return None

        # Ako je samo jedna geometrija, vrati je direktno
        if len(geometries) == 1:
            return geometries[0]

        # Inače, kreiraj GeometryCollection
        return {
            "type": "GeometryCollection",
            "geometries": geometries
        }

    def _parse_coordinates(self, coord_text: str) -> List:
        """
        Parsira KML koordinate u GeoJSON format

        Args:
            coord_text: String sa koordinatama (lon,lat,alt lon,lat,alt ...)

        Returns:
            List koordinata [[lon, lat], [lon, lat], ...]
        """
        coordinates = []

        # KML format: lon,lat,alt (razdvojeno razmakom ili novim redom)
        coord_text = coord_text.strip()
        coord_pairs = coord_text.split()

        for pair in coord_pairs:
            parts = pair.strip().split(',')
            if len(parts) >= 2:
                try:
                    lon = float(parts[0])
                    lat = float(parts[1])
                    # Ignoriši altitude za 2D GeoJSON (može se dodati kao 3D ako treba)
                    coordinates.append([lon, lat])
                except ValueError:
                    logger.warning(f"Nevalidne koordinate: {pair}")
                    continue

        return coordinates

    def _parse_with_fastkml(self, kml_content: bytes) -> List[Dict]:
        """
        Fallback parsiranje sa fastkml bibliotekom

        Args:
            kml_content: KML sadržaj

        Returns:
            List GeoJSON features
        """
        logger.info("Pokušavam parsiranje sa fastkml")
        features = []

        try:
            k = kml.KML()
            if isinstance(kml_content, str):
                kml_content = kml_content.encode('utf-8')

            k.from_string(kml_content)

            # Iteriraj kroz sve features
            for feature in k.features():
                features.extend(self._extract_fastkml_features(feature))

        except Exception as e:
            logger.error(f"Greška pri fastkml parsiranju: {e}")

        return features

    def _extract_fastkml_features(self, feature) -> List[Dict]:
        """Rekurzivno ekstraktuje features iz fastkml objekta"""
        features = []

        try:
            # Ako je Placemark
            if hasattr(feature, 'geometry') and feature.geometry:
                properties = {
                    'name': self._normalize_text(feature.name) if feature.name else None,
                    'description': self._normalize_text(feature.description) if feature.description else None
                }

                # Ekstraktuj extended data ako postoji
                if hasattr(feature, 'extended_data') and feature.extended_data:
                    # Dodaj extended data u properties
                    pass  # TODO: implementiraj ako je potrebno

                # Konvertuj geometriju
                geom_dict = json.loads(feature.geometry.geojson)

                features.append({
                    "type": "Feature",
                    "geometry": geom_dict,
                    "properties": properties
                })

            # Ako je Container (Folder ili Document), rekurzivno obradi
            if hasattr(feature, 'features'):
                for child in feature.features():
                    features.extend(self._extract_fastkml_features(child))

        except Exception as e:
            logger.error(f"Greška pri ekstrakciji feature: {e}")

        return features

    def _normalize_text(self, text: str) -> str:
        """Normalizuje tekst (encoding i opciono ćirilica)"""
        return self.encoding_handler.normalize_text(text, to_latin=self.convert_to_latin)

    def _save_geojson(self, feature_collection: Dict, output_path: str):
        """
        Čuva GeoJSON u fajl

        Args:
            feature_collection: GeoJSON FeatureCollection
            output_path: Putanja za čuvanje
        """
        # Kreiraj folder ako ne postoji
        output_dir = os.path.dirname(output_path)
        if output_dir and not os.path.exists(output_dir):
            os.makedirs(output_dir, exist_ok=True)

        # Sačuvaj sa pretty print
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(feature_collection, f, ensure_ascii=False, indent=2)

        logger.info(f"GeoJSON sačuvan: {output_path}")
