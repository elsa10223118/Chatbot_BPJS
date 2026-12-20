# Deployment Streamlit

Aplikasi disiapkan untuk dijalankan lokal dan dihubungkan ke Streamlit Community Cloud dari repositori GitHub ini.

## Menjalankan lokal

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Menghubungkan ke Streamlit Community Cloud

1. Masuk ke Streamlit Community Cloud dengan akun yang memiliki akses ke repositori ini.
2. Pilih menu membuat aplikasi baru dari repositori GitHub yang sudah ada.
3. Pilih repositori `elsa10223118/Chatbot_BPJS`.
4. Pilih branch `main`.
5. Isi file utama dengan `app.py`.
6. Deploy aplikasinya.

Sesudah terhubung, perubahan yang di-push ke branch `main` akan memperbarui deployment secara otomatis.

## Secrets

API key dan nilai rahasia lain tidak ditulis di repositori. Nilai aslinya diisi lewat menu Secrets di Streamlit Community Cloud. Contoh formatnya ada di `.streamlit/secrets.toml.example`.

## Catatan model

Model TF-IDF dengan SVM relatif ringan untuk Streamlit Community Cloud. Model IndoBERT jauh lebih besar, jadi pemakaiannya untuk deployment perlu diuji dari sisi ukuran berkas, waktu muat, dan memori sebelum diputuskan.
