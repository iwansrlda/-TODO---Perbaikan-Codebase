from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify, make_response
from datetime import datetime, date
import hashlib, re, os, json, io

from db import get_connection, init_db, migrate_db

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'petik2jombang_secret_2025_ybmPLN_PREMIUM')

# ── HELPERS ───────────────────────────────────────────────────
def hash_password(pw): return hashlib.sha256(pw.encode()).hexdigest()
def slugify(t): return re.sub(r'\s+','-',re.sub(r'[^\w\s-]','',t.lower()))

def login_required(f):
    from functools import wraps
    @wraps(f)
    def dec(*a, **kw):
        if 'admin_id' not in session:
            flash('Silakan login terlebih dahulu.','warning')
            return redirect(url_for('admin_login'))
        return f(*a, **kw)
    return dec

def log_visitor(halaman):
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute("INSERT INTO visitor_log (halaman,ip_address,tanggal,jam) VALUES (%s,%s,%s,%s)",
                (halaman, request.remote_addr, date.today(), datetime.now().hour))
        conn.commit()
        conn.close()
    except Exception:
        pass  # Tidak crash jika DB mati

# Wrapper get_connection yang aman
def safe_get_connection():
    try:
        return get_connection()
    except Exception:
        return None


def get_site_settings():
    """Ambil semua site settings, return dict. Fallback jika DB gagal."""
    defaults = {
        'hero_video_type': 'youtube',
        'hero_video_url': '',
        'hero_video_autoplay': '1',
        'hero_video_muted': '1',
        'hero_overlay_opacity': '0.6',
    }
    try:
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT kunci, nilai FROM site_settings")
                rows = cur.fetchall()
                if rows:
                    defaults.update({r['kunci']: r['nilai'] for r in rows})
        finally:
            conn.close()
    except:
        pass
    return defaults


def extract_youtube_id(url):
    """Ekstrak YouTube video ID dari berbagai format URL."""
    import re
    if not url:
        return ''
    m = re.search(r'(?:v=|youtu\.be/|embed/|shorts/)([a-zA-Z0-9_-]{11})', url)
    return m.group(1) if m else ''

# ── CONTEXT PROCESSOR ─────────────────────────────────────────
@app.context_processor
def inject_globals():
    return { 'now': datetime.now(), 'current_year': datetime.now().year }

# ============================================================
# FRONT-END ROUTES
# ============================================================

@app.route('/')
def index():
    # Cek apakah first visit (pakai session Flask)
    if not session.get('seen_splash'):
        session['seen_splash'] = True
        return render_template('splash.html')
    return index_view()

@app.route('/beranda')
def beranda():
    return index_view()

def index_view():
    log_visitor('beranda')
    # Fallback data jika DB belum siap
    statistik = {
        'total_angkatan': {'kunci':'total_angkatan','nilai':'12','label':'Angkatan','icon':'bi-mortarboard'},
        'total_alumni':   {'kunci':'total_alumni','nilai':'320+','label':'Alumni','icon':'bi-people'},
        'penyaluran_kerja':{'kunci':'penyaluran_kerja','nilai':'89%','label':'Terserap Industri','icon':'bi-briefcase'},
        'mitra_industri': {'kunci':'mitra_industri','nilai':'45+','label':'Mitra Industri','icon':'bi-building'},
    }
    programs = []
    alumni_featured = []
    berita_terbaru = []
    gelombang_aktif = None
    faq_list = []
    galeri_slider = []

    try:
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM statistik ORDER BY id")
                rows = cur.fetchall()
                if rows: statistik = {s['kunci']: s for s in rows}
                cur.execute("SELECT * FROM program WHERE is_active=1 ORDER BY urutan")
                programs = cur.fetchall()
                cur.execute("SELECT a.*,p.nama as nama_program FROM alumni a LEFT JOIN program p ON a.program_id=p.id WHERE a.is_featured=1 ORDER BY a.id DESC LIMIT 6")
                alumni_featured = cur.fetchall()
                cur.execute("SELECT * FROM berita WHERE is_published=1 ORDER BY created_at DESC LIMIT 4")
                berita_terbaru = cur.fetchall()
                cur.execute("SELECT * FROM gelombang WHERE is_active=1 ORDER BY id DESC LIMIT 1")
                gelombang_aktif = cur.fetchone()
                cur.execute("SELECT * FROM faq WHERE is_active=1 ORDER BY urutan LIMIT 6")
                faq_list = cur.fetchall()
                cur.execute("SELECT * FROM galeri WHERE tipe='foto' AND is_featured=1 ORDER BY created_at DESC LIMIT 8")
                galeri_slider = cur.fetchall()
        finally:
            conn.close()
    except Exception:
        pass  # Tampilkan beranda dengan data fallback, tidak crash ke 404

    site_settings = get_site_settings()
    # Pre-proses YouTube ID di Python agar tidak bergantung Jinja2 string ops
    yt_id = extract_youtube_id(site_settings.get('hero_video_url',''))
    try:
        return render_template('index.html', statistik=statistik, programs=programs,
            alumni_featured=alumni_featured, berita_terbaru=berita_terbaru,
            gelombang_aktif=gelombang_aktif, faq_list=faq_list,
            galeri_slider=galeri_slider,
            site_settings=site_settings, yt_id=yt_id, active_page='beranda')
    except Exception as tmpl_err:
        import traceback
        traceback.print_exc()
        # Render ultra-simple fallback jika template gagal
        return f"""<!DOCTYPE html><html><head><meta charset="UTF-8">
        <title>PeTIK II Jombang</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
        </head><body class="p-5 text-center">
        <h2>PeTIK II Jombang</h2>
        <p>Website sedang dalam perbaikan. Coba lagi sebentar.</p>
        <a href="/beranda" class="btn btn-success">Refresh</a>
        <pre style="text-align:left;font-size:.7rem;color:red">{tmpl_err}</pre>
        </body></html>""", 200

@app.route('/tentang')
def tentang():
    log_visitor('tentang')
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM struktur_organisasi ORDER BY level, urutan")
            struktur = cur.fetchall()
    finally: conn.close()
    return render_template('tentang.html', struktur=struktur, active_page='tentang')

@app.route('/program')
def program():
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM program WHERE is_active=1 ORDER BY urutan")
            programs = cur.fetchall()
    finally: conn.close()
    return render_template('program.html', programs=programs, active_page='program')

@app.route('/program/<kode>')
def program_detail(kode):
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM program WHERE kode=%s AND is_active=1", (kode,))
            prog = cur.fetchone()
            if not prog: return redirect(url_for('program'))
            cur.execute("SELECT * FROM alumni WHERE program_id=%s AND is_featured=1 LIMIT 4", (prog['id'],))
            alumni = cur.fetchall()
    finally: conn.close()
    kurikulum = prog['kurikulum'].split('|') if prog['kurikulum'] else []
    prospek = prog['prospek_kerja'].split('|') if prog['prospek_kerja'] else []
    return render_template('program_detail.html', prog=prog, kurikulum=kurikulum,
                           prospek=prospek, alumni=alumni, active_page='program')

@app.route('/kegiatan')
def kegiatan():
    return render_template('kegiatan.html', active_page='kegiatan')

@app.route('/alumni')
def alumni():
    log_visitor('alumni')
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT a.*,p.nama as nama_program FROM alumni a LEFT JOIN program p ON a.program_id=p.id ORDER BY a.tahun_lulus DESC")
            alumni_list = cur.fetchall()
            cur.execute("SELECT * FROM mitra WHERE is_active=1 ORDER BY kategori, nama")
            mitra_list = cur.fetchall()
            cur.execute("SELECT status_kerja,COUNT(*) as jumlah FROM alumni GROUP BY status_kerja")
            stat_alumni = {r['status_kerja']: r['jumlah'] for r in cur.fetchall()}
            cur.execute("SELECT COUNT(*) as total FROM alumni")
            total_alumni = cur.fetchone()['total']
            cur.execute("SELECT * FROM lowongan WHERE is_active=1 ORDER BY created_at DESC LIMIT 4")
            lowongan_list = cur.fetchall()
    finally: conn.close()
    return render_template('alumni.html', alumni_list=alumni_list, mitra_list=mitra_list,
        stat_alumni=stat_alumni, total_alumni=total_alumni, lowongan_list=lowongan_list, active_page='alumni')

@app.route('/pendaftaran', methods=['GET','POST'])
def pendaftaran():
    log_visitor('pendaftaran')
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM program WHERE is_active=1 ORDER BY urutan")
            programs = cur.fetchall()
            cur.execute("SELECT * FROM gelombang WHERE is_active=1 ORDER BY id DESC")
            gelombang_list = cur.fetchall()
        if request.method == 'POST':
            f = request.form
            with conn.cursor() as cur:
                cur.execute("SELECT COUNT(*)+1 as n FROM pendaftaran")
                n = cur.fetchone()['n']
                no_daftar = f"PTK2-{datetime.now().year}-{n:04d}"
                cur.execute("""INSERT INTO pendaftaran
                    (no_daftar,nama_lengkap,tempat_lahir,tanggal_lahir,jenis_kelamin,
                     alamat,kota,provinsi,no_hp,email,nama_orang_tua,pekerjaan_orang_tua,
                     penghasilan_orang_tua,pendidikan_terakhir,asal_sekolah,
                     program_dipilih,gelombang,motivasi,status,tahap_seleksi)
                    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,'pending',1)""",
                    (no_daftar, f.get('nama_lengkap'), f.get('tempat_lahir'), f.get('tanggal_lahir'),
                     f.get('jenis_kelamin','L'), f.get('alamat'), f.get('kota'), f.get('provinsi'),
                     f.get('no_hp'), f.get('email'), f.get('nama_orang_tua'),
                     f.get('pekerjaan_orang_tua'), f.get('penghasilan_orang_tua'),
                     f.get('pendidikan_terakhir'), f.get('asal_sekolah'),
                     f.get('program_dipilih') or None, f.get('gelombang'), f.get('motivasi')))
                pid = cur.lastrowid
                # Buat timeline awal
                cur.execute("INSERT INTO timeline_seleksi (pendaftaran_id,tahap,nama_tahap,status) VALUES (%s,1,'Daftar Online','lulus')", (pid,))
            conn.commit()
            flash(f'Pendaftaran berhasil! Nomor Pendaftaran Anda: <strong>{no_daftar}</strong>. Simpan nomor ini untuk cek status seleksi.', 'success')
            return redirect(url_for('cek_status', no_daftar=no_daftar))
    finally: conn.close()
    return render_template('pendaftaran.html', programs=programs, gelombang_list=gelombang_list, active_page='pendaftaran')

@app.route('/cek-status', methods=['GET','POST'])
def cek_status():
    log_visitor('cek_status')
    no_daftar_default = request.args.get('no_daftar','')
    return render_template('cek_status.html', no_daftar_default=no_daftar_default, active_page='pendaftaran')

@app.route('/api/cek-status')
def api_cek_status():
    no_daftar = request.args.get('no_daftar','').strip()
    if not no_daftar:
        return jsonify({'error': 'Nomor pendaftaran diperlukan.'})
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("""SELECT p.*,pr.nama as nama_program FROM pendaftaran p
                LEFT JOIN program pr ON p.program_dipilih=pr.id WHERE p.no_daftar=%s""", (no_daftar,))
            data = cur.fetchone()
            if not data:
                return jsonify({'error': f'Nomor pendaftaran <strong>{no_daftar}</strong> tidak ditemukan. Pastikan nomor yang Anda masukkan benar.'})
            # Convert date to string
            if data.get('tanggal_lahir'):
                data['tanggal_lahir'] = str(data['tanggal_lahir'])
            if data.get('created_at'):
                data['created_at'] = str(data['created_at'])
            if data.get('updated_at'):
                data['updated_at'] = str(data['updated_at'])
    finally: conn.close()
    return jsonify(data)

@app.route('/berita')
def berita():
    conn = get_connection()
    try:
        kategori = request.args.get('kategori','')
        with conn.cursor() as cur:
            if kategori:
                cur.execute("SELECT * FROM berita WHERE is_published=1 AND kategori=%s ORDER BY created_at DESC", (kategori,))
            else:
                cur.execute("SELECT * FROM berita WHERE is_published=1 ORDER BY created_at DESC")
            berita_list = cur.fetchall()
    finally: conn.close()
    return render_template('berita.html', berita_list=berita_list, kategori_aktif=kategori, active_page='berita')

@app.route('/berita/<slug>')
def berita_detail(slug):
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM berita WHERE slug=%s AND is_published=1", (slug,))
            artikel = cur.fetchone()
            if not artikel: return redirect(url_for('berita'))
            cur.execute("UPDATE berita SET views=views+1 WHERE id=%s", (artikel['id'],))
            cur.execute("SELECT * FROM berita WHERE is_published=1 AND id!=%s ORDER BY created_at DESC LIMIT 3", (artikel['id'],))
            berita_lain = cur.fetchall()
        conn.commit()
    finally: conn.close()
    return render_template('berita_detail.html', artikel=artikel, berita_lain=berita_lain, active_page='berita')

@app.route('/galeri')
def galeri():
    conn = get_connection()
    try:
        kategori = request.args.get('kategori','')
        with conn.cursor() as cur:
            if kategori:
                cur.execute("SELECT * FROM galeri WHERE kategori=%s ORDER BY created_at DESC", (kategori,))
            else:
                cur.execute("SELECT * FROM galeri ORDER BY created_at DESC")
            galeri_list = cur.fetchall()
    finally: conn.close()
    return render_template('galeri.html', galeri_list=galeri_list, kategori_aktif=kategori, active_page='galeri')

@app.route('/kontak', methods=['GET','POST'])
def kontak():
    if request.method == 'POST':
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("INSERT INTO pesan_kontak (nama,email,subjek,pesan) VALUES (%s,%s,%s,%s)",
                    (request.form.get('nama'), request.form.get('email'),
                     request.form.get('subjek'), request.form.get('pesan')))
            conn.commit()
            flash('Pesan berhasil terkirim! Kami akan segera menghubungi Anda.','success')
        finally: conn.close()
        return redirect(url_for('kontak'))
    return render_template('kontak.html', active_page='kontak')

@app.route('/faq')
def faq():
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM faq WHERE is_active=1 ORDER BY urutan")
            faq_list = cur.fetchall()
    finally: conn.close()
    return render_template('faq.html', faq_list=faq_list, active_page='faq')

# ── PETA ALUMNI ───────────────────────────────────────────────
@app.route('/alumni/peta')
def peta_alumni():
    log_visitor('peta_alumni')
    alumni_map = []
    stat = {'total':0,'provinsi':0,'bekerja':0,'wirausaha':0}
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute("""SELECT a.*, p.nama as nama_program
                FROM alumni a LEFT JOIN program p ON a.program_id=p.id
                ORDER BY a.kota_kerja""")
            alumni_map = cur.fetchall()
            stat['total'] = len(alumni_map)
            stat['bekerja']   = sum(1 for a in alumni_map if a['status_kerja']=='bekerja')
            stat['wirausaha'] = sum(1 for a in alumni_map if a['status_kerja']=='wirausaha')
            # Hitung provinsi unik
            stat['provinsi']  = len(set(a['provinsi_kerja'] for a in alumni_map if a['provinsi_kerja']))
        conn.close()
    except: pass
    return render_template('peta_alumni.html', alumni_map=alumni_map, stat=stat, active_page='alumni')

@app.route('/api/alumni_map')
def api_alumni_map():
    """API endpoint: return alumni data as JSON untuk Leaflet map"""
    import json
    # Koordinat per kota (lookup table)
    KOTA_COORDS = {
        'jombang':   (-7.5461, 112.2384), 'surabaya': (-7.2575, 112.7521),
        'malang':    (-7.9797, 112.6304), 'jakarta':  (-6.2088, 106.8456),
        'bandung':   (-6.9175, 107.6191), 'semarang': (-6.9932, 110.4203),
        'yogyakarta':(-7.7956, 110.3695), 'solo':     (-7.5755, 110.8243),
        'sidoarjo':  (-7.4478, 112.7183), 'gresik':   (-7.1569, 112.6527),
        'mojokerto': (-7.4721, 112.4340), 'kediri':   (-7.8168, 112.0115),
        'blitar':    (-8.0953, 112.1608), 'madiun':   (-7.6298, 111.5239),
        'banyuwangi':(-8.2194, 114.3691), 'jember':   (-8.1724, 113.6947),
        'pasuruan':  (-7.6466, 112.9075), 'probolinggo':(-7.7543,113.2159),
        'lumajang':  (-8.1337, 113.2246), 'bondowoso':(-7.9104, 113.8197),
        'situbondo': (-7.7068, 114.0083), 'pamekasan':(-7.1572, 113.4690),
        'sumenep':   (-6.9951, 113.8542), 'sampang':  (-7.1847, 113.2392),
        'bangkalan': (-6.9881, 112.7339), 'tuban':    (-6.9008, 112.0473),
        'lamongan':  (-7.1171, 112.4162), 'bojonegoro':(-7.1501,111.8817),
        'ngawi':     (-7.4073, 111.4451), 'magetan':  (-7.6542, 111.3286),
        'ponorogo':  (-7.8643, 111.4643), 'pacitan':  (-8.1950, 111.1030),
        'trenggalek':(-8.0503, 111.7072), 'tulungagung':(-8.0653,111.9025),
        'nganjuk':   (-7.6035, 111.9010), 'magelang': (-7.4704, 110.2177),
        'salatiga':  (-7.3306, 110.5022), 'kudus':    (-6.8049, 110.8380),
        'jepara':    (-6.5877, 110.6663), 'rembang':  (-6.7063, 111.3421),
        'pati':      (-6.7484, 111.0319), 'demak':    (-6.8945, 110.6395),
        'banjarnegara':(-7.3704,109.6907),'purwokerto':(-7.4209,109.2450),
        'cilacap':   (-7.7305, 109.0131), 'tegal':    (-6.8694, 109.1239),
        'pemalang':  (-6.8923, 109.3753), 'pekalongan':(-6.8886,109.6753),
        'brebes':    (-6.8701, 108.9988), 'cirebon':  (-6.7063, 108.5572),
        'bekasi':    (-6.2383, 106.9756), 'depok':    (-6.4025, 106.7942),
        'tangerang': (-6.1781, 106.6297), 'bogor':    (-6.5971, 106.8060),
        'medan':     (3.5952,  98.6722),  'palembang':(-2.9761, 104.7754),
        'pekanbaru': (0.5335,  101.4478), 'batam':    (1.0456,  104.0305),
        'padang':    (-0.9471, 100.4172), 'jambi':    (-1.6101, 103.6131),
        'bengkulu':  (-3.7928, 102.2608), 'lampung':  (-5.4295, 105.2610),
        'banjarmasin':(-3.3186,114.5944), 'balikpapan':(-1.2654,116.8312),
        'samarinda': (-0.5022, 117.1536), 'pontianak':(0.0,    109.3333),
        'palangkaraya':(-2.2161,113.9135),'makassar': (-5.1477, 119.4327),
        'manado':    (1.4748,  124.8421), 'palu':     (-0.8917, 119.8707),
        'kendari':   (-3.9985, 122.5129), 'ambon':    (-3.6554, 128.1908),
        'jayapura':  (-2.5337, 140.7181), 'denpasar': (-8.6705, 115.2126),
        'mataram':   (-8.5833, 116.1167), 'kupang':   (-10.1772,123.6071),
        'ternate':   (0.7833,  127.3833), 'sorong':   (-0.8641, 131.2510),
        'bali':      (-8.4095, 115.1889),
    }
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute("""SELECT a.nama, a.kota_kerja, a.provinsi_kerja,
                a.perusahaan, a.jabatan, a.status_kerja, a.angkatan,
                p.nama as program
                FROM alumni a LEFT JOIN program p ON a.program_id=p.id""")
            rows = cur.fetchall()
        conn.close()

        # Group by kota
        kota_map = {}
        for r in rows:
            kota = (r['kota_kerja'] or '').lower().strip()
            if not kota: kota = (r['provinsi_kerja'] or 'lainnya').lower().split()[0]
            if kota not in kota_map:
                coords = KOTA_COORDS.get(kota)
                if not coords:
                    # Fallback: cari partial match
                    for k,v in KOTA_COORDS.items():
                        if k in kota or kota in k:
                            coords = v; break
                    if not coords: coords = (-2.5, 118.0)  # center Indonesia
                kota_map[kota] = {
                    'kota': r['kota_kerja'] or r['provinsi_kerja'] or kota.title(),
                    'provinsi': r['provinsi_kerja'] or '',
                    'lat': coords[0], 'lng': coords[1],
                    'alumni': [], 'total': 0
                }
            kota_map[kota]['alumni'].append({
                'nama': r['nama'], 'perusahaan': r['perusahaan'] or '',
                'jabatan': r['jabatan'] or '', 'status': r['status_kerja'] or '',
                'angkatan': r['angkatan'] or '', 'program': r['program'] or ''
            })
            kota_map[kota]['total'] += 1

        import json
        return app.response_class(
            response=json.dumps(list(kota_map.values()), ensure_ascii=False),
            mimetype='application/json'
        )
    except Exception as e:
        return app.response_class(response='[]', mimetype='application/json')

# ── SEARCH ─────────────────────────────────────────────────────
@app.route('/search')
def search():
    return render_template('search.html', active_page='search')

@app.route('/api/search')
def api_search():
    q = request.args.get('q','').strip()
    f = request.args.get('filter','all')
    if len(q) < 2:
        return jsonify({'berita':[],'alumni':[],'program':[]})
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            results = {'berita':[],'alumni':[],'program':[]}
            like = f'%{q}%'
            if f in ('all','berita'):
                cur.execute("SELECT judul,slug,ringkasan,kategori,views FROM berita WHERE is_published=1 AND (judul LIKE %s OR isi LIKE %s OR ringkasan LIKE %s) ORDER BY views DESC LIMIT 6", (like,like,like))
                results['berita'] = cur.fetchall()
            if f in ('all','alumni'):
                cur.execute("SELECT nama,angkatan,perusahaan,jabatan,kota_kerja FROM alumni WHERE nama LIKE %s OR perusahaan LIKE %s OR kota_kerja LIKE %s LIMIT 6", (like,like,like))
                results['alumni'] = cur.fetchall()
            if f in ('all','program'):
                cur.execute("SELECT kode,nama,deskripsi FROM program WHERE is_active=1 AND (nama LIKE %s OR deskripsi LIKE %s OR kurikulum LIKE %s) LIMIT 4", (like,like,like))
                results['program'] = cur.fetchall()
    finally: conn.close()
    return jsonify(results)

# ── KARTU PENDAFTARAN PDF ──────────────────────────────────────
@app.route('/kartu/<no_daftar>')
def kartu_pendaftaran(no_daftar):
    try:
        from reportlab.lib.pagesizes import A5, landscape
        from reportlab.lib import colors
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import cm

        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT p.*,pr.nama as nama_program FROM pendaftaran p LEFT JOIN program pr ON p.program_dipilih=pr.id WHERE p.no_daftar=%s", (no_daftar,))
                data = cur.fetchone()
        finally: conn.close()
        if not data:
            flash('Nomor pendaftaran tidak ditemukan.','danger')
            return redirect(url_for('cek_status'))

        buf = io.BytesIO()
        doc = SimpleDocTemplate(buf, pagesize=landscape(A5), rightMargin=1.5*cm, leftMargin=1.5*cm, topMargin=1*cm, bottomMargin=1*cm)
        styles = getSampleStyleSheet()
        hijau = colors.HexColor('#2E7D32')
        emas  = colors.HexColor('#F9A825')
        elements = []

        # Header
        header_data = [['PeTIK II JOMBANG', 'KARTU PESERTA PENDAFTARAN']]
        header = Table(header_data, colWidths=[7*cm, 10*cm])
        header.setStyle(TableStyle([
            ('BACKGROUND',(0,0),(-1,0),hijau),
            ('TEXTCOLOR',(0,0),(-1,0),colors.white),
            ('FONTNAME',(0,0),(-1,0),'Helvetica-Bold'),
            ('FONTSIZE',(0,0),(0,0),14),
            ('FONTSIZE',(1,0),(1,0),11),
            ('ALIGN',(0,0),(-1,0),'CENTER'),
            ('VALIGN',(0,0),(-1,0),'MIDDLE'),
            ('TOPPADDING',(0,0),(-1,0),10),
            ('BOTTOMPADDING',(0,0),(-1,0),10),
        ]))
        elements.append(header)
        elements.append(Spacer(1, .3*cm))

        # Nomor daftar box
        no_data = [[f'NO. DAFTAR: {data["no_daftar"]}']]
        no_tbl = Table(no_data, colWidths=[17*cm])
        no_tbl.setStyle(TableStyle([
            ('BACKGROUND',(0,0),(-1,0),emas),
            ('TEXTCOLOR',(0,0),(-1,0),hijau),
            ('FONTNAME',(0,0),(-1,0),'Helvetica-Bold'),
            ('FONTSIZE',(0,0),(-1,0),16),
            ('ALIGN',(0,0),(-1,0),'CENTER'),
            ('TOPPADDING',(0,0),(-1,0),8),
            ('BOTTOMPADDING',(0,0),(-1,0),8),
        ]))
        elements.append(no_tbl)
        elements.append(Spacer(1, .4*cm))

        # Data peserta
        rows = [
            ['Nama Lengkap', ':', data['nama_lengkap'] or '-'],
            ['Program', ':', data['nama_program'] or '-'],
            ['Gelombang', ':', data['gelombang'] or '-'],
            ['No. HP', ':', data['no_hp'] or '-'],
            ['Email', ':', data['email'] or '-'],
            ['Tanggal Daftar', ':', str(data['created_at'])[:10] if data.get('created_at') else '-'],
            ['Status', ':', (data['status'] or '-').upper()],
        ]
        tbl = Table(rows, colWidths=[4.5*cm,0.5*cm,12*cm])
        tbl.setStyle(TableStyle([
            ('FONTNAME',(0,0),(-1,-1),'Helvetica'),
            ('FONTNAME',(0,0),(0,-1),'Helvetica-Bold'),
            ('FONTSIZE',(0,0),(-1,-1),9),
            ('ROWBACKGROUNDS',(0,0),(-1,-1),[colors.HexColor('#F1F8E9'), colors.white]),
            ('TOPPADDING',(0,0),(-1,-1),5),
            ('BOTTOMPADDING',(0,0),(-1,-1),5),
            ('LEFTPADDING',(0,0),(-1,-1),6),
            ('GRID',(0,0),(-1,-1),.4,colors.HexColor('#E0E0E0')),
        ]))
        elements.append(tbl)
        elements.append(Spacer(1, .5*cm))

        # Footer
        footer_data = [['Simpan kartu ini sebagai bukti pendaftaran. | info@petik2jombang.sch.id']]
        footer_tbl = Table(footer_data, colWidths=[17*cm])
        footer_tbl.setStyle(TableStyle([
            ('BACKGROUND',(0,0),(-1,-1),colors.HexColor('#F5F5F5')),
            ('TEXTCOLOR',(0,0),(-1,-1),colors.HexColor('#9E9E9E')),
            ('FONTNAME',(0,0),(-1,-1),'Helvetica'),
            ('FONTSIZE',(0,0),(-1,-1),8),
            ('ALIGN',(0,0),(-1,-1),'CENTER'),
            ('TOPPADDING',(0,0),(-1,-1),6),
            ('BOTTOMPADDING',(0,0),(-1,-1),6),
        ]))
        elements.append(footer_tbl)

        doc.build(elements)
        buf.seek(0)
        resp = make_response(buf.read())
        resp.headers['Content-Type'] = 'application/pdf'
        resp.headers['Content-Disposition'] = f'inline; filename=kartu-{no_daftar}.pdf'
        return resp
    except ImportError:
        flash('ReportLab belum terinstall. Jalankan: pip install reportlab','danger')
        return redirect(url_for('cek_status'))

# ── API: Chart Data ────────────────────────────────────────────
@app.route('/admin/api/chart-data')
@login_required
def api_chart_data():
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            # Pendaftar per bulan tahun ini
            cur.execute("""SELECT MONTH(created_at) as bln, COUNT(*) as total
                FROM pendaftaran WHERE YEAR(created_at)=YEAR(CURDATE())
                GROUP BY MONTH(created_at) ORDER BY bln""")
            rows = cur.fetchall()
            pendaftaran = [0]*12
            for r in rows: pendaftaran[r['bln']-1] = r['total']

            # Visitor per bulan
            cur.execute("""SELECT MONTH(tanggal) as bln, COUNT(*) as total
                FROM visitor_log WHERE YEAR(tanggal)=YEAR(CURDATE())
                GROUP BY MONTH(tanggal) ORDER BY bln""")
            rows = cur.fetchall()
            visitor = [0]*12
            for r in rows: visitor[r['bln']-1] = r['total']

            # Status pendaftaran
            cur.execute("SELECT status, COUNT(*) as n FROM pendaftaran GROUP BY status")
            status_data = {r['status']: r['n'] for r in cur.fetchall()}

            # Alumni per program
            cur.execute("SELECT p.nama, COUNT(a.id) as n FROM alumni a LEFT JOIN program p ON a.program_id=p.id GROUP BY p.id")
            prog_data = cur.fetchall()
    finally: conn.close()
    return jsonify({ 'pendaftaran': pendaftaran, 'visitor': visitor,
        'status_data': status_data, 'prog_data': [{'nama':r['nama'],'n':r['n']} for r in prog_data] })

# ── PDF EXPORT ─────────────────────────────────────────────────
@app.route('/admin/pendaftaran/export-pdf')
@login_required
def admin_export_pdf():
    try:
        from reportlab.lib.pagesizes import A4, landscape
        from reportlab.lib import colors
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import cm

        conn = get_connection()
        try:
            with conn.cursor() as cur:
                status_filter = request.args.get('status','')
                if status_filter:
                    cur.execute("SELECT p.*,pr.nama as nama_program FROM pendaftaran p LEFT JOIN program pr ON p.program_dipilih=pr.id WHERE p.status=%s ORDER BY p.created_at DESC", (status_filter,))
                else:
                    cur.execute("SELECT p.*,pr.nama as nama_program FROM pendaftaran p LEFT JOIN program pr ON p.program_dipilih=pr.id ORDER BY p.created_at DESC")
                data = cur.fetchall()
        finally: conn.close()

        buf = io.BytesIO()
        doc = SimpleDocTemplate(buf, pagesize=landscape(A4), rightMargin=1.5*cm, leftMargin=1.5*cm, topMargin=2*cm, bottomMargin=1.5*cm)
        styles = getSampleStyleSheet()

        elements = []
        elements.append(Paragraph("LAPORAN DATA PENDAFTARAN SANTRI", ParagraphStyle('title', fontSize=14, fontName='Helvetica-Bold', spaceAfter=4)))
        elements.append(Paragraph("PeTIK II Jombang — Naungan YBM PLN", ParagraphStyle('sub', fontSize=10, fontName='Helvetica', spaceAfter=12, textColor=colors.grey)))
        elements.append(Paragraph(f"Dicetak: {datetime.now().strftime('%d %B %Y %H:%M')} | Total: {len(data)} pendaftar", ParagraphStyle('info', fontSize=9, spaceAfter=16)))

        table_data = [['#','No Daftar','Nama Lengkap','Program','No HP','Asal','Status','Tgl Daftar']]
        for i, row in enumerate(data, 1):
            table_data.append([
                str(i), row['no_daftar'] or '', row['nama_lengkap'] or '',
                row['nama_program'] or '—', row['no_hp'] or '',
                row['kota'] or '—', (row['status'] or '').upper(),
                row['created_at'].strftime('%d/%m/%Y') if row.get('created_at') else '—'
            ])

        col_widths = [1*cm, 3.5*cm, 5*cm, 4.5*cm, 3*cm, 2.5*cm, 2.5*cm, 2.5*cm]
        t = Table(table_data, colWidths=col_widths, repeatRows=1)
        t.setStyle(TableStyle([
            ('BACKGROUND',(0,0),(-1,0), colors.HexColor('#1B5E20')),
            ('TEXTCOLOR',(0,0),(-1,0), colors.white),
            ('FONTNAME',(0,0),(-1,0),'Helvetica-Bold'),
            ('FONTSIZE',(0,0),(-1,0), 8),
            ('FONTSIZE',(0,1),(-1,-1), 8),
            ('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white, colors.HexColor('#F1F8E9')]),
            ('GRID',(0,0),(-1,-1), 0.5, colors.HexColor('#CCCCCC')),
            ('ALIGN',(0,0),(0,-1),'CENTER'),
            ('VALIGN',(0,0),(-1,-1),'MIDDLE'),
            ('TOPPADDING',(0,0),(-1,-1), 5),
            ('BOTTOMPADDING',(0,0),(-1,-1), 5),
        ]))
        elements.append(t)

        doc.build(elements)
        buf.seek(0)
        resp = make_response(buf.read())
        resp.headers['Content-Type'] = 'application/pdf'
        resp.headers['Content-Disposition'] = f'attachment; filename=pendaftaran-{datetime.now().strftime("%Y%m%d")}.pdf'
        return resp
    except ImportError:
        flash('ReportLab belum terinstall. Jalankan: pip install reportlab','danger')
        return redirect(url_for('admin_pendaftaran'))

# ============================================================
# ADMIN ROUTES
# ============================================================

@app.route('/admin')
@app.route('/admin/')
def admin_index():
    return redirect(url_for('admin_dashboard') if 'admin_id' in session else url_for('admin_login'))

@app.route('/admin/login', methods=['GET','POST'])
def admin_login():
    if 'admin_id' in session: return redirect(url_for('admin_dashboard'))
    if request.method == 'POST':
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM admin_users WHERE username=%s", (request.form.get('username'),))
                admin = cur.fetchone()
        finally: conn.close()
        if admin and admin['password'] == hash_password(request.form.get('password','')):
            session.update({'admin_id':admin['id'],'admin_nama':admin['nama_lengkap'],'admin_role':admin['role']})
            flash(f"Selamat datang, {admin['nama_lengkap']}!",'success')
            return redirect(url_for('admin_dashboard'))
        flash('Username atau password salah!','danger')
    return render_template('admin/login.html')

@app.route('/admin/logout')
def admin_logout():
    session.clear(); flash('Anda telah keluar.','info')
    return redirect(url_for('admin_login'))

@app.route('/admin/dashboard')
@login_required
def admin_dashboard():
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) as c FROM pendaftaran"); total_pendaftar = cur.fetchone()['c']
            cur.execute("SELECT COUNT(*) as c FROM pendaftaran WHERE status='pending'"); pending = cur.fetchone()['c']
            cur.execute("SELECT COUNT(*) as c FROM alumni"); total_alumni = cur.fetchone()['c']
            cur.execute("SELECT COUNT(*) as c FROM berita WHERE is_published=1"); total_berita = cur.fetchone()['c']
            cur.execute("SELECT COUNT(*) as c FROM pesan_kontak WHERE is_read=0"); pesan_baru = cur.fetchone()['c']
            cur.execute("SELECT COUNT(*) as c FROM visitor_log WHERE tanggal=CURDATE()"); visitor_hari = cur.fetchone()['c']
            cur.execute("SELECT p.*,pr.nama as nama_program FROM pendaftaran p LEFT JOIN program pr ON p.program_dipilih=pr.id ORDER BY p.created_at DESC LIMIT 8")
            pendaftar_terbaru = cur.fetchall()
            cur.execute("SELECT status,COUNT(*) as n FROM pendaftaran GROUP BY status")
            status_data = {r['status']:r['n'] for r in cur.fetchall()}
            cur.execute("SELECT * FROM lowongan WHERE is_active=1 ORDER BY created_at DESC LIMIT 3")
            lowongan_terbaru = cur.fetchall()
    finally: conn.close()
    return render_template('admin/dashboard.html', total_pendaftar=total_pendaftar,
        pending=pending, total_alumni=total_alumni, total_berita=total_berita,
        pesan_baru=pesan_baru, visitor_hari=visitor_hari,
        pendaftar_terbaru=pendaftar_terbaru, status_data=status_data,
        lowongan_terbaru=lowongan_terbaru)

@app.route('/admin/pendaftaran')
@login_required
def admin_pendaftaran():
    conn = get_connection()
    try:
        status_filter = request.args.get('status','')
        cari = request.args.get('cari','')
        with conn.cursor() as cur:
            q = "SELECT p.*,pr.nama as nama_program FROM pendaftaran p LEFT JOIN program pr ON p.program_dipilih=pr.id WHERE 1=1"
            params = []
            if status_filter: q += " AND p.status=%s"; params.append(status_filter)
            if cari: q += " AND (p.nama_lengkap LIKE %s OR p.no_daftar LIKE %s OR p.no_hp LIKE %s)"; params.extend([f'%{cari}%']*3)
            q += " ORDER BY p.created_at DESC"
            cur.execute(q, params)
            pendaftaran_list = cur.fetchall()
    finally: conn.close()
    return render_template('admin/pendaftaran.html', pendaftaran_list=pendaftaran_list, status_filter=status_filter, cari=cari)

@app.route('/admin/pendaftaran/<int:pid>/update', methods=['POST'])
@login_required
def admin_update_pendaftaran(pid):
    conn = get_connection()
    try:
        f = request.form
        new_status = f.get('status')
        with conn.cursor() as cur:
            tahap = {'pending':1,'proses':2,'diterima':5,'ditolak':1}.get(new_status,1)
            cur.execute("UPDATE pendaftaran SET status=%s,catatan_admin=%s,tahap_seleksi=%s WHERE id=%s",
                (new_status, f.get('catatan'), tahap, pid))
            cur.execute("INSERT INTO timeline_seleksi (pendaftaran_id,tahap,nama_tahap,status,catatan) VALUES (%s,%s,%s,%s,%s)",
                (pid, tahap, f.get('nama_tahap','Update Status'), 'lulus' if new_status in ['diterima','proses'] else 'gagal' if new_status=='ditolak' else 'proses', f.get('catatan','')))
        conn.commit()
        flash('Status pendaftaran berhasil diperbarui.','success')
    finally: conn.close()
    return redirect(url_for('admin_pendaftaran'))

@app.route('/admin/alumni')
@login_required
def admin_alumni():
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT a.*,p.nama as nama_program FROM alumni a LEFT JOIN program p ON a.program_id=p.id ORDER BY a.tahun_lulus DESC")
            alumni_list = cur.fetchall()
            cur.execute("SELECT * FROM program WHERE is_active=1 ORDER BY urutan")
            programs = cur.fetchall()
    finally: conn.close()
    return render_template('admin/alumni.html', alumni_list=alumni_list, programs=programs)

@app.route('/admin/alumni/tambah', methods=['POST'])
@login_required
def admin_tambah_alumni():
    conn = get_connection()
    try:
        f = request.form
        with conn.cursor() as cur:
            cur.execute("""INSERT INTO alumni (nama,angkatan,program_id,perusahaan,jabatan,kota_kerja,provinsi_kerja,status_kerja,testimoni,tahun_lulus,is_featured)
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                (f.get('nama'),f.get('angkatan'),f.get('program_id') or None,f.get('perusahaan'),
                 f.get('jabatan'),f.get('kota_kerja'),f.get('provinsi_kerja'),f.get('status_kerja'),
                 f.get('testimoni'),f.get('tahun_lulus'),1 if f.get('is_featured') else 0))
        conn.commit(); flash('Alumni berhasil ditambahkan.','success')
    finally: conn.close()
    return redirect(url_for('admin_alumni'))

@app.route('/admin/alumni/<int:aid>/edit', methods=['GET','POST'])
@login_required
def admin_edit_alumni(aid):
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            if request.method == 'POST':
                f = request.form
                cur.execute("""UPDATE alumni SET
                    nama=%s, angkatan=%s, program_id=%s, perusahaan=%s,
                    jabatan=%s, kota_kerja=%s, provinsi_kerja=%s,
                    status_kerja=%s, testimoni=%s, tahun_lulus=%s,
                    is_featured=%s WHERE id=%s""",
                    (f.get('nama'), f.get('angkatan'), f.get('program_id') or None,
                     f.get('perusahaan'), f.get('jabatan'), f.get('kota_kerja'),
                     f.get('provinsi_kerja'), f.get('status_kerja'),
                     f.get('testimoni'), f.get('tahun_lulus') or None,
                     1 if f.get('is_featured') else 0, aid))
                conn.commit()
                flash('Data alumni berhasil diperbarui!', 'success')
                return redirect(url_for('admin_alumni'))
            cur.execute("SELECT * FROM alumni WHERE id=%s", (aid,))
            alumni = cur.fetchone()
            cur.execute("SELECT * FROM program WHERE is_active=1 ORDER BY urutan")
            programs = cur.fetchall()
    finally:
        conn.close()
    return render_template('admin/alumni_edit.html', alumni=alumni, programs=programs)

@app.route('/admin/alumni/<int:aid>/hapus', methods=['POST'])
@login_required
def admin_hapus_alumni(aid):
    conn = get_connection()
    try:
        with conn.cursor() as cur: cur.execute("DELETE FROM alumni WHERE id=%s",(aid,))
        conn.commit(); flash('Alumni berhasil dihapus.','success')
    finally: conn.close()
    return redirect(url_for('admin_alumni'))

@app.route('/admin/berita')
@login_required
def admin_berita():
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM berita ORDER BY created_at DESC")
            berita_list = cur.fetchall()
    finally: conn.close()
    return render_template('admin/berita.html', berita_list=berita_list)

@app.route('/admin/berita/tambah', methods=['GET','POST'])
@login_required
def admin_tambah_berita():
    if request.method == 'POST':
        f = request.form; conn = get_connection()
        try:
            sl = slugify(f.get('judul','')) + '-' + str(int(datetime.now().timestamp()))
            with conn.cursor() as cur:
                cur.execute("INSERT INTO berita (judul,slug,isi,ringkasan,kategori,penulis,is_published) VALUES (%s,%s,%s,%s,%s,%s,%s)",
                    (f.get('judul'),sl,f.get('isi'),f.get('ringkasan'),f.get('kategori'),f.get('penulis'),1 if f.get('is_published') else 0))
            conn.commit(); flash('Berita berhasil ditambahkan.','success')
        finally: conn.close()
        return redirect(url_for('admin_berita'))
    return render_template('admin/berita_form.html', berita=None, judul_form='Tambah Berita')

@app.route('/admin/berita/<int:bid>/edit', methods=['GET','POST'])
@login_required
def admin_edit_berita(bid):
    conn = get_connection()
    try:
        if request.method == 'POST':
            f = request.form
            with conn.cursor() as cur:
                cur.execute("UPDATE berita SET judul=%s,isi=%s,ringkasan=%s,kategori=%s,penulis=%s,is_published=%s WHERE id=%s",
                    (f.get('judul'),f.get('isi'),f.get('ringkasan'),f.get('kategori'),f.get('penulis'),1 if f.get('is_published') else 0,bid))
            conn.commit(); flash('Berita berhasil diperbarui.','success')
            return redirect(url_for('admin_berita'))
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM berita WHERE id=%s",(bid,)); berita = cur.fetchone()
    finally: conn.close()
    return render_template('admin/berita_form.html', berita=berita, judul_form='Edit Berita')

@app.route('/admin/berita/<int:bid>/hapus', methods=['POST'])
@login_required
def admin_hapus_berita(bid):
    conn = get_connection()
    try:
        with conn.cursor() as cur: cur.execute("DELETE FROM berita WHERE id=%s",(bid,))
        conn.commit(); flash('Berita berhasil dihapus.','success')
    finally: conn.close()
    return redirect(url_for('admin_berita'))

@app.route('/admin/statistik', methods=['GET','POST'])
@login_required
def admin_statistik():
    conn = get_connection()
    try:
        if request.method == 'POST':
            with conn.cursor() as cur:
                for key in ['total_angkatan','total_alumni','penyaluran_kerja','mitra_industri','santri_aktif']:
                    val = request.form.get(key)
                    if val: cur.execute("UPDATE statistik SET nilai=%s WHERE kunci=%s",(val,key))
            conn.commit(); flash('Statistik berhasil diperbarui.','success')
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM statistik ORDER BY id"); statistik = cur.fetchall()
    finally: conn.close()
    return render_template('admin/statistik.html', statistik=statistik)

@app.route('/admin/pesan')
@login_required
def admin_pesan():
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM pesan_kontak ORDER BY created_at DESC"); pesan_list = cur.fetchall()
            cur.execute("UPDATE pesan_kontak SET is_read=1")
        conn.commit()
    finally: conn.close()
    return render_template('admin/pesan.html', pesan_list=pesan_list)

@app.route('/admin/pesan/<int:pid>/hapus', methods=['POST'])
@login_required
def admin_hapus_pesan(pid):
    conn = get_connection()
    try:
        with conn.cursor() as cur: cur.execute("DELETE FROM pesan_kontak WHERE id=%s",(pid,))
        conn.commit(); flash('Pesan berhasil dihapus.','success')
    finally: conn.close()
    return redirect(url_for('admin_pesan'))

@app.route('/admin/galeri')
@login_required
def admin_galeri():
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM galeri ORDER BY created_at DESC"); galeri_list = cur.fetchall()
    finally: conn.close()
    return render_template('admin/galeri.html', galeri_list=galeri_list)

@app.route('/admin/galeri/tambah', methods=['POST'])
@login_required
def admin_tambah_galeri():
    conn = get_connection()
    try:
        f      = request.form
        judul  = f.get('judul','').strip()
        deskripsi = f.get('deskripsi','').strip()
        tipe   = f.get('tipe','foto')
        kategori = f.get('kategori','akademik')
        is_featured = 1 if f.get('is_featured') else 0

        file_path = f.get('file_path','').strip()

        # Upload file jika ada
        if 'foto_file' in request.files:
            foto = request.files['foto_file']
            if foto and foto.filename:
                import uuid
                ext   = foto.filename.rsplit('.',1)[-1].lower()
                fname = f"galeri_{uuid.uuid4().hex[:10]}.{ext}"
                upload_dir = os.path.join(app.static_folder, 'uploads', 'galeri')
                os.makedirs(upload_dir, exist_ok=True)
                foto.save(os.path.join(upload_dir, fname))
                file_path = f'uploads/galeri/{fname}'

        with conn.cursor() as cur:
            cur.execute("INSERT INTO galeri (judul,deskripsi,file_path,tipe,kategori,is_featured) VALUES (%s,%s,%s,%s,%s,%s)",
                (judul, deskripsi, file_path, tipe, kategori, is_featured))
        conn.commit()
        flash('Foto berhasil ditambahkan ke galeri!', 'success')
    except Exception as e:
        flash(f'Gagal: {e}', 'danger')
    finally:
        conn.close()
    return redirect(url_for('admin_galeri'))

@app.route('/admin/galeri/<int:gid>/hapus', methods=['POST'])
@login_required
def admin_hapus_galeri(gid):
    conn = get_connection()
    try:
        with conn.cursor() as cur: cur.execute("DELETE FROM galeri WHERE id=%s",(gid,))
        conn.commit(); flash('Item galeri berhasil dihapus.','success')
    finally: conn.close()
    return redirect(url_for('admin_galeri'))

@app.route('/admin/lowongan')
@login_required
def admin_lowongan():
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM lowongan ORDER BY created_at DESC"); lowongan_list = cur.fetchall()
    finally: conn.close()
    return render_template('admin/lowongan.html', lowongan_list=lowongan_list)

@app.route('/admin/lowongan/tambah', methods=['POST'])
@login_required
def admin_tambah_lowongan():
    conn = get_connection()
    try:
        f = request.form
        with conn.cursor() as cur:
            cur.execute("INSERT INTO lowongan (judul,perusahaan,lokasi,deskripsi,syarat,gaji_range,deadline,kontak,is_active) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)",
                (f.get('judul'),f.get('perusahaan'),f.get('lokasi'),f.get('deskripsi'),f.get('syarat'),f.get('gaji_range'),f.get('deadline') or None,f.get('kontak'),1 if f.get('is_active') else 0))
        conn.commit(); flash('Lowongan berhasil ditambahkan.','success')
    finally: conn.close()
    return redirect(url_for('admin_lowongan'))

@app.route('/admin/lowongan/<int:lid>/hapus', methods=['POST'])
@login_required
def admin_hapus_lowongan(lid):
    conn = get_connection()
    try:
        with conn.cursor() as cur: cur.execute("DELETE FROM lowongan WHERE id=%s",(lid,))
        conn.commit(); flash('Lowongan berhasil dihapus.','success')
    finally: conn.close()
    return redirect(url_for('admin_lowongan'))

@app.route('/admin/faq')
@login_required
def admin_faq():
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM faq ORDER BY urutan"); faq_list = cur.fetchall()
    finally: conn.close()
    return render_template('admin/faq.html', faq_list=faq_list)

@app.route('/admin/faq/tambah', methods=['POST'])
@login_required
def admin_tambah_faq():
    conn = get_connection()
    try:
        f = request.form
        with conn.cursor() as cur:
            cur.execute("SELECT MAX(urutan) as m FROM faq"); m = cur.fetchone()['m'] or 0
            cur.execute("INSERT INTO faq (pertanyaan,jawaban,kategori,urutan,is_active) VALUES (%s,%s,%s,%s,1)",
                (f.get('pertanyaan'),f.get('jawaban'),f.get('kategori'),m+1))
        conn.commit(); flash('FAQ berhasil ditambahkan.','success')
    finally: conn.close()
    return redirect(url_for('admin_faq'))

@app.route('/admin/faq/<int:fid>/hapus', methods=['POST'])
@login_required
def admin_hapus_faq(fid):
    conn = get_connection()
    try:
        with conn.cursor() as cur: cur.execute("DELETE FROM faq WHERE id=%s",(fid,))
        conn.commit(); flash('FAQ berhasil dihapus.','success')
    finally: conn.close()
    return redirect(url_for('admin_faq'))

@app.route('/admin/ganti-password', methods=['GET','POST'])
@login_required
def admin_ganti_password():
    if request.method == 'POST':
        f = request.form; conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT password FROM admin_users WHERE id=%s",(session['admin_id'],))
                admin = cur.fetchone()
                if admin['password'] != hash_password(f.get('password_lama','')):
                    flash('Password lama tidak sesuai!','danger')
                elif f.get('password_baru') != f.get('konfirmasi_password'):
                    flash('Konfirmasi password tidak cocok!','danger')
                else:
                    cur.execute("UPDATE admin_users SET password=%s WHERE id=%s",(hash_password(f.get('password_baru')),session['admin_id']))
                    conn.commit(); flash('Password berhasil diubah!','success')
        finally: conn.close()
    return render_template('admin/ganti_password.html')


# ── ADMIN: SITE SETTINGS / HERO VIDEO ─────────────────────────
@app.route('/admin/gelombang')
@login_required
def admin_gelombang():
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM gelombang ORDER BY id DESC")
            gelombang_list = cur.fetchall()
    finally: conn.close()
    return render_template('admin/gelombang.html', gelombang_list=gelombang_list)

@app.route('/admin/gelombang/tambah', methods=['POST'])
@login_required
def admin_tambah_gelombang():
    conn = get_connection()
    try:
        f = request.form
        with conn.cursor() as cur:
            cur.execute("""INSERT INTO gelombang (nama,tahun,tgl_buka,tgl_tutup,kuota,is_active,keterangan)
                VALUES (%s,%s,%s,%s,%s,%s,%s)""",
                (f.get('nama'), f.get('tahun'), f.get('tgl_buka') or None,
                 f.get('tgl_tutup') or None, f.get('kuota',30),
                 1 if f.get('is_active') else 0, f.get('keterangan','')))
        conn.commit()
        flash('Gelombang pendaftaran berhasil ditambahkan!', 'success')
    except Exception as e:
        flash(f'Gagal: {e}', 'danger')
    finally: conn.close()
    return redirect(url_for('admin_gelombang'))

@app.route('/admin/gelombang/<int:gid>/edit', methods=['POST'])
@login_required
def admin_edit_gelombang(gid):
    conn = get_connection()
    try:
        f = request.form
        with conn.cursor() as cur:
            cur.execute("""UPDATE gelombang SET
                nama=%s, tahun=%s, tgl_buka=%s, tgl_tutup=%s,
                kuota=%s, is_active=%s, keterangan=%s WHERE id=%s""",
                (f.get('nama'), f.get('tahun'),
                 f.get('tgl_buka') or None, f.get('tgl_tutup') or None,
                 f.get('kuota',30), 1 if f.get('is_active') else 0,
                 f.get('keterangan',''), gid))
        conn.commit()
        flash('Gelombang berhasil diperbarui!', 'success')
    except Exception as e:
        flash(f'Gagal: {e}', 'danger')
    finally: conn.close()
    return redirect(url_for('admin_gelombang'))

@app.route('/admin/gelombang/<int:gid>/toggle', methods=['POST'])
@login_required
def admin_toggle_gelombang(gid):
    """Toggle buka/tutup pendaftaran"""
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT is_active FROM gelombang WHERE id=%s", (gid,))
            row = cur.fetchone()
            if row:
                new_status = 0 if row['is_active'] else 1
                cur.execute("UPDATE gelombang SET is_active=%s WHERE id=%s", (new_status, gid))
                conn.commit()
                status_text = 'dibuka' if new_status else 'ditutup'
                flash(f'Pendaftaran berhasil {status_text}!', 'success')
    except Exception as e:
        flash(f'Gagal: {e}', 'danger')
    finally: conn.close()
    return redirect(url_for('admin_gelombang'))

@app.route('/admin/gelombang/<int:gid>/hapus', methods=['POST'])
@login_required
def admin_hapus_gelombang(gid):
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM gelombang WHERE id=%s", (gid,))
        conn.commit()
        flash('Gelombang berhasil dihapus.', 'success')
    except Exception as e:
        flash(f'Gagal: {e}', 'danger')
    finally: conn.close()
    return redirect(url_for('admin_gelombang'))

@app.route('/api/gelombang_status')
def api_gelombang_status():
    """API: cek status gelombang aktif (untuk countdown)"""
    import json
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM gelombang WHERE is_active=1 ORDER BY id DESC LIMIT 1")
            g = cur.fetchone()
        conn.close()
        if g:
            return app.response_class(
                response=json.dumps({
                    'aktif': True,
                    'nama': g['nama'],
                    'tahun': g['tahun'],
                    'tgl_buka': str(g['tgl_buka']) if g['tgl_buka'] else None,
                    'tgl_tutup': str(g['tgl_tutup']) if g['tgl_tutup'] else None,
                    'kuota': g['kuota'],
                }, ensure_ascii=False),
                mimetype='application/json')
        return app.response_class(response='{"aktif":false}', mimetype='application/json')
    except:
        return app.response_class(response='{"aktif":false}', mimetype='application/json')

@app.route('/admin/pengaturan', methods=['GET','POST'])
@login_required
def admin_pengaturan():
    conn = get_connection()
    try:
        if request.method == 'POST':
            f = request.form
            hero_type = f.get('hero_video_type', 'youtube')
            hero_url = f.get('hero_video_url', '').strip()

            # Handle file upload jika tipe = upload
            if hero_type == 'upload' and 'hero_video_file' in request.files:
                file = request.files['hero_video_file']
                if file and file.filename:
                    import werkzeug.utils
                    fname = werkzeug.utils.secure_filename(file.filename)
                    save_path = os.path.join(app.root_path, 'static', 'uploads', fname)
                    os.makedirs(os.path.dirname(save_path), exist_ok=True)
                    file.save(save_path)
                    hero_url = '/static/uploads/' + fname

            updates = {
                'hero_video_type': hero_type,
                'hero_video_url': hero_url,
                'hero_video_autoplay': '1' if f.get('hero_video_autoplay') else '0',
                'hero_video_muted': '1' if f.get('hero_video_muted') else '0',
                'hero_overlay_opacity': f.get('hero_overlay_opacity', '0.6'),
            }
            with conn.cursor() as cur:
                for k, v in updates.items():
                    cur.execute("""INSERT INTO site_settings (kunci, nilai) VALUES (%s,%s)
                        ON DUPLICATE KEY UPDATE nilai=%s""", (k, v, v))
            conn.commit()
            flash('Pengaturan berhasil disimpan!', 'success')
            return redirect(url_for('admin_pengaturan'))

        with conn.cursor() as cur:
            cur.execute("SELECT * FROM site_settings")
            rows = cur.fetchall()
            settings = {r['kunci']: r['nilai'] for r in rows}
    finally:
        conn.close()
    yt_preview_id = extract_youtube_id(settings.get('hero_video_url',''))
    return render_template('admin/pengaturan.html', settings=settings, yt_preview_id=yt_preview_id)


# ── ADMIN STRUKTUR ORGANISASI ─────────────────────────────────
@app.route('/admin/struktur')
@login_required
def admin_struktur():
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM struktur_organisasi ORDER BY level, urutan")
            struktur = cur.fetchall()
    finally:
        conn.close()
    return render_template('admin/struktur.html', struktur=struktur)

@app.route('/admin/struktur/tambah', methods=['GET','POST'])
@login_required
def admin_struktur_tambah():
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            if request.method == 'POST':
                nama      = request.form.get('nama','').strip()
                jabatan   = request.form.get('jabatan','').strip()
                bidang    = request.form.get('bidang','').strip()
                deskripsi = request.form.get('deskripsi','').strip()
                email     = request.form.get('email','').strip()
                no_hp     = request.form.get('no_hp','').strip()
                level     = int(request.form.get('level', 2))
                parent_id = request.form.get('parent_id') or None
                urutan    = int(request.form.get('urutan', 99))
                is_active = 1 if request.form.get('is_active') else 0

                foto_path = None
                if 'foto' in request.files:
                    f = request.files['foto']
                    if f and f.filename:
                        from werkzeug.utils import secure_filename
                        import uuid
                        ext = f.filename.rsplit('.',1)[-1].lower()
                        fname = f"struktur_{uuid.uuid4().hex[:8]}.{ext}"
                        upload_dir = os.path.join(app.static_folder, 'uploads', 'struktur')
                        os.makedirs(upload_dir, exist_ok=True)
                        f.save(os.path.join(upload_dir, fname))
                        foto_path = f'uploads/struktur/{fname}'

                cur.execute("""INSERT INTO struktur_organisasi
                    (nama,jabatan,bidang,deskripsi,email,no_hp,foto,level,parent_id,urutan,is_active)
                    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                    (nama,jabatan,bidang,deskripsi,email,no_hp,foto_path,level,parent_id,urutan,is_active))
                conn.commit()
                flash('Anggota struktur berhasil ditambahkan!', 'success')
                return redirect(url_for('admin_struktur'))

            # GET: load parent options
            cur.execute("SELECT id, nama, jabatan, level FROM struktur_organisasi ORDER BY level, urutan")
            parents = cur.fetchall()
    finally:
        conn.close()
    return render_template('admin/struktur_form.html', mode='tambah', item=None, parents=parents)

@app.route('/admin/struktur/edit/<int:id>', methods=['GET','POST'])
@login_required
def admin_struktur_edit(id):
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM struktur_organisasi WHERE id=%s", (id,))
            item = cur.fetchone()
            if not item:
                flash('Data tidak ditemukan', 'danger')
                return redirect(url_for('admin_struktur'))

            if request.method == 'POST':
                nama      = request.form.get('nama','').strip()
                jabatan   = request.form.get('jabatan','').strip()
                bidang    = request.form.get('bidang','').strip()
                deskripsi = request.form.get('deskripsi','').strip()
                email     = request.form.get('email','').strip()
                no_hp     = request.form.get('no_hp','').strip()
                level     = int(request.form.get('level', 2))
                parent_id = request.form.get('parent_id') or None
                urutan    = int(request.form.get('urutan', 99))
                is_active = 1 if request.form.get('is_active') else 0

                foto_path = item['foto']
                if 'foto' in request.files:
                    f = request.files['foto']
                    if f and f.filename:
                        from werkzeug.utils import secure_filename
                        import uuid
                        ext = f.filename.rsplit('.',1)[-1].lower()
                        fname = f"struktur_{uuid.uuid4().hex[:8]}.{ext}"
                        upload_dir = os.path.join(app.static_folder, 'uploads', 'struktur')
                        os.makedirs(upload_dir, exist_ok=True)
                        f.save(os.path.join(upload_dir, fname))
                        foto_path = f'uploads/struktur/{fname}'

                cur.execute("""UPDATE struktur_organisasi SET
                    nama=%s,jabatan=%s,bidang=%s,deskripsi=%s,email=%s,no_hp=%s,
                    foto=%s,level=%s,parent_id=%s,urutan=%s,is_active=%s
                    WHERE id=%s""",
                    (nama,jabatan,bidang,deskripsi,email,no_hp,
                     foto_path,level,parent_id,urutan,is_active,id))
                conn.commit()
                flash('Data berhasil diperbarui!', 'success')
                return redirect(url_for('admin_struktur'))

            cur.execute("SELECT id, nama, jabatan, level FROM struktur_organisasi WHERE id != %s ORDER BY level, urutan", (id,))
            parents = cur.fetchall()
    finally:
        conn.close()
    return render_template('admin/struktur_form.html', mode='edit', item=item, parents=parents)

@app.route('/admin/struktur/hapus/<int:id>', methods=['POST'])
@login_required
def admin_struktur_hapus(id):
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT foto FROM struktur_organisasi WHERE id=%s", (id,))
            row = cur.fetchone()
            if row and row['foto']:
                try:
                    os.remove(os.path.join(app.static_folder, row['foto']))
                except: pass
            cur.execute("DELETE FROM struktur_organisasi WHERE id=%s", (id,))
            conn.commit()
    finally:
        conn.close()
    flash('Data berhasil dihapus!', 'success')
    return redirect(url_for('admin_struktur'))

@app.route('/admin/struktur/toggle/<int:id>', methods=['POST'])
@login_required
def admin_struktur_toggle(id):
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("UPDATE struktur_organisasi SET is_active = 1-is_active WHERE id=%s", (id,))
            conn.commit()
    finally:
        conn.close()
    return redirect(url_for('admin_struktur'))

# ── PWA: Service Worker & Manifest ────────────────────────────
@app.route('/sw.js')
def service_worker():
    from flask import send_from_directory
    return send_from_directory(app.static_folder, 'sw.js',
        mimetype='application/javascript')

@app.route('/manifest.json')
def manifest():
    from flask import send_from_directory
    return send_from_directory(app.static_folder, 'manifest.json',
        mimetype='application/manifest+json')

# ── ERROR HANDLERS ─────────────────────────────────────────────
@app.errorhandler(404)
def not_found(e):
    return render_template('404.html'), 404

@app.errorhandler(500)
def server_error(e):
    import traceback
    traceback.print_exc()  # Print ke console untuk debug
    return render_template('404.html'), 500

# ============================================================
if __name__ == '__main__':
    print("=== PeTIK II Jombang v2.0 — Inisialisasi Database ===")
    init_db()
    migrate_db()
    print("=== Server: http://localhost:5000 | Admin: http://localhost:5000/admin ===")
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "0") == "1"
    app.run(debug=debug, host="0.0.0.0", port=port)
