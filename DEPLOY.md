# 🚀 Panduan Deploy PeTIK II Jombang — Siap Lomba!

## Opsi Deploy (Gratis & Cepat)

---

## 🥇 OPSI 1: Railway.app (PALING DIREKOMENDASIKAN)

Railway mendukung Flask + MySQL secara native, gratis $5 kredit/bulan.

### Langkah-langkah:

**1. Siapkan file tambahan di root project:**

Buat file `Procfile`:
```
web: python app.py
```

Buat file `runtime.txt`:
```
python-3.11.0
```

Edit `app.py` — ubah bagian `app.run` di bawah jadi:
```python
if __name__ == '__main__':
    init_db()
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
```

**2. Push ke GitHub:**
```bash
git init
git add .
git commit -m "PeTIK II Jombang v2.0 — siap deploy"
git remote add origin https://github.com/USERNAME/petik2-jombang.git
git push -u origin main
```

**3. Deploy di Railway:**
- Buka https://railway.app → Login dengan GitHub
- Klik "New Project" → "Deploy from GitHub repo"
- Pilih repo `petik2-jombang`
- Klik "Add Service" → "Database" → pilih MySQL
- Masuk ke tab "Variables", tambahkan:
  ```
  DB_HOST = containers.railway.internal
  DB_USER = root
  DB_PASSWORD = (copy dari MySQL service)
  DB_NAME = petik2_jombang
  SECRET_KEY = petik2jombang_lomba_2025_super_secret
  ```
- Railway otomatis build & deploy! URL tersedia di tab "Settings"

✅ **Hasil: URL seperti `https://petik2-jombang.up.railway.app`**

---

## 🥈 OPSI 2: Render.com

**1. Buat `render.yaml` di root project:**
```yaml
services:
  - type: web
    name: petik2-jombang
    env: python
    buildCommand: pip install -r requirements.txt
    startCommand: python app.py
    envVars:
      - key: DB_HOST
        value: (dari database service)
      - key: DB_USER
        value: root
      - key: DB_PASSWORD
        value: (dari database service)
      - key: DB_NAME
        value: petik2_jombang
      - key: SECRET_KEY
        generateValue: true
  - type: pserv
    name: petik2-db
    env: docker
    dockerfilePath: ./Dockerfile.db
    plan: free
```

**2. Deploy:**
- Buka https://render.com → Login GitHub
- "New Web Service" → Connect repo
- Environment: Python 3, tambahkan env vars di atas
- Klik Deploy!

---

## 🥉 OPSI 3: VPS (DigitalOcean / Hostinger)

Cocok jika sudah punya VPS. Paling stabil untuk lomba.

```bash
# Di VPS (Ubuntu 22.04)
sudo apt update && sudo apt install python3-pip mysql-server nginx -y

# Setup MySQL
sudo mysql -u root -e "CREATE DATABASE petik2_jombang CHARACTER SET utf8mb4;"
sudo mysql -u root -e "ALTER USER 'root'@'localhost' IDENTIFIED WITH mysql_native_password BY 'password123';"

# Clone & setup project
git clone https://github.com/USERNAME/petik2-jombang.git /var/www/petik2
cd /var/www/petik2
pip3 install -r requirements.txt gunicorn

# Environment variables
export DB_HOST=localhost
export DB_USER=root
export DB_PASSWORD=password123
export DB_NAME=petik2_jombang
export SECRET_KEY=your_super_secret_key

# Run dengan Gunicorn (production)
gunicorn -w 4 -b 127.0.0.1:5000 app:app --daemon

# Setup Nginx reverse proxy
sudo nano /etc/nginx/sites-available/petik2
```

Isi konfigurasi Nginx:
```nginx
server {
    listen 80;
    server_name petik2jombang.com www.petik2jombang.com;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }

    location /static/ {
        alias /var/www/petik2/static/;
        expires 30d;
        add_header Cache-Control "public, immutable";
    }
}
```

```bash
sudo ln -s /etc/nginx/sites-available/petik2 /etc/nginx/sites-enabled/
sudo nginx -t && sudo systemctl reload nginx

# SSL gratis dengan Certbot
sudo apt install certbot python3-certbot-nginx -y
sudo certbot --nginx -d petik2jombang.com
```

---

## 📋 Checklist Sebelum Lomba

### Technical
- [ ] Website bisa diakses dari URL publik
- [ ] HTTPS aktif (SSL certificate)
- [ ] Database terisi data awal (seed data)
- [ ] Login admin berfungsi (admin/admin123)
- [ ] Semua halaman tidak ada error 500
- [ ] Test di mobile (Chrome DevTools → Mobile view)
- [ ] Test semua form (pendaftaran, kontak, cek status)
- [ ] Export PDF berfungsi
- [ ] Dark mode berfungsi
- [ ] Animasi smooth di semua browser

### Konten
- [ ] Foto tim dan pengurus diupload
- [ ] Berita terbaru diisi (min 5 artikel)
- [ ] Galeri diisi dengan foto kegiatan
- [ ] Alumni data dilengkapi
- [ ] FAQ terisi lengkap
- [ ] Kontak dan alamat benar

### Presentasi
- [ ] Video demo 2-3 menit direkam
- [ ] Slide presentasi (10-15 slide)
- [ ] ERD database disiapkan
- [ ] Flowchart sistem pendaftaran
- [ ] Screenshot semua halaman

---

## 🎯 URL Penting Setelah Deploy

| Halaman | URL |
|---------|-----|
| Beranda | `https://[DOMAIN]/` |
| Pendaftaran | `https://[DOMAIN]/pendaftaran` |
| Cek Status | `https://[DOMAIN]/cek-status` |
| Peta Alumni | `https://[DOMAIN]/alumni/peta` |
| Search | `https://[DOMAIN]/search` |
| FAQ | `https://[DOMAIN]/faq` |
| Panel Admin | `https://[DOMAIN]/admin` |

---

## 🛡️ Keamanan Sebelum Presentasi

1. **Ganti password admin default** di `/admin/ganti-password`
2. Set `debug=False` di `app.run()`
3. Gunakan `SECRET_KEY` yang kuat (random 32 karakter)
4. Pastikan tidak ada error message yang terekspos

---

## 📞 Troubleshooting Umum

**Error: `ModuleNotFoundError: No module named 'pymysql'`**
```bash
pip install -r requirements.txt
```

**Error: Database connection refused**
- Pastikan `DB_HOST`, `DB_USER`, `DB_PASSWORD`, `DB_NAME` sudah benar di environment variables

**Error: 500 Internal Server Error**
- Cek log: `python app.py` dan lihat traceback
- Pastikan database sudah dibuat: `python -c "from db import init_db; init_db()"`

**Animasi tidak berjalan**
- Pastikan file `static/js/main.js` terload
- Cek browser console untuk error JavaScript

---

*Selamat berjuang di lomba! 🏆 PeTIK II Jombang — Cetak Santri IT Profesional & Berakhlak Mulia*
