"""
Modul za obradu encoding-a i srpske ćirilice
"""
import chardet
import logging

logger = logging.getLogger(__name__)


class EncodingHandler:
    """Handler za detekciju i konverziju encoding-a sa fokusom na srpsku ćirilicu"""

    # Mapping za srpske karaktere (za fallback)
    CYRILLIC_TO_LATIN = {
        'А': 'A', 'Б': 'B', 'В': 'V', 'Г': 'G', 'Д': 'D', 'Ђ': 'Đ', 'Е': 'E',
        'Ж': 'Ž', 'З': 'Z', 'И': 'I', 'Ј': 'J', 'К': 'K', 'Л': 'L', 'Љ': 'Lj',
        'М': 'M', 'Н': 'N', 'Њ': 'Nj', 'О': 'O', 'П': 'P', 'Р': 'R', 'С': 'S',
        'Т': 'T', 'Ћ': 'Ć', 'У': 'U', 'Ф': 'F', 'Х': 'H', 'Ц': 'C', 'Ч': 'Č',
        'Џ': 'Dž', 'Ш': 'Š',
        'а': 'a', 'б': 'b', 'в': 'v', 'г': 'g', 'д': 'd', 'ђ': 'đ', 'е': 'e',
        'ж': 'ž', 'з': 'z', 'и': 'i', 'ј': 'j', 'к': 'k', 'л': 'l', 'љ': 'lj',
        'м': 'm', 'н': 'n', 'њ': 'nj', 'о': 'o', 'п': 'p', 'р': 'r', 'с': 's',
        'т': 't', 'ћ': 'ć', 'у': 'u', 'ф': 'f', 'х': 'h', 'ц': 'c', 'ч': 'č',
        'џ': 'dž', 'ш': 'š'
    }

    @staticmethod
    def detect_encoding(content_bytes):
        """
        Detektuje encoding sadržaja

        Args:
            content_bytes: Bajt sadržaj

        Returns:
            str: Detektovani encoding
        """
        try:
            result = chardet.detect(content_bytes)
            encoding = result.get('encoding', 'utf-8')
            confidence = result.get('confidence', 0)

            logger.info(f"Detektovan encoding: {encoding} (confidence: {confidence})")

            # Mapiranje nekih čestih encodinga za srpski
            encoding_map = {
                'ISO-8859-5': 'cp1251',  # Ćirilica
                'windows-1251': 'cp1251',
                'ISO-8859-2': 'cp1250',  # Latinica (srednja Evropa)
                'windows-1250': 'cp1250',
            }

            return encoding_map.get(encoding, encoding or 'utf-8')

        except Exception as e:
            logger.error(f"Greška pri detekciji encodinga: {e}")
            return 'utf-8'

    @staticmethod
    def decode_content(content_bytes, encoding=None):
        """
        Dekoduje sadržaj u UTF-8 string

        Args:
            content_bytes: Bajt sadržaj
            encoding: Opcioni encoding (ako nije dat, biće detektovan)

        Returns:
            str: Dekodirani UTF-8 string
        """
        if encoding is None:
            encoding = EncodingHandler.detect_encoding(content_bytes)

        # Lista encodinga za probanje (fallback)
        encodings_to_try = [
            encoding,
            'utf-8',
            'cp1251',  # Ćirilica Windows
            'iso-8859-5',  # Ćirilica ISO
            'cp1250',  # Latinica Windows
            'iso-8859-2',  # Latinica ISO
            'latin-1',
        ]

        for enc in encodings_to_try:
            try:
                decoded = content_bytes.decode(enc)
                logger.info(f"Uspešno dekodovano sa {enc}")
                return decoded
            except (UnicodeDecodeError, LookupError):
                continue

        # Poslednji pokušaj - ignoriši greške
        logger.warning("Korišćenje 'ignore' strategije za dekodovanje")
        return content_bytes.decode('utf-8', errors='ignore')

    @staticmethod
    def cyrillic_to_latin(text):
        """
        Konvertuje srpski ćirilični tekst u latinicu

        Args:
            text: Tekst sa ćirilicom

        Returns:
            str: Tekst sa latinicom
        """
        result = []
        i = 0
        while i < len(text):
            # Proveri za digrame (dž, lj, nj)
            if i < len(text) - 1:
                two_char = text[i:i+2]
                if two_char == 'Џ':
                    result.append('Dž')
                    i += 1
                    continue
                elif two_char == 'Љ':
                    result.append('Lj')
                    i += 1
                    continue
                elif two_char == 'Њ':
                    result.append('Nj')
                    i += 1
                    continue

            # Regularni mapping
            char = text[i]
            result.append(EncodingHandler.CYRILLIC_TO_LATIN.get(char, char))
            i += 1

        return ''.join(result)

    @staticmethod
    def normalize_text(text, to_latin=False):
        """
        Normalizuje tekst u UTF-8 i opciono konvertuje ćirilicu

        Args:
            text: Input tekst
            to_latin: Da li konvertovati ćirilicu u latinicu

        Returns:
            str: Normalizovani tekst
        """
        if not text:
            return text

        # Osiguraj da je UTF-8
        if isinstance(text, bytes):
            text = EncodingHandler.decode_content(text)

        # Konvertuj ćirilicu ako je potrebno
        if to_latin:
            text = EncodingHandler.cyrillic_to_latin(text)

        return text

    @staticmethod
    def is_cyrillic(text):
        """
        Proverava da li tekst sadrži ćirilične karaktere

        Args:
            text: Tekst za proveru

        Returns:
            bool: True ako sadrži ćirilicu
        """
        if not text:
            return False

        cyrillic_chars = set(EncodingHandler.CYRILLIC_TO_LATIN.keys())
        return any(char in cyrillic_chars for char in text)
