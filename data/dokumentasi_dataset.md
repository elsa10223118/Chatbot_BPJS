# Dokumentasi Dataset Chatbot Informasi Layanan BPJS Kesehatan

## Sumber Data
Dataset disusun manual berdasarkan kerangka regulasi resmi:
Peraturan Presiden Nomor 82 Tahun 2018, Peraturan Presiden Nomor 64 Tahun 2020,
Peraturan Presiden Nomor 59 Tahun 2024 (Kelas Rawat Inap Standar), dan
Peraturan Menteri Kesehatan Nomor 3 Tahun 2023, dilengkapi kanal resmi BPJS
Kesehatan (aplikasi Mobile JKN, WhatsApp PANDAWA, Care Center 165, program REHAB).
Seluruh contoh pertanyaan dan jawaban ditulis asli untuk proyek ini dan tidak diambil dari dataset publik.

## Statistik
- Total contoh: 1100 baris
- Jumlah label: 22 (21 intent + out_of_scope)
- Distribusi: seimbang, antara 50 dan 50 contoh per label
- Panjang teks: rata-rata 8.4 kata, rentang 2 sampai 13 kata
- Split: 80:20 terstratifikasi (seed 42), 880 latih dan 220 uji

## Berkas Output
- dataset_clean.csv (dataset bersih hasil Tahap 2)
- train.csv dan test.csv (hasil split Tahap 3)
- train_preprocessed.csv dan test_preprocessed.csv (hasil Tahap 4 dua jalur)
- dokumentasi_dataset.md (berkas ini)