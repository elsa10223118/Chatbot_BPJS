# Serah Terima Model

Dokumen ini adalah paket serah terima hasil pemodelan untuk anggota yang
mengurus interface dan deployment Streamlit. Isinya model yang sudah
dilatih beserta cara memakainya dengan benar, bukan hanya file modelnya.

## Isi paket

- `models/model_tfidf_svm.pkl` berisi pipeline TF-IDF dengan SVM yang
  sudah dilatih. Inilah model yang dipakai aplikasi Streamlit.
- `src/preprocessing.py` berisi `preprocess_klasik` yang sama persis
  dengan preprocessing pelatihan, termasuk pengecualian kata negasi
  tidak, bukan, belum, jangan, dan tak dari stopword removal.
- `src/predict.py` berisi `predict_intent` yang membungkus preprocessing,
  pemuatan model, prediksi intent, dan pengambilan jawaban.
- `data/intent_to_answer.json` berisi pemetaan 22 intent ke jawaban
  chatbot. Model hanya memprediksi intent, jawaban ditampilkan dari
  pemetaan ini.
- `requirements.txt` mematok scikit-learn 1.6.1, versi yang dipakai
  membuat file model di Google Colab.

## Kontrak input dan output

Input adalah satu string pertanyaan pengguna. Pertanyaan dibersihkan
dengan `preprocess_klasik`, model memprediksi intent, lalu jawaban
diambil dari `data/intent_to_answer.json`.

```python
from src.predict import predict_intent

intent, answer = predict_intent("Bagaimana cara cek status kepesertaan BPJS saya?")
# intent berisi nama intent terprediksi, misalnya "cek_status"
# answer berisi jawaban yang terpetakan untuk intent tersebut
```

Pertanyaan kosong atau yang hasil preprocessing-nya kosong mengembalikan
`(None, None)`, jadi interface perlu menampilkan pesan minta pertanyaan
diisi, bukan memanggil jawaban kosong.

Jangan memasukkan teks mentah langsung ke model tanpa
`preprocess_klasik`. Model dilatih memakai kolom `text_classical`, jadi
input yang tidak dibersihkan dengan cara yang sama akan menurunkan hasil
prediksi.

## Hasil evaluasi

Kedua model dievaluasi pada 220 data uji yang sama, yaitu 10 contoh per
intent dari 22 intent. Tuning hanya memakai data latih, dengan
cross-validation per kelompok skenario untuk TF-IDF dan SVM serta
validasi per kelompok skenario untuk IndoBERT.

| Model | Accuracy | Precision macro | Recall macro | F1 macro | Kesalahan | Ukuran |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| TF-IDF + SVM | 0,9545 | 0,9614 | 0,9545 | 0,9542 | 10 dari 220 | 0,08 MB |
| IndoBERT | 0,9545 | 0,9643 | 0,9545 | 0,9535 | 10 dari 220 | 474,77 MB |

Hasil kedua model praktis seri. TF-IDF dan SVM dipilih untuk deployment
karena jauh lebih kecil dan lebih cepat dengan performa yang setara.
IndoBERT diterbitkan sebagai model pembanding di
https://huggingface.co/sahruljamil/chatbot-bpjs-indobert.

Kesalahan kedua model terutama terjadi pada intent yang berdekatan,
misalnya pertanyaan iuran peserta PBI, faskes yang tercatat di
kepesertaan, dan prosedur rawat inap atau rujukan. Intent `cek_status`
adalah yang paling lemah, recall-nya 0,80 pada TF-IDF dan SVM.

## Perilaku fallback

Bila intent terprediksi adalah `out_of_scope`, tampilkan jawaban
penolakan dari pemetaan apa adanya dan arahkan pengguna ke kanal resmi
BPJS Kesehatan. Jangan memaksakan jawaban layanan BPJS untuk pertanyaan
di luar cakupan, dan jangan mengubah chatbot ini menjadi konsultasi
medis. Chatbot hanya memberi informasi administratif.

## Keterbatasan yang perlu ditulis jujur

Dataset terdiri dari 1.100 contoh berbasis 550 kelompok skenario dengan
dua variasi kalimat per skenario, dibagi per kelompok skenario menjadi
880 data latih dan 220 data uji. Angka evaluasi di atas adalah hasil uji
internal dari dataset tersebut, bukan bukti akurasi menghadapi pertanyaan
pengguna BPJS yang sebenarnya. Pertanyaan asli dapat mengandung typo,
singkatan, dan bentuk yang tidak tercakup dataset.

## Yang masih perlu dikerjakan di interface

- Arahkan path dataset di `app.py` ke dataset yang benar-benar ada di
  folder `data/`, karena path lama menunjuk file yang tidak ada sehingga
  aplikasi masih menganggap dataset belum ditambahkan.
- Sambungkan `predict_intent` ke alur chat dan uji pertanyaan sesuai
  dataset, parafrase, typo, input kosong, dan pertanyaan di luar
  cakupan.
- Deploy ke Streamlit Community Cloud dari branch `main` dengan main
  file `app.py`, lalu verifikasi link publiknya benar-benar menjawab.
