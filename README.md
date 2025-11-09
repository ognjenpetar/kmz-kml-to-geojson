# 📍 KMZ/KML to GeoJSON Converter

Profesionalna web aplikacija za konverziju KML/KMZ fajlova u GeoJSON format sa punom podrškom za srpsku ćirilicu i interaktivnim prikazom na mapi.

## ✨ Funkcionalnosti

- ✅ **Drag & Drop** - Jednostavno prevucite fajl ili kliknite za odabir
- ✅ **Podrška za velike fajlove** - Do 500 MB
- ✅ **Srpska ćirilica** - Automatska detekcija i konverzija encodinga
- ✅ **Svi atributi** - Čuva sve originalne atribute iz KML/KMZ
- ✅ **Geografske transformacije** - WGS84 (EPSG:4326) koordinatni sistem
- ✅ **File browser** - Odabir putanje i naziva za snimanje
- ✅ **Interaktivna mapa** - Leaflet mapa sa preview-om konvertovanog GeoJSON-a
- ✅ **Validacija putanje** - Provera da li putanja postoji i ima dozvole za pisanje
- ✅ **Progress tracking** - Vizuelni prikaz napretka konverzije

## 📋 Tehnologije

### Backend
- **Python 3.7+**
- **Flask** - Web framework
- **fastkml** - KML parsing
- **lxml** - XML parsing
- **geojson** - GeoJSON generation
- **chardet** - Encoding detection
- **pyproj** - Coordinate transformations

### Frontend
- **HTML5/CSS3**
- **Vanilla JavaScript**
- **Leaflet.js** - Interaktivna mapa
- **OpenStreetMap** - Tile provider

## 🚀 Instalacija

### 1. Klonirajte repozitorijum

```bash
git clone https://github.com/yourusername/kmz-kml-to-geojson.git
cd kmz-kml-to-geojson
```

### 2. Instalirajte Python zavisnosti

```bash
pip install -r requirements.txt
```

**Napomena:** Preporučuje se korišćenje virtualnog okruženja:

```bash
# Kreiranje virtualnog okruženja
python -m venv venv

# Aktivacija virtualnog okruženja
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Instalacija zavisnosti
pip install -r requirements.txt
```

## 🎯 Pokretanje Aplikacije

### 1. Pokrenite backend server

```bash
cd backend
python app.py
```

Server će se pokrenuti na `http://localhost:5000`

### 2. Otvorite aplikaciju u browseru

Otvorite browser i idite na:
```
http://localhost:5000
```

## 📖 Korišćenje

### Korak 1: Odabir fajla

1. **Drag & Drop**: Prevucite KML ili KMZ fajl u drop zonu
2. **Ili**: Kliknite na drop zonu i odaberite fajl iz fajl browsera

**Podržani formati:**
- `.kml` - Keyhole Markup Language
- `.kmz` - Kompresovani KML (ZIP arhiva)

**Maksimalna veličina:** 500 MB

### Korak 2: Podešavanja snimanja

1. **Folder za snimanje** (opciono):
   - Unesite punu putanju do foldera gde želite da sačuvate GeoJSON
   - Primer (Windows): `C:\Users\YourName\Documents`
   - Primer (Linux/Mac): `/home/yourname/documents`
   - Sistem će automatski validirati putanju

2. **Naziv fajla** (opciono):
   - Unesite naziv za GeoJSON fajl
   - Auto-popunjava se na osnovu originalnog fajla
   - Ekstenzija `.geojson` se automatski dodaje

3. **Opcije encodinga:**
   - ☑ **Automatski detektuj ćirilicu** - Preporučeno (uključeno po default-u)
   - ☐ **Konvertuj ćirilicu u latinicu** - Opciono

### Korak 3: Konverzija

Kliknite na dugme **"Konvertuj u GeoJSON"**

- Progress bar će prikazati napredak konverzije
- Status poruka će potvrditi uspešnu konverziju
- Fajl će biti sačuvan na zadatoj lokaciji (ako je definisana)

### Korak 4: Pregled na mapi

Nakon uspešne konverzije:

- **Mapa** će automatski prikazati sve GeoJSON features
- **Zoom** će se automatski podesiti na prikazane objekte
- **Klik na feature** prikazuje popup sa svim atributima
- **Hover** menja boju feature-a

**Informacije:**
- Broj Features - Ukupan broj prostornih objekata
- Koordinatni sistem - EPSG:4326 (WGS84)
- Putanja - Gde je fajl sačuvan

## 🔧 Struktura Projekta

```
kmz-kml-to-geojson/
├── backend/
│   ├── app.py              # Flask aplikacija
│   ├── converter.py        # KML/KMZ → GeoJSON konverter
│   └── encodings.py        # Obrada srpske ćirilice
├── frontend/
│   ├── index.html          # UI
│   ├── css/
│   │   └── style.css       # Stilovi
│   └── js/
│       ├── app.js          # Glavna logika
│       ├── dragdrop.js     # Drag & drop
│       └── map.js          # Leaflet mapa
├── requirements.txt        # Python zavisnosti
└── README.md              # Dokumentacija
```

## 📝 API Endpoints

### `POST /api/convert`

Konvertuje KML/KMZ fajl u GeoJSON

**Request:**
- `file`: KML/KMZ fajl (multipart/form-data)
- `output_path`: Putanja za snimanje (opciono)
- `output_filename`: Naziv fajla (opciono)
- `auto_detect_cyrillic`: Boolean (default: true)
- `convert_to_latin`: Boolean (default: false)

**Response:**
```json
{
  "success": true,
  "geojson": { ... },
  "saved_to": "/path/to/output.geojson",
  "message": "Konvertovano 25 features"
}
```

### `POST /api/validate-path`

Validira putanju za snimanje

**Request:**
```json
{
  "path": "/path/to/directory"
}
```

**Response:**
```json
{
  "valid": true,
  "exists": true,
  "is_directory": true,
  "writable": true,
  "message": "Putanja je validna"
}
```

### `GET /api/health`

Health check endpoint

**Response:**
```json
{
  "status": "ok",
  "service": "KML/KMZ to GeoJSON Converter"
}
```

## 🔍 Tipovi Geometrija

Konverter podržava sve standardne KML geometrije:

- **Point** - Tačke
- **LineString** - Linije
- **Polygon** - Poligoni (sa outer i inner boundary)
- **MultiGeometry** - Kombinovane geometrije
- **GeometryCollection** - Kolekcije različitih geometrija

## 🎨 Stilovi i Atributi

### Očuvani atributi:

- `name` - Naziv
- `description` - Opis
- **ExtendedData** - Svi custom atributi
- **SimpleData** - Schema-based podaci

Svi atributi se čuvaju u GeoJSON `properties` objektu.

## 🌍 Koordinatni Sistemi

- **Ulaz**: Bilo koji koordinatni sistem (automatska detekcija)
- **Izlaz**: WGS84 (EPSG:4326) - standard za GeoJSON
- **Transformacija**: Automatska preko `pyproj`

## 🐛 Troubleshooting

### Server se ne pokreće

```bash
# Proveri da li je Python instaliran
python --version

# Proveri da li su zavisnosti instalirane
pip list

# Reinstaliraj zavisnosti
pip install -r requirements.txt --force-reinstall
```

### Greška pri konverziji

- Proveri da li je fajl validni KML/KMZ
- Pokušaj sa manjim fajlom za testiranje
- Proveri konzolu browsera za detalje greške (F12)

### Putanja nije validna

- Proveri da putanja postoji
- Proveri da imaš dozvole za pisanje
- Koristi punu (apsolutnu) putanju, ne relativnu

### Ćirilica se ne prikazuje pravilno

- Uključi opciju "Automatski detektuj ćirilicu"
- Ako problem persista, uključi "Konvertuj ćirilicu u latinicu"

## 📄 Licenca

MIT License - Slobodno koristite i modifikujte

## 👨‍💻 Autor

Vaše ime ili organizacija

## 🤝 Doprinos

Pull requests su dobrodošli! Za velike izmene, molim vas prvo otvorite issue da diskutujemo šta želite da promenite.

## 📞 Podrška

Ako imate pitanja ili probleme, otvorite issue na GitHub repozitorijumu.

---

**Uživajte u konverziji! 🎉**
