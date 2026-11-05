# CTIT IDB v2 - Portal Kuis & Bank Soal Interaktif

Aplikasi web portal latihan kuis dan bank soal interaktif berbasis web statis (HTML, CSS modern, Vanilla JavaScript) tanpa dependensi eksternal. Dirancang ringan, responsif untuk perangkat mobile maupun desktop, serta siap langsung di-deploy ke Vercel dan di-push ke GitHub.

---

## Ringkasan Bank Soal (Total: 531 Soal)

Bank soal diekstrak dan dikurasi dari seluruh materi dokumen (`.docx`) yang tersedia di workspace:

| Kategori Materi | Jumlah Soal | Dokumen Sumber |
| :--- | :---: | :--- |
| **Algoritma dan Pemrograman** | 143 Soal | `50_Soal_Algoritma...docx`, `algoritma 2.docx`, `Kuis_Algoritma...docx`, `SOAL DASAR ALGORITMA.docx` |
| **Arsitektur Komputer** | 55 Soal | `Arsitektur komputer.docx`, `Soal_Arsitektur_Komputer_SMA_SMK.docx` |
| **Artificial Intelligence (AI)** | 97 Soal | `AI 2.docx`, `SOAL DAN PEMBAHASAN KONSEP DASAR AI.docx`, `AI dan IT umum.docx` |
| **Basis Data** | 26 Soal | `Basis Data.docx` |
| **Jaringan Komputer Dasar** | 105 Soal | `JARINGAN DASAR 2.docx`, `JARINGAN KOMPUTER.docx`, `jaringan dasar.docx` |
| **Pengetahuan Umum IT** | 40 Soal | `AI dan IT umum.docx` (Bagian Dasar IT) |
| **Website Dasar (HTML/CSS/JS)** | 65 Soal | `Dasar Web 2.docx`, `dasar web.docx` |
| **Total Keseluruhan** | **531 Soal** | **14 File Dokumen** |

---

## Fitur Unggulan

- **3 Mode Pengerjaan**:
  - **Mode Latihan (*Practice*)**: Evaluasi instan saat memilih jawaban disertai kunci jawaban dan pembahasan resmi.
  - **Mode Ujian (*Exam*)**: Simulasi tes tanpa spoiler jawaban, dilengkapi timer/stopwatch dan rekap skor akhir serta analisis grafik per kategori materi.
  - **Mode Kartu / Esai (*Flashcard*)**: Fitur balik kartu dan evaluasi mandiri (*Paham / Perlu Diulang*) untuk soal konsep dan tanya-jawab.
- **100% Mobile Friendly**:
  - *Fixed Bottom Navigation Bar* di layar HP untuk navigasi cepat satu tangan (*Prev*, *Next*, dan *Sheet Nomor Soal*).
  - *Off-Canvas Slide Drawer* untuk menu filter dan navigasi nomor agar tidak menutupi kartu soal.
  - *Touch target* minimal 46px bebas delay tap.
- **Desain Bersih & Bebas Emoji**:
  - Menggunakan vektor SVG kustom yang tajam di semua resolusi layar (resolusi retina / 4K).
- **Filter & Pencarian Instan**:
  - Filter kategori materi, file asal, serta pencarian langsung (*live search*) berdasarkan kata kunci teks soal.
- **Auto-Save (*LocalStorage*)**:
  - Progres pengerjaan, tanda ragu-ragu (*bookmark*), dan opsi tema tersimpan otomatis di browser lokal.
- **Pintasan Keyboard**:
  - `A` - `E`: Memilih opsi jawaban
  - `Panah Kanan` / `Panah Kiri`: Soal selanjutnya / sebelumnya
  - `F`: Menandai soal ragu-ragu (*Flag*)
  - `Spasi`: Membuka kunci jawaban esai

---

## Struktur Direktori

```text
.
├── index.html                 # Halaman utama aplikasi kuis interaktif
├── quiz_data.js               # Dataset soal (Window global untuk file:// & CORS-free)
├── questions.json             # Dataset soal format JSON standar
├── build_dataset.py           # Script Python ekstraksi dan parser bank soal docx
├── vercel.json                # Konfigurasi routing, cache, dan security headers Vercel
├── .gitignore                 # Daftar file/folder yang diabaikan Git
└── README.md                  # Dokumentasi proyek
```

---

## Panduan Deploy ke Vercel

Aplikasi ini bersifat murni statis (*Zero Build Configuration*), sehingga proses deploy ke Vercel sangat cepat dan mudah.

### Cara 1: Deploy Otomatis via GitHub (Direkomendasikan)

1. Push repository ini ke GitHub kamu:
   ```bash
   git add .
   git commit -m "feat: initial commit quiz portal"
   git remote add origin https://github.com/<username-kamu>/<nama-repo>.git
   git branch -M main
   git push -u origin main
   ```
2. Buka [Vercel Dashboard](https://vercel.com/dashboard) dan klik **Add New...** > **Project**.
3. Pilih repository GitHub yang baru saja kamu buat.
4. Pada bagian **Framework Preset**, biarkan sebagai **Other** (Vercel otomatis mendeteksi `index.html` dan file konfigurasi `vercel.json`).
5. Klik tombol **Deploy**. Aplikasi kuis kamu langsung aktif dengan domain gratis Vercel (`https://nama-project.vercel.app`).

### Cara 2: Deploy Cepat via Vercel CLI

Jika sudah menginstal Vercel CLI di komputer:
```bash
npm i -g vercel
vercel
```
Ikuti instruksi di terminal (tekan Enter untuk pilihan default). Untuk deploy ke production:
```bash
vercel --prod
```

---

## Menjalankan Secara Lokal

Kamu tidak wajib menginstal server lokal:
- Cukup klik dua kali (*double click*) file `index.html` di komputer kamu untuk langsung membukanya di browser.

Jika ingin menjalankan menggunakan HTTP server lokal:
```bash
# Menggunakan Python
python -m http.server 3000

# Atau menggunakan Node.js (npx serve)
npx serve .
```
Buka browser di `http://localhost:3000`.

---

## Lisensi & Hak Cipta
Materi soal dan modul disusun untuk keperluan latihan dan pengayaan materi CTIT IDB.

