# 🎓 Website PeTIK II Jombang
**Pesantren Teknologi Informasi & Komunikasi II Jombang**  
Naungan: Yayasan Baitul Maal PLN (YBM PLN)

---

## 📁 Struktur File

```
petik2_jombang/
├── app.py                    ← Aplikasi Flask utama (routing & logika)
├── db.py                     ← Konfigurasi & inisialisasi database MySQL
├── requirements.txt          ← Daftar dependensi Python
├── static/
│   ├── css/style.css         ← Stylesheet utama (warna & animasi)
│   └── js/main.js            ← JavaScript utama
└── templates/
    ├── base.html             ← Template dasar (navbar, footer)
    ├── index.html            ← Beranda
    ├── tentang.html          ← Tentang Kami
    ├── program.html          ← Daftar Program
    ├── program_detail.html   ← Detail Program
    ├── kegiatan.html         ← Kegiatan
    ├── alumni.html           ← Alumni & Karir
    ├── pendaftaran.html      ← Form Pendaftaran
    ├── berita.html           ← Daftar Berita
    ├── berita_detail.html    ← Detail Berita
    ├── galeri.html           ← Galeri
    ├── kontak.html           ← Kontak
    └── admin/
        ├── base_admin.html   ← Template dasar admin
        ├── login.html        ← Halaman login admin
        ├── dashboard.html    ← Dashboard admin
        ├── pendaftaran.html  ← Manajemen pendaftaran
        ├── alumni.html       ← Manajemen alumni
        ├── berita.html       ← Daftar berita
        ├── berita_form.html  ← Form tambah/edit berita
        ├── galeri.html       ← Manajemen galeri
        ├── statistik.html    ← Pengaturan statistik
        ├── pesan.html        ← Pesan kontak
        └── ganti_password.html
```

---

## ⚙️ Cara Instalasi & Menjalankan

### 1. Prasyarat
- Python 3.9+
- MySQL Server (XAMPP / WAMP / MariaDB)
- pip

### 2. Install Dependensi
```bash
pip install -r requirements.txt
```

### 3. Konfigurasi Database
Edit bagian `DB_CONFIG` di file `db.py` sesuaikan dengan pengaturan MySQL Anda:
```python
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '',          # ← isi password MySQL Anda
    'database': 'petik2_jombang',
}
```
Atau gunakan environment variable:
```bash
set DB_HOST=localhost
set DB_USER=root
set DB_PASSWORD=password_anda
set DB_NAME=petik2_jombang
```

### 4. Jalankan Aplikasi
```bash
python app.py
```
Database akan **otomatis dibuat** beserta tabel dan data awal saat pertama kali dijalankan.

### 5. Akses Website
- **Website Publik:** http://localhost:5000
- **Panel Admin:**   http://localhost:5000/admin

---

## 🔐 Login Admin Default
| Username | Password |
|----------|----------|
| `admin`  | `admin123` |

> ⚠️ **Segera ganti password** setelah login pertama melalui menu **Ganti Password**!

---

## 🌐 Halaman Website Publik
| URL | Keterangan |
|-----|------------|
| `/` | Beranda |
| `/tentang` | Tentang Kami, Sejarah, Visi Misi, Struktur |
| `/program` | Daftar Program Pendidikan |
| `/program/<kode>` | Detail Program (TJK, SYSAD, WEBDEV, SOFT) |
| `/kegiatan` | Kegiatan Akademik & Non-Akademik |
| `/alumni` | Data Alumni & Mitra Industri |
| `/pendaftaran` | Form Pendaftaran Santri |
| `/berita` | Berita & Artikel |
| `/galeri` | Galeri Foto & Video |
| `/kontak` | Kontak & Peta Lokasi |

## 🛠️ Panel Admin
| URL | Keterangan |
|-----|------------|
| `/admin/login` | Login Admin |
| `/admin/dashboard` | Dashboard |
| `/admin/pendaftaran` | Kelola Pendaftaran |
| `/admin/alumni` | Kelola Alumni |
| `/admin/berita` | Kelola Berita |
| `/admin/galeri` | Kelola Galeri |
| `/admin/statistik` | Update Statistik |
| `/admin/pesan` | Baca Pesan Kontak |
| `/admin/ganti-password` | Ganti Password |

---

## 🎨 Tampilan & Desain
- **Warna Utama:** Hijau (Islamic + PLN) + Biru (Teknologi)
- **Warna Aksen:** Emas/Kuning (YBM PLN)
- **Font:** Poppins (Google Fonts)
- **Framework CSS:** Bootstrap 5.3 + Custom CSS
- **Icons:** Bootstrap Icons

## ✨ Fitur Animasi
- Page loader saat pertama buka
- Scroll reveal animation (muncul saat scroll)
- Counter animation (angka statistik)
- Hover effects pada kartu
- Typing effect di hero section
- Floating shapes animasi
- Smooth transition & color gradient

---

## 📞 Kontak Lembaga
- **Alamat:** Jl. KH. Bisri Syansuri, Plosogeneng, Jombang, Jawa Timur
- **Email:** info@petik2jombang.sch.id
- **WhatsApp:** +62 812-3456-7890
- **Naungan:** Yayasan Baitul Maal PLN (YBM PLN)
