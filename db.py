import pymysql
import os

DB_CONFIG = {
    'host': os.environ.get('DB_HOST', 'localhost'),
    'user': os.environ.get('DB_USER', 'root'),
    'password': os.environ.get('DB_PASSWORD', ''),
    'database': os.environ.get('DB_NAME', 'petik2_jombang'),
    'charset': 'utf8mb4',
    'cursorclass': pymysql.cursors.DictCursor
}

def get_connection():
    return pymysql.connect(**DB_CONFIG)

def init_db():
    conn_no_db = pymysql.connect(
        host=DB_CONFIG['host'], user=DB_CONFIG['user'],
        password=DB_CONFIG['password'], charset=DB_CONFIG['charset'],
        cursorclass=DB_CONFIG['cursorclass']
    )
    try:
        with conn_no_db.cursor() as cur:
            cur.execute(f"CREATE DATABASE IF NOT EXISTS `{DB_CONFIG['database']}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
        conn_no_db.commit()
    finally:
        conn_no_db.close()

    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("""CREATE TABLE IF NOT EXISTS admin_users (
                id INT AUTO_INCREMENT PRIMARY KEY, username VARCHAR(100) NOT NULL UNIQUE,
                password VARCHAR(255) NOT NULL, nama_lengkap VARCHAR(200),
                role ENUM('superadmin','admin') DEFAULT 'admin',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP) ENGINE=InnoDB""")

            cur.execute("""CREATE TABLE IF NOT EXISTS program (
                id INT AUTO_INCREMENT PRIMARY KEY, kode VARCHAR(20) UNIQUE,
                nama VARCHAR(200) NOT NULL, deskripsi TEXT, durasi VARCHAR(100),
                icon VARCHAR(100), warna VARCHAR(50), kurikulum TEXT,
                prospek_kerja TEXT, is_active TINYINT(1) DEFAULT 1,
                urutan INT DEFAULT 0) ENGINE=InnoDB""")

            cur.execute("""CREATE TABLE IF NOT EXISTS pendaftaran (
                id INT AUTO_INCREMENT PRIMARY KEY, no_daftar VARCHAR(30) UNIQUE,
                nama_lengkap VARCHAR(200) NOT NULL, tempat_lahir VARCHAR(100),
                tanggal_lahir DATE, jenis_kelamin ENUM('L','P') DEFAULT 'L',
                alamat TEXT, kota VARCHAR(100), provinsi VARCHAR(100),
                no_hp VARCHAR(20), email VARCHAR(150), nama_orang_tua VARCHAR(200),
                pekerjaan_orang_tua VARCHAR(100), penghasilan_orang_tua VARCHAR(100),
                pendidikan_terakhir VARCHAR(100), asal_sekolah VARCHAR(200),
                program_dipilih INT, gelombang VARCHAR(50), motivasi TEXT,
                status ENUM('pending','diterima','ditolak','proses') DEFAULT 'pending',
                catatan_admin TEXT, tahap_seleksi INT DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                FOREIGN KEY (program_dipilih) REFERENCES program(id) ON DELETE SET NULL) ENGINE=InnoDB""")

            cur.execute("""CREATE TABLE IF NOT EXISTS alumni (
                id INT AUTO_INCREMENT PRIMARY KEY, nama VARCHAR(200) NOT NULL,
                angkatan VARCHAR(20), program_id INT, perusahaan VARCHAR(200),
                jabatan VARCHAR(150), kota_kerja VARCHAR(100), provinsi_kerja VARCHAR(100),
                status_kerja ENUM('bekerja','wirausaha','kuliah','lainnya') DEFAULT 'bekerja',
                testimoni TEXT, foto VARCHAR(255), tahun_lulus INT,
                is_featured TINYINT(1) DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (program_id) REFERENCES program(id) ON DELETE SET NULL) ENGINE=InnoDB""")

            cur.execute("""CREATE TABLE IF NOT EXISTS berita (
                id INT AUTO_INCREMENT PRIMARY KEY, judul VARCHAR(300) NOT NULL,
                slug VARCHAR(320) UNIQUE, isi TEXT, ringkasan TEXT,
                thumbnail VARCHAR(255),
                kategori ENUM('kegiatan','kunjungan','event','wisuda','donatur','lainnya') DEFAULT 'kegiatan',
                penulis VARCHAR(150), is_published TINYINT(1) DEFAULT 1,
                views INT DEFAULT 0, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP) ENGINE=InnoDB""")

            cur.execute("""CREATE TABLE IF NOT EXISTS galeri (
                id INT AUTO_INCREMENT PRIMARY KEY, judul VARCHAR(200),
                deskripsi TEXT, file_path VARCHAR(255),
                tipe ENUM('foto','video') DEFAULT 'foto',
                kategori ENUM('akademik','asrama','praktikum','event','kunjungan','wisuda') DEFAULT 'akademik',
                is_featured TINYINT(1) DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP) ENGINE=InnoDB""")

            cur.execute("""CREATE TABLE IF NOT EXISTS struktur_organisasi (
                id INT AUTO_INCREMENT PRIMARY KEY,
                nama VARCHAR(200) NOT NULL,
                jabatan VARCHAR(200) NOT NULL,
                bidang VARCHAR(100),
                deskripsi TEXT,
                email VARCHAR(150),
                no_hp VARCHAR(30),
                foto VARCHAR(255),
                level INT DEFAULT 1,
                parent_id INT,
                urutan INT DEFAULT 0,
                is_active TINYINT(1) DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP) ENGINE=InnoDB""")

            cur.execute("""CREATE TABLE IF NOT EXISTS statistik (
                id INT AUTO_INCREMENT PRIMARY KEY, kunci VARCHAR(100) UNIQUE,
                nilai VARCHAR(200), label VARCHAR(200), icon VARCHAR(100)) ENGINE=InnoDB""")

            cur.execute("""CREATE TABLE IF NOT EXISTS mitra (
                id INT AUTO_INCREMENT PRIMARY KEY, nama VARCHAR(200) NOT NULL,
                kategori ENUM('ISP','perusahaan_it','sekolah','startup','lainnya') DEFAULT 'perusahaan_it',
                logo VARCHAR(255), website VARCHAR(255), kota VARCHAR(100),
                is_active TINYINT(1) DEFAULT 1) ENGINE=InnoDB""")

            cur.execute("""CREATE TABLE IF NOT EXISTS gelombang (
                id INT AUTO_INCREMENT PRIMARY KEY, nama VARCHAR(100),
                tahun INT, tgl_buka DATE, tgl_tutup DATE,
                kuota INT DEFAULT 30, is_active TINYINT(1) DEFAULT 1,
                keterangan TEXT) ENGINE=InnoDB""")

            cur.execute("""CREATE TABLE IF NOT EXISTS pesan_kontak (
                id INT AUTO_INCREMENT PRIMARY KEY, nama VARCHAR(200),
                email VARCHAR(150), subjek VARCHAR(300), pesan TEXT,
                is_read TINYINT(1) DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP) ENGINE=InnoDB""")

            # NEW: Visitor analytics table
            cur.execute("""CREATE TABLE IF NOT EXISTS site_settings (
                id INT AUTO_INCREMENT PRIMARY KEY,
                kunci VARCHAR(100) UNIQUE NOT NULL,
                nilai TEXT,
                tipe ENUM('text','textarea','image','video','youtube','toggle') DEFAULT 'text',
                label VARCHAR(200),
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
            ) ENGINE=InnoDB""")

            # Seed default settings
            defaults = [
                ('hero_video_type', 'youtube', 'youtube', 'Tipe Video Hero (youtube/upload)'),
                ('hero_video_url', 'https://www.youtube.com/watch?v=dQw4w9WgXcQ', 'youtube', 'URL YouTube / Path File Video'),
                ('hero_video_autoplay', '1', 'toggle', 'Autoplay Video Hero'),
                ('hero_video_muted', '1', 'toggle', 'Video Hero Muted'),
                ('hero_overlay_opacity', '0.6', 'text', 'Opacity Overlay Hero (0.0-1.0)'),
            ]
            for k, v, t, lbl in defaults:
                cur.execute("INSERT IGNORE INTO site_settings (kunci, nilai, tipe, label) VALUES (%s,%s,%s,%s)", (k,v,t,lbl))

            cur.execute("""CREATE TABLE IF NOT EXISTS visitor_log (
                id INT AUTO_INCREMENT PRIMARY KEY,
                halaman VARCHAR(200), ip_address VARCHAR(50),
                user_agent VARCHAR(500), referrer VARCHAR(500),
                tanggal DATE, jam TINYINT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP) ENGINE=InnoDB""")

            # NEW: Timeline seleksi per pendaftar
            cur.execute("""CREATE TABLE IF NOT EXISTS timeline_seleksi (
                id INT AUTO_INCREMENT PRIMARY KEY,
                pendaftaran_id INT NOT NULL,
                tahap INT NOT NULL,
                nama_tahap VARCHAR(100),
                status ENUM('menunggu','proses','lulus','gagal') DEFAULT 'menunggu',
                catatan TEXT,
                tanggal TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (pendaftaran_id) REFERENCES pendaftaran(id) ON DELETE CASCADE) ENGINE=InnoDB""")

            # NEW: FAQ table
            cur.execute("""CREATE TABLE IF NOT EXISTS faq (
                id INT AUTO_INCREMENT PRIMARY KEY,
                pertanyaan TEXT NOT NULL, jawaban TEXT NOT NULL,
                kategori VARCHAR(100), urutan INT DEFAULT 0,
                is_active TINYINT(1) DEFAULT 1) ENGINE=InnoDB""")

            # NEW: Lowongan kerja alumni
            cur.execute("""CREATE TABLE IF NOT EXISTS lowongan (
                id INT AUTO_INCREMENT PRIMARY KEY,
                judul VARCHAR(300), perusahaan VARCHAR(200),
                lokasi VARCHAR(150), deskripsi TEXT,
                syarat TEXT, gaji_range VARCHAR(100),
                deadline DATE, kontak VARCHAR(200),
                is_active TINYINT(1) DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP) ENGINE=InnoDB""")

        conn.commit()
        _seed_data(conn)
        print("[DB] Semua tabel berhasil dibuat.")
    finally:
        conn.close()




def migrate_db():
    """Jalankan ALTER TABLE untuk kolom yang mungkin belum ada di DB lama."""
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            migrations = [
                # Format: (tabel, kolom, definisi)
                ('pendaftaran', 'tahap_seleksi',   'ALTER TABLE pendaftaran ADD COLUMN tahap_seleksi INT DEFAULT 1 AFTER catatan_admin'),
                ('pendaftaran', 'updated_at',       'ALTER TABLE pendaftaran ADD COLUMN updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP AFTER created_at'),
                ('pendaftaran', 'email',            'ALTER TABLE pendaftaran ADD COLUMN email VARCHAR(120) AFTER no_hp'),
                # Kolom baru struktur_organisasi
                ('struktur_organisasi', 'deskripsi',  'ALTER TABLE struktur_organisasi ADD COLUMN deskripsi TEXT AFTER bidang'),
                ('struktur_organisasi', 'email',       'ALTER TABLE struktur_organisasi ADD COLUMN email VARCHAR(150) AFTER deskripsi'),
                ('struktur_organisasi', 'no_hp',       'ALTER TABLE struktur_organisasi ADD COLUMN no_hp VARCHAR(30) AFTER email'),
                ('struktur_organisasi', 'is_active',   'ALTER TABLE struktur_organisasi ADD COLUMN is_active TINYINT(1) DEFAULT 1 AFTER urutan'),
                ('struktur_organisasi', 'created_at',  'ALTER TABLE struktur_organisasi ADD COLUMN created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP'),
                ('site_settings','id',              None),
            ]
            for tabel, kolom, sql in migrations:
                if sql is None:
                    continue
                try:
                    # Cek apakah kolom sudah ada
                    cur.execute(
                        "SELECT COUNT(*) FROM information_schema.COLUMNS "
                        "WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME=%s AND COLUMN_NAME=%s",
                        (tabel, kolom)
                    )
                    exists = cur.fetchone()[0]
                    if not exists:
                        cur.execute(sql)
                        print(f"[MIGRATE] Ditambahkan: {tabel}.{kolom}")
                    else:
                        pass  # sudah ada, skip
                except Exception as e:
                    print(f"[MIGRATE] Warning {tabel}.{kolom}: {e}")
        conn.commit()
        print("[MIGRATE] Selesai.")
    finally:
        conn.close()

def _seed_data(conn):
    with conn.cursor() as cur:
        # Admin
        cur.execute("SELECT id FROM admin_users WHERE username='admin'")
        if not cur.fetchone():
            import hashlib
            pw = hashlib.sha256('admin123'.encode()).hexdigest()
            cur.execute("INSERT INTO admin_users (username,password,nama_lengkap,role) VALUES ('admin',%s,'Administrator PeTIK II','superadmin')", (pw,))

        # Program
        programs = [
            ('TJK','Teknik Jaringan Komputer','Program intensif jaringan komputer dari dasar hingga profesional. Mencakup instalasi LAN/WAN, konfigurasi Mikrotik, routing & switching, fiber optik, dan troubleshooting jaringan.','6-12 Bulan','bi-hdd-network','green','Instalasi LAN & WAN|Konfigurasi Mikrotik|Routing & Switching|Manajemen Bandwidth|Fiber Optik Dasar|Troubleshooting Jaringan|VLAN & VPN|Network Security Dasar','Teknisi Jaringan ISP|Network Administrator|IT Support|Staff IT Sekolah/Kantor|Freelancer Jaringan'),
            ('SYSAD','System Administrator','Program pengelolaan server dan infrastruktur IT. Mempelajari Linux server, web server, database, virtualisasi, dan cloud dasar.','8-12 Bulan','bi-server','blue','Linux Server Administration|Web Server (Apache/Nginx)|Database Server|Virtualisasi|Cloud Dasar|Backup & Recovery|Shell Scripting|Monitoring Server','System Administrator|DevOps Junior|Server Engineer|IT Infrastructure Staff|Cloud Engineer Junior'),
            ('WEBDEV','Web Development','Program pengembangan aplikasi web modern dari HTML/CSS/JavaScript hingga framework PHP dan database.','6-10 Bulan','bi-code-slash','orange','HTML5 & CSS3|JavaScript & jQuery|PHP & Framework|Database MySQL|Pembuatan Aplikasi Web|Responsive Design|REST API|Deployment & Hosting','Web Developer|Frontend Developer|Backend Developer PHP|Fullstack Developer Junior|Freelancer Web'),
            ('SOFT','Softskill & Kepesantrenan','Program pembinaan karakter, kepemimpinan, dan spiritual. Meliputi public speaking, leadership, tahfidz Al-Qur\'an.','Sepanjang Program','bi-stars','purple','Public Speaking|Leadership & Teamwork|CV & Personal Branding|Simulasi Wawancara|Etika Profesi|Tahfidz Al-Qur\'an|Kajian Kitab|Bahasa Arab & Inggris','Fondasi Karir Profesional|Kepemimpinan Organisasi|Wirausaha Mandiri'),
        ]
        for i, p in enumerate(programs):
            cur.execute("SELECT id FROM program WHERE kode=%s", (p[0],))
            if not cur.fetchone():
                cur.execute("INSERT INTO program (kode,nama,deskripsi,durasi,icon,warna,kurikulum,prospek_kerja,urutan) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)", (*p, i+1))

        # Statistik
        stats = [
            ('total_angkatan','12','Angkatan','bi-mortarboard'),
            ('total_alumni','320+','Total Alumni','bi-people'),
            ('penyaluran_kerja','89%','Penyaluran Kerja','bi-briefcase'),
            ('mitra_industri','45+','Mitra Industri','bi-building'),
            ('santri_aktif','60','Santri Aktif','bi-person-check'),
        ]
        for s in stats:
            cur.execute("SELECT id FROM statistik WHERE kunci=%s", (s[0],))
            if not cur.fetchone():
                cur.execute("INSERT INTO statistik (kunci,nilai,label,icon) VALUES (%s,%s,%s,%s)", s)

        # Alumni
        alumni_data = [
            ('Ahmad Fauzi Hamdani','Angkatan 5',1,'PT Telkom Indonesia','Network Engineer','Surabaya','Jawa Timur','bekerja','Alhamdulillah, ilmu di PeTIK II sangat berguna. Dari santri yang tidak tau jaringan sama sekali, sekarang saya bekerja sebagai Network Engineer di Telkom. Beasiswa penuh YBM PLN benar-benar mengubah hidup saya.',2021,1),
            ('Rizky Maulana Akbar','Angkatan 7',2,'PT Indosat Ooredoo','System Administrator','Jakarta','DKI Jakarta','bekerja','PeTIK bukan hanya mengajarkan IT, tapi juga membentuk karakter saya menjadi profesional. Kehidupan pesantren mengajarkan disiplin yang sangat berguna di dunia kerja perusahaan telekomunikasi nasional.',2022,1),
            ('Bagas Setiawan Putra','Angkatan 6',3,'Studio Kreatif Mandiri','Founder & Web Developer','Yogyakarta','DI Yogyakarta','wirausaha','Berkat pelatihan web development yang intensif dan gratis di PeTIK, saya berhasil membangun studio web sendiri dengan 12 klien tetap. Omzet sudah tembus 20 juta per bulan.',2022,1),
            ('Dimas Prasetyo','Angkatan 8',1,'ISP Fastnet Jombang','NOC Engineer','Jombang','Jawa Timur','bekerja','Dari tidak tau jaringan sama sekali, sekarang jadi NOC Engineer dan bisa menghidupi keluarga. Terima kasih PeTIK II dan YBM PLN yang sudah percaya kepada saya.',2023,1),
            ('Ferdi Harianto','Angkatan 9',2,'PT Biznet Networks','Junior SysAdmin','Bandung','Jawa Barat','bekerja','Kehidupan pesantren mengajarkan disiplin dan tanggung jawab yang luar biasa berharga di dunia kerja. Di Biznet saya dipercaya mengelola ratusan server production.',2023,1),
            ('Galang Nugroho Santoso','Angkatan 10',3,'PT Gojek Indonesia','Backend Engineer','Surabaya','Jawa Timur','bekerja','Tidak menyangka bisa masuk tech company sebesar Gojek. Modal dari PeTIK II: coding skill, karakter islami, dan jaringan alumni yang solid. Alhamdulillah.',2024,1),
            ('Hendra Wijaya','Angkatan 4',1,'PT First Media','Senior Network Engineer','Jakarta','DKI Jakarta','bekerja','Alumni angkatan 4, sekarang sudah senior. PeTIK membuka pintu karir yang tidak pernah saya bayangkan sebelumnya. Bangga jadi bagian dari keluarga besar PeTIK II Jombang.',2020,1),
            ('Ilham Ramadhan Firdaus','Angkatan 11',3,'Studio Digital Nusantara','UI/UX Designer & Founder','Malang','Jawa Timur','wirausaha','Tidak hanya belajar coding, saya juga mengembangkan skill desain. Sekarang punya studio digital dengan tim 5 orang. Pesantren IT terbaik yang pernah ada.',2024,1),
            ('Muhammad Taufiq Hidayat','Angkatan 9',1,'PT PLN (Persero)','IT Infrastructure Staff','Surabaya','Jawa Timur','bekerja','Bangga bisa balas budi ke PLN. Setelah dibiayai YBM PLN untuk belajar di PeTIK, sekarang bisa berkontribusi langsung di PT PLN. Sungguh rezeki yang tidak disangka-sangka.',2023,1),
            ('Reza Firmansyah','Angkatan 10',2,'Startup FinTech','Cloud Administrator','Jakarta','DKI Jakarta','bekerja','Dari keluarga kurang mampu di pelosok Jombang, kini bekerja di startup fintech Jakarta. Semua berkat keikhlasan para asatidz di PeTIK II dan dukungan beasiswa penuh.',2024,1),
            ('Surya Andika Pratama','Angkatan 8',3,'Freelancer International','Full Stack Developer','Surabaya','Jawa Timur','wirausaha','Klien saya dari Malaysia, Singapura, dan Australia. Bahasa Inggris dan coding skill dari PeTIK membuka pasar internasional. Penghasilan dollar dari rumah di Jombang.',2023,0),
            ('Wahyu Tri Nugroho','Angkatan 6',1,'CV Solusi Network Jatim','Direktur / Pendiri','Jombang','Jawa Timur','wirausaha','Setelah lulus PeTIK, saya bangun perusahaan IT sendiri dan kini memiliki 8 karyawan. Salah satunya alumni PeTIK II juga. Ekosistem alumni yang saling mendukung adalah kekuatan kami.',2022,1),
        ]
        cur.execute("SELECT COUNT(*) as c FROM alumni")
        if cur.fetchone()['c'] == 0:
            for a in alumni_data:
                cur.execute("INSERT INTO alumni (nama,angkatan,program_id,perusahaan,jabatan,kota_kerja,provinsi_kerja,status_kerja,testimoni,tahun_lulus,is_featured) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)", a)

        # Berita
        cur.execute("SELECT COUNT(*) as c FROM berita")
        if cur.fetchone()['c'] == 0:
            berita_data = [
                ('Wisuda Angkatan 11: 28 Santri Siap Terjun ke Dunia Kerja','wisuda-angkatan-11','Sebanyak 28 santri PeTIK II Jombang resmi diwisuda. Acara berlangsung khidmat dan dihadiri perwakilan YBM PLN, orang tua santri, dan perusahaan mitra.','Sebanyak 28 santri berhasil menyelesaikan program IT intensif berbasis pesantren.','wisuda','Admin PeTIK II'),
                ('Kunjungan Industri ke PT Telkom Regional Jawa Timur','kunjungan-industri-telkom','Santri berkesempatan melihat langsung infrastruktur jaringan skala enterprise PT Telkom. Kunjungan ini memberikan gambaran nyata tentang lingkungan kerja profesional.','Santri mendapat pengalaman berharga melihat infrastruktur jaringan enterprise secara langsung.','kunjungan','Admin PeTIK II'),
                ('PeTIK II Raih Juara 1 Kompetisi Jaringan Tingkat Jawa Timur','juara-kompetisi-jaringan','Tim santri berhasil meraih juara 1 dalam kompetisi networking tingkat Jawa Timur di Universitas Brawijaya Malang. Prestasi ini membuktikan kualitas pendidikan IT di PeTIK II.','Prestasi gemilang! Tim PeTIK II Jombang raih juara 1 kompetisi networking Jawa Timur.','event','Admin PeTIK II'),
                ('Bakti Sosial IT: Pasang Jaringan Gratis untuk 5 Masjid di Jombang','bakti-sosial-it-masjid','Santri melaksanakan bakti sosial pemasangan jaringan internet gratis untuk 5 masjid di Kabupaten Jombang. Mendapat apresiasi dari masyarakat dan pemerintah setempat.','Santri berbagi ilmu dengan memasang jaringan internet gratis untuk masjid di Jombang.','kegiatan','Admin PeTIK II'),
                ('YBM PLN Tambah Kuota Beasiswa PeTIK II Jombang 2025','ybm-pln-tambah-kuota','YBM PLN resmi mengumumkan penambahan kuota beasiswa untuk PeTIK II Jombang tahun 2025 menjadi 40 santri per angkatan. Keputusan ini menjadi kabar gembira bagi calon santri.','YBM PLN tambah kuota beasiswa PeTIK II Jombang jadi 40 santri per angkatan di 2025.','donatur','Admin PeTIK II'),
            ]
            for b in berita_data:
                isi_panjang = b[2] + ' ' + b[2] + ' Kegiatan ini mendapat sambutan positif dari semua pihak yang terlibat. Ke depannya, PeTIK II Jombang berkomitmen untuk terus meningkatkan kualitas program dan memperluas jaringan kerjasama demi menciptakan alumni yang kompeten dan berakhlak mulia. Kami mengundang calon santri yang memenuhi syarat untuk bergabung dan merasakan manfaat program beasiswa penuh ini.'
                cur.execute("INSERT INTO berita (judul,slug,isi,ringkasan,kategori,penulis) VALUES (%s,%s,%s,%s,%s,%s)", (b[0],b[1],isi_panjang,b[3],b[4],b[5]))

        # Gelombang
        cur.execute("SELECT COUNT(*) as c FROM gelombang")
        if cur.fetchone()['c'] == 0:
            cur.execute("INSERT INTO gelombang (nama,tahun,tgl_buka,tgl_tutup,kuota,is_active,keterangan) VALUES ('Gelombang 1',2025,'2025-01-06','2025-02-28',30,1,'Pendaftaran Gelombang 1 Tahun 2025. Program dimulai Maret 2025.')")

        # Mitra
        mitra_data = [('PT Telkom Indonesia','perusahaan_it','Surabaya',1),('PT Indosat Ooredoo','perusahaan_it','Jakarta',1),('PT Biznet Networks','ISP','Bandung',1),('PT First Media','ISP','Jakarta',1),('ISP Linknet Jombang','ISP','Jombang',1),('CV Sinergi Teknologi','startup','Surabaya',1),('PT Arfa Multi Solusindo','perusahaan_it','Surabaya',1),('SMK Negeri 1 Jombang','sekolah','Jombang',1)]
        cur.execute("SELECT COUNT(*) as c FROM mitra")
        if cur.fetchone()['c'] == 0:
            for m in mitra_data:
                cur.execute("INSERT INTO mitra (nama,kategori,kota,is_active) VALUES (%s,%s,%s,%s)", m)

        # FAQ
        cur.execute("SELECT COUNT(*) as c FROM faq")
        if cur.fetchone()['c'] == 0:
            faq_data = [
                ('Apakah pendaftaran benar-benar gratis?','Ya, 100% gratis! Semua biaya pendidikan, asrama, makan, dan perlengkapan belajar ditanggung penuh oleh Yayasan Baitul Maal PLN (YBM PLN).','pendaftaran',1),
                ('Apa saja syarat untuk mendaftar?','Syarat utama: Laki-laki muslim, usia 17-25 tahun, lulusan minimal SMP/MTs, dari keluarga kurang mampu, sehat jasmani rohani, dan bersedia mengikuti sistem boarding.','pendaftaran',2),
                ('Berapa lama program pendidikannya?','Tergantung program yang dipilih: Teknik Jaringan 6-12 bulan, System Admin 8-12 bulan, Web Development 6-10 bulan, dan Softskill berlangsung sepanjang program.','program',3),
                ('Apakah ada sertifikat setelah lulus?','Ya! Lulusan mendapatkan sertifikat kompetensi internal PeTIK, sertifikat kepesantrenan, dan persiapan untuk mengikuti sertifikasi industri nasional.','program',4),
                ('Bagaimana sistem boarding/asrama-nya?','Santri wajib tinggal di asrama dengan jadwal terstruktur dari subuh hingga malam. Fasilitas lengkap disediakan termasuk kamar, makan 3x sehari, dan akses laboratorium.','fasilitas',5),
                ('Apakah ada program penyaluran kerja?','Ya! PeTIK II memiliki jaringan 45+ perusahaan mitra dan tim khusus penyaluran kerja. Tingkat penyerapan alumni mencapai 89% dalam 6 bulan setelah lulus.','karir',6),
                ('Bagaimana cara cek status pendaftaran?','Setelah mendaftar, kamu akan mendapatkan Nomor Pendaftaran. Gunakan nomor tersebut di menu "Cek Status Pendaftaran" untuk melihat perkembangan seleksi secara real-time.','pendaftaran',7),
                ('Apakah perempuan bisa mendaftar?','Saat ini program hanya terbuka untuk santri laki-laki sesuai dengan sistem pesantren yang kami terapkan.','pendaftaran',8),
            ]
            for f in faq_data:
                cur.execute("INSERT INTO faq (pertanyaan,jawaban,kategori,urutan,is_active) VALUES (%s,%s,%s,%s,1)", f)

        # Lowongan
        cur.execute("SELECT COUNT(*) as c FROM lowongan")
        if cur.fetchone()['c'] == 0:
            cur.execute("""INSERT INTO lowongan (judul,perusahaan,lokasi,deskripsi,syarat,gaji_range,deadline,kontak,is_active)
                VALUES ('Network Engineer Junior','PT Telkom Regional Jatim','Surabaya, Jawa Timur',
                'Mencari Network Engineer junior untuk bergabung di tim infrastruktur jaringan regional.',
                'Alumni PeTIK|Menguasai Mikrotik|Pengalaman 0-2 tahun|Bersedia ditempatkan di Jatim',
                'Rp 4.000.000 - Rp 6.000.000','2025-06-30','hr.jatim@telkom.co.id',1)""")

        # Struktur Organisasi
        cur.execute("SELECT COUNT(*) as c FROM struktur_organisasi")
        if cur.fetchone()['c'] == 0:
            # (nama, jabatan, bidang, deskripsi, email, no_hp, foto, level, parent_id, urutan)
            so_data = [
                ('YBM PLN','Yayasan Baitul Maal PLN','Pembina',
                 'Yayasan Baitul Maal PLN adalah lembaga amil zakat nasional yang menaungi program PeTIK.',
                 'info@ybmpln.or.id','', None, 0, None, 1),
                ('Nama Direktur','Direktur Utama PeTIK Jombang','Pimpinan',
                 'Bertanggung jawab atas keseluruhan program dan pengembangan PeTIK II Jombang.',
                 '','', None, 1, 1, 2),
                ('Nama SDM','SDM & Keuangan PeTIK Jombang','SDM',
                 'Mengelola sumber daya manusia, keuangan, dan administrasi pesantren.',
                 '','', None, 2, 2, 3),
                ('Nama Kreator','Konten Kreator & Sosial Media','Media',
                 'Mengelola konten digital dan media sosial resmi PeTIK II Jombang.',
                 '','', None, 2, 2, 4),
                ('Nama Dosen PL','Dosen Perangkat Lunak','Akademik',
                 'Mengajar mata kuliah pemrograman, web development, dan software engineering.',
                 '','', None, 2, 2, 5),
                ('Nama Dosen DM','Dosen Digital Marketing','Akademik',
                 'Mengajar strategi pemasaran digital, SEO, dan social media marketing.',
                 '','', None, 2, 2, 6),
                ('Nama Pengasuh','Kepengasuhan PeTIK Jombang','Kepesantrenan',
                 'Bertanggung jawab atas pembinaan akhlak, kehidupan asrama, dan kegiatan keagamaan.',
                 '','', None, 2, 2, 7),
                ('Nama Kabid','Kabid Kurikulum PeTIK Jombang','Akademik',
                 'Merancang dan mengembangkan kurikulum program IT dan tahfidz pesantren.',
                 '','', None, 2, 2, 8),
            ]
            for s in so_data:
                cur.execute("""INSERT INTO struktur_organisasi
                    (nama,jabatan,bidang,deskripsi,email,no_hp,foto,level,parent_id,urutan)
                    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""", s)

    conn.commit()
    print("[DB] Data awal berhasil diisi.")