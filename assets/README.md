# Aset Sahabat BPJS

Aplikasi memuat aset dari folder `assets/` relatif terhadap `app.py`, lalu
menanamkannya ke HTML/CSS sebagai data URI base64. Berkas JPEG yang berlatar
hitam diproses menjadi latar transparan saat dimuat.

Aset yang digunakan:

- `logo.png` (header dan avatar asisten)
- `pendaftaran.png`, `iuran.png`, `status.png`, `pembayaran.png`, `layanan.png`,
  `ubah-data.png` (ikon tombol topik)
- `reset.png`, `kirim.png` (tombol reset dan kirim)
- `info.png` (ikon footer)
- `gelombang-header.png`, `gelombang-footer.png`, `plus.png` (dekorasi)

Catatan: berkas yang tersedia di folder ini bernama `*.png.jpeg` (misalnya
`logo.png.jpeg`). Pencarian aset memeriksa `nama.png` lebih dulu, lalu variasi
`.png.jpeg`, `.jpg`, `.jpeg`, dan `.webp`. `referensi.png.jpeg` hanya acuan
desain dan `lampiran.png.jpeg` tidak ditampilkan karena belum ada fitur unggah.
