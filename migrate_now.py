import pymysql

DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '',  # <-- ganti password DB kamu jika ada
    'database': 'petik2_jombang',
    'charset': 'utf8mb4'
}

migrations = [
    # Pendaftaran
    ('pendaftaran', 'tahap_seleksi',   'ALTER TABLE pendaftaran ADD COLUMN tahap_seleksi INT DEFAULT 1 AFTER catatan_admin'),
    ('pendaftaran', 'catatan_admin',   'ALTER TABLE pendaftaran ADD COLUMN catatan_admin TEXT AFTER status_pendaftaran'),
    ('pendaftaran', 'email',           'ALTER TABLE pendaftaran ADD COLUMN email VARCHAR(150) AFTER no_hp'),
    # Struktur organisasi
    ('struktur_organisasi', 'deskripsi',  'ALTER TABLE struktur_organisasi ADD COLUMN deskripsi TEXT AFTER bidang'),
    ('struktur_organisasi', 'email',      'ALTER TABLE struktur_organisasi ADD COLUMN email VARCHAR(150) AFTER deskripsi'),
    ('struktur_organisasi', 'no_hp',      'ALTER TABLE struktur_organisasi ADD COLUMN no_hp VARCHAR(30) AFTER email'),
    ('struktur_organisasi', 'is_active',  'ALTER TABLE struktur_organisasi ADD COLUMN is_active TINYINT(1) DEFAULT 1 AFTER urutan'),
    ('struktur_organisasi', 'created_at', 'ALTER TABLE struktur_organisasi ADD COLUMN created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP'),
    # Alumni
    ('alumni', 'foto',       'ALTER TABLE alumni ADD COLUMN foto VARCHAR(255) AFTER testimoni'),
    ('alumni', 'linkedin',   'ALTER TABLE alumni ADD COLUMN linkedin VARCHAR(255) AFTER foto'),
    ('alumni', 'created_at', 'ALTER TABLE alumni ADD COLUMN created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP'),
    # Berita
    ('berita', 'foto_sampul','ALTER TABLE berita ADD COLUMN foto_sampul VARCHAR(255) AFTER penulis'),
    ('berita', 'views',      'ALTER TABLE berita ADD COLUMN views INT DEFAULT 0 AFTER foto_sampul'),
]

try:
    conn = pymysql.connect(**DB_CONFIG)
    print(f"✅ Terhubung ke database '{DB_CONFIG['database']}'")
    with conn.cursor() as cur:
        for tabel, kolom, sql in migrations:
            try:
                cur.execute(f"SELECT COUNT(*) FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=%s AND TABLE_NAME=%s AND COLUMN_NAME=%s",
                    (DB_CONFIG['database'], tabel, kolom))
                exists = cur.fetchone()[0]
                if exists:
                    print(f"  ⏭  {tabel}.{kolom} sudah ada, skip")
                else:
                    cur.execute(sql)
                    print(f"  ✅ {tabel}.{kolom} → ditambahkan!")
            except Exception as e:
                print(f"  ⚠️  {tabel}.{kolom} → {e}")
    conn.commit()
    conn.close()
    print("\n🎉 Migration selesai! Restart Flask sekarang.")
except Exception as e:
    print(f"\n❌ Gagal konek DB: {e}")
    print("   Cek password di DB_CONFIG di atas!")