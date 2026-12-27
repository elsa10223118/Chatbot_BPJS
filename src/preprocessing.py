import re

from Sastrawi.Stemmer.StemmerFactory import StemmerFactory
from Sastrawi.StopWordRemover.StopWordRemoverFactory import StopWordRemoverFactory

_stopword_factory = StopWordRemoverFactory()

# Kata negasi dikecualikan dari stopword removal, sama persis dengan
# notebook Dataset_Processing.ipynb yang menghasilkan text_classical
# untuk pelatihan model. Negasi dapat membalik maksud pertanyaan,
# misalnya "tidak aktif" berlawanan dengan "aktif".
KATA_NEGASI = {"tidak", "bukan", "belum", "jangan", "tak"}
STOPWORDS = set(_stopword_factory.get_stop_words()) - KATA_NEGASI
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
    # Variasi ejaan sapaan dan penutup yang lazim diketik pengguna,
    # dinormalisasi ke bentuk yang ada di data latih. Tanpa ini kata
    # seperti "hallo" tidak dikenal TF-IDF dan terprediksi
    # out_of_scope padahal maksudnya menyapa.
    "hallo": "halo",
    "hello": "halo",
    "helo": "halo",
    "halloo": "halo",
    "haloo": "halo",
    "haiii": "hai",
    "hii": "hai",
    "hei": "hai",
    "hey": "hai",
    "assalamualaikum": "halo",
    "asalamualaikum": "halo",
    "assalamu": "halo",
    "alaikum": "",
    "makasi": "makasih",
    "terimakasih": "terima kasih",
    "thanks": "terima kasih",
    "thank": "terima kasih",
    "bye": "sampai jumpa",
    "dadah": "sampai jumpa",
}


def preprocess_klasik(teks: str) -> str:
    """Preprocessing jalur klasik untuk model berbasis TF-IDF.

    Urutannya sama persis dengan pelatihan: case folding, pembuangan
    karakter selain huruf kecil, digit, dan spasi, normalisasi slang,
    perapian spasi, stopword removal dengan pengecualian kata negasi,
    lalu stemming Sastrawi. Input pengguna harus melewati fungsi ini
    sebelum masuk ke model TF-IDF dengan SVM.
    """
    t = str(teks).lower()
    t = re.sub(r"[^a-z0-9\s]", " ", t)
    for kata_asal, kata_baku in KAMUS_SLANG.items():
        t = re.sub(rf"\b{kata_asal}\b", kata_baku, t)
    t = re.sub(r"\s+", " ", t).strip()
    t = " ".join(kata for kata in t.split() if kata not in STOPWORDS)
    t = _stemmer.stem(t)
    return t


def preprocess_ringan(teks: str) -> str:
    """Preprocessing ringan untuk model transformer seperti IndoBERT."""
    return re.sub(r"\s+", " ", str(teks)).strip()
