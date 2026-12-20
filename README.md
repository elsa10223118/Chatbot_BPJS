# Chatbot BPJS

Repositori Tugas Besar Pemrosesan Teks dan Suara Bahasa (NLP) Kelompok 1, IF VII B, STT Cipasung.

Proyek ini membangun chatbot informasi layanan BPJS Kesehatan berbasis klasifikasi intent. Pengguna menulis pertanyaan dalam Bahasa Indonesia, model memprediksi intent pertanyaan tersebut, lalu sistem menampilkan jawaban yang terpetakan untuk intent itu. Informasi yang diberikan bersifat administratif, bukan konsultasi medis.

## Anggota

- Sahrul Jamil (10223024)
- Adha Fadhil Muhammad
- Elsa Hendrayani

## Dataset

Dataset akan ditambahkan ke folder `data/` dengan kolom `text` untuk pertanyaan pengguna, `intent` untuk label maksud pertanyaan, dan `answer` untuk jawaban chatbot.

## Menjalankan Aplikasi Streamlit

Pasang dependensi lalu jalankan aplikasi dari root repositori:

```bash
pip install -r requirements.txt
streamlit run app.py
```

Aplikasi awal ini menyediakan antarmuka chat. Dataset dan model prediksi akan dihubungkan sesudah tahap data dan pemodelan selesai.

Panduan menghubungkan repositori ini ke Streamlit Community Cloud ada di `docs/deployment-streamlit.md`.

## Rencana Berikutnya

- Menyiapkan dataset dan tahap preprocessing.
- Melatih dan membandingkan TF-IDF dengan SVM dan IndoBERT.
- Mengevaluasi model dengan accuracy, precision, recall, F1 score, confusion matrix, dan error analysis.
- Memilih model terbaik dan menghubungkan intent terprediksi ke jawaban chatbot.
- Menyelesaikan demo deployment dan menyusun laporan akhir.

## Struktur Repositori

```text
.
├── .streamlit/
│   ├── config.toml
│   └── secrets.toml.example
├── app.py
├── data/
│   └── README.md
├── docs/
│   └── deployment-streamlit.md
├── models/
│   └── README.md
├── notebooks/
│   └── README.md
├── src/
│   ├── __init__.py
│   ├── predict.py
│   └── preprocessing.py
├── .gitignore
├── README.md
└── requirements.txt
```
