import re

from Sastrawi.Stemmer.StemmerFactory import StemmerFactory
from Sastrawi.StopWordRemover.StopWordRemoverFactory import StopWordRemoverFactory

_stopword = StopWordRemoverFactory().create_stop_word_remover()
_stemmer = StemmerFactory().create_stemmer()

KAMUS_SLANG = {
    "gak": "tidak",
    "ga": "tidak",
    "nggak": "tidak",
    "tdk": "tidak",
    "gimana": "bagaimana",
    "kalo": "kalau",
    "klo": "kalau",
    "udh": "sudah",
    "udah": "sudah",
    "blm": "belum",
    "yg": "yang",
    "dg": "dengan",
    "utk": "untuk",
    "krn": "karena",
    "sy": "saya",
    "aku": "saya",
    "tolong": "",
}


def preprocess_klasik(teks: str) -> str:
    """Preprocessing jalur klasik untuk model berbasis TF-IDF."""
    t = str(teks).lower()
    t = re.sub(r"[^a-z0-9\s]", " ", t)
    for kata_asal, kata_baku in KAMUS_SLANG.items():
        t = re.sub(rf"\b{kata_asal}\b", kata_baku, t)
    t = re.sub(r"\s+", " ", t).strip()
    t = _stopword.remove(t)
    t = _stemmer.stem(t)
    return t


def preprocess_ringan(teks: str) -> str:
    """Preprocessing ringan untuk model transformer seperti IndoBERT."""
    return re.sub(r"\s+", " ", str(teks)).strip()
