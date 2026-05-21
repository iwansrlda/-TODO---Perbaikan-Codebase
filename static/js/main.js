'use strict';
// ══════════════════════════════════════════════════════════════
// PeTIK II Jombang — Premium JS v3.0
// ══════════════════════════════════════════════════════════════

// ── DARK MODE ENGINE ──────────────────────────────────────────
const DarkMode = {
  // Restore dari localStorage ASAP — sebelum render (cegah flash)
  restore() {
    if (localStorage.getItem('darkMode') === 'true') {
      document.documentElement.setAttribute('data-theme', 'dark');
    }
  },
  enable(save = true) {
    document.documentElement.setAttribute('data-theme', 'dark');
    document.querySelectorAll('.dm-icon').forEach(i => i.className = 'bi bi-sun-fill dm-icon');
    if (save) localStorage.setItem('darkMode', 'true');
  },
  disable(save = true) {
    document.documentElement.removeAttribute('data-theme');
    document.querySelectorAll('.dm-icon').forEach(i => i.className = 'bi bi-moon-stars-fill dm-icon');
    if (save) localStorage.setItem('darkMode', 'false');
  },
  toggle() {
    const isDark = document.documentElement.getAttribute('data-theme') === 'dark';
    isDark ? this.disable() : this.enable();
    // Animasi ikon rotate
    document.querySelectorAll('.dm-icon').forEach(icon => {
      icon.style.transform = 'rotate(360deg) scale(1.3)';
      icon.style.transition = 'transform .4s cubic-bezier(.34,1.56,.64,1)';
      setTimeout(() => { icon.style.transform = ''; icon.style.transition = ''; }, 420);
    });
  },
  init() {
    // Sync ikon dengan state saat ini
    const isDark = document.documentElement.getAttribute('data-theme') === 'dark';
    document.querySelectorAll('.dm-icon').forEach(i => {
      i.className = isDark ? 'bi bi-sun-fill dm-icon' : 'bi bi-moon-stars-fill dm-icon';
    });
  }
};
// Restore ASAP untuk cegah flash of unstyled content
DarkMode.restore();

// ── CUSTOM CURSOR ──────────────────────────────────────────────
function initCursor() {
  if(window.matchMedia('(pointer:coarse)').matches) return; // skip on touch
  const dot = document.createElement('div'); dot.className='cursor-dot'; document.body.appendChild(dot);
  const ring = document.createElement('div'); ring.className='cursor-ring'; document.body.appendChild(ring);
  let mx=0,my=0,rx=0,ry=0;
  document.addEventListener('mousemove',e=>{mx=e.clientX;my=e.clientY;dot.style.transform=`translate(${mx-4}px,${my-4}px)`;});
  function animRing(){rx+=(mx-rx)*.12;ry+=(my-ry)*.12;ring.style.transform=`translate(${rx-18}px,${ry-18}px)`;requestAnimationFrame(animRing);}
  animRing();
  document.querySelectorAll('a,button,.btn-hijau,.btn-emas,.program-card,.alumni-card').forEach(el=>{
    el.addEventListener('mouseenter',()=>{ring.style.width='56px';ring.style.height='56px';ring.style.borderColor='rgba(249,168,37,.6)';});
    el.addEventListener('mouseleave',()=>{ring.style.width='36px';ring.style.height='36px';ring.style.borderColor='rgba(249,168,37,.5)';});
  });
}

// ── LOADER ─────────────────────────────────────────────────────
function initLoader() {
  const loader = document.getElementById('page-loader');
  if(!loader) return;
  window.addEventListener('load', ()=>{
    setTimeout(()=>{ loader.style.opacity='0'; loader.style.transform='scale(1.04)'; setTimeout(()=>loader.remove(), 600); }, 900);
  });
}

// ── SCROLL PROGRESS ────────────────────────────────────────────
function initScrollProgress() {
  const bar = document.getElementById('scroll-progress');
  if(!bar) return;
  window.addEventListener('scroll',()=>{
    const pct = window.scrollY / (document.documentElement.scrollHeight - window.innerHeight) * 100;
    bar.style.width = pct + '%';
  },{passive:true});
}

// ── NAVBAR ─────────────────────────────────────────────────────
function initNavbar() {
  const nav = document.querySelector('.navbar');
  if(!nav) return;
  const update = ()=> nav.classList.toggle('scrolled', window.scrollY > 60);
  window.addEventListener('scroll', update, {passive:true});
  update();
}

// ── SCROLL REVEAL ──────────────────────────────────────────────
function initScrollReveal() {
  const obs = new IntersectionObserver(entries=>{
    entries.forEach(e=>{
      if(e.isIntersecting){ e.target.classList.add('visible'); obs.unobserve(e.target); }
    });
  },{threshold:.1, rootMargin:'0px 0px -50px 0px'});
  document.querySelectorAll('.reveal,.reveal-left,.reveal-right,.reveal-scale').forEach(el=>obs.observe(el));
}

// ── COUNTER ANIMATION ──────────────────────────────────────────
function initCounters() {
  const obs = new IntersectionObserver(entries=>{
    entries.forEach(e=>{
      if(!e.isIntersecting) return;
      const el = e.target;
      const raw = el.dataset.target || el.textContent;

      // Parse angka + suffix (contoh: "320+", "89%", "45+", "12")
      const suffix  = raw.replace(/[\d.,]/g, '').trim();
      const target  = parseFloat(raw.replace(/[^\d.]/g, ''));
      const isFloat = raw.includes('.');
      if (isNaN(target)) return;

      // Mulai dari 0 dengan easing overshoot (kayak bounce)
      const dur = 2200;
      let start = null;
      el.textContent = '0' + suffix;

      // Tambah class animating untuk efek glow
      el.classList.add('counter-animating');

      function easeOutElastic(t) {
        const c4 = (2 * Math.PI) / 4;
        return t === 0 ? 0 : t === 1 ? 1
          : Math.pow(2, -8 * t) * Math.sin((t * 8 - 0.75) * c4) + 1;
      }

      function step(ts) {
        if (!start) start = ts;
        const prog = Math.min((ts - start) / dur, 1);
        const ease = easeOutElastic(prog);
        const val  = Math.max(0, target * ease);
        el.textContent = (isFloat ? val.toFixed(1) : Math.round(val)) + suffix;
        if (prog < 1) requestAnimationFrame(step);
        else {
          el.textContent = raw; // pastikan nilai akhir exact
          el.classList.remove('counter-animating');
          el.classList.add('counter-done');
        }
      }
      requestAnimationFrame(step);
      obs.unobserve(el);
    });
  }, { threshold: 0.3, rootMargin: '0px 0px -50px 0px' });
  document.querySelectorAll('.counter').forEach(el => obs.observe(el));
}

// ── TYPING EFFECT ──────────────────────────────────────────────
function initTyping() {
  const el = document.querySelector('.typing-effect');
  if(!el) return;
  const words = JSON.parse(el.dataset.words||'[]');
  if(!words.length) return;
  let wi=0,ci=0,del=false;
  function type(){
    const w=words[wi];
    el.textContent=del?w.substring(0,--ci):w.substring(0,++ci);
    if(!del&&ci===w.length){del=true;return setTimeout(type,2200);}
    if(del&&ci===0){del=false;wi=(wi+1)%words.length;return setTimeout(type,400);}
    setTimeout(type,del?45:85);
  }
  type();
}

// ── BACK TO TOP ────────────────────────────────────────────────
function initBackToTop() {
  const btn = document.getElementById('back-to-top');
  if(!btn) return;
  window.addEventListener('scroll',()=>btn.classList.toggle('visible',window.scrollY>400),{passive:true});
  btn.addEventListener('click',()=>window.scrollTo({top:0,behavior:'smooth'}));
}

// ── ALERTS ─────────────────────────────────────────────────────
function initAlerts() {
  document.querySelectorAll('.alert.auto-hide').forEach(a=>{
    setTimeout(()=>{a.style.transition='opacity .5s'; a.style.opacity='0'; setTimeout(()=>a.remove(),500);}, 5000);
  });
}

// ── FILTER ─────────────────────────────────────────────────────
function initFilters() {
  document.querySelectorAll('[data-filter]').forEach(btn=>{
    btn.addEventListener('click',()=>{
      document.querySelectorAll('[data-filter]').forEach(b=>b.classList.remove('active'));
      btn.classList.add('active');
      const cat=btn.dataset.filter;
      document.querySelectorAll('[data-category]').forEach(item=>{
        const show=cat==='all'||item.dataset.category===cat;
        item.style.transition='opacity .35s,transform .35s';
        item.style.opacity=show?'1':'0';
        item.style.transform=show?'scale(1)':'scale(.95)';
        item.style.pointerEvents=show?'':'none';
        setTimeout(()=>item.style.display=show?'':'none',350);
      });
    });
  });
}

// ── ADMIN SIDEBAR ──────────────────────────────────────────────
function initAdminSidebar() {
  const t=document.getElementById('sidebar-toggle');
  const s=document.querySelector('.admin-sidebar');
  const o=document.getElementById('sidebar-overlay');
  if(!t||!s) return;
  const open=()=>{s.classList.add('show');if(o)o.style.display='block';};
  const close=()=>{s.classList.remove('show');if(o)o.style.display='none';};
  t.addEventListener('click',()=>s.classList.contains('show')?close():open());
  if(o) o.addEventListener('click',close);
}

// ── PARTICLES ─────────────────────────────────────────────────
function initParticles() {
  const canvas=document.getElementById('particles-canvas');
  if(!canvas) return;
  const ctx=canvas.getContext('2d');
  const resize=()=>{canvas.width=canvas.offsetWidth;canvas.height=canvas.offsetHeight;};
  resize(); window.addEventListener('resize',resize);
  const pts=Array.from({length:60},()=>({
    x:Math.random()*canvas.width, y:Math.random()*canvas.height,
    r:Math.random()*2+.5, vx:(Math.random()-.5)*.4, vy:(Math.random()-.5)*.4,
    alpha:Math.random()*.5+.1
  }));
  function draw(){
    ctx.clearRect(0,0,canvas.width,canvas.height);
    pts.forEach(p=>{
      p.x+=p.vx; p.y+=p.vy;
      if(p.x<0) p.x=canvas.width; if(p.x>canvas.width) p.x=0;
      if(p.y<0) p.y=canvas.height; if(p.y>canvas.height) p.y=0;
      ctx.beginPath(); ctx.arc(p.x,p.y,p.r,0,Math.PI*2);
      ctx.fillStyle=`rgba(255,255,255,${p.alpha})`; ctx.fill();
    });
    requestAnimationFrame(draw);
  }
  draw();
}

// ── PARALLAX ORBS ─────────────────────────────────────────────
function initParallax() {
  window.addEventListener('scroll',()=>{
    const s=window.scrollY*.15;
    document.querySelectorAll('.orb-1').forEach(e=>e.style.transform=`translateY(${s}px)`);
    document.querySelectorAll('.orb-2').forEach(e=>e.style.transform=`translateY(${-s*.7}px)`);
  },{passive:true});
}

// ── STATUS TRACKER ─────────────────────────────────────────────
function initStatusTracker() {
  const form=document.getElementById('form-cek-status');
  const result=document.getElementById('result-status');
  if(!form||!result) return;

  form.addEventListener('submit',async e=>{
    e.preventDefault();
    const no=(form.querySelector('[name=no_daftar]')||document.getElementById('inputNoDaftar'))?.value?.trim();
    if(!no){
      result.innerHTML=`<div class="alert alert-warning mt-2"><i class="bi bi-exclamation-triangle me-2"></i>Masukkan nomor pendaftaran terlebih dahulu.</div>`;
      return;
    }

    result.innerHTML=`
      <div style="background:white;border-radius:var(--radius-xl);padding:2rem;box-shadow:var(--bayangan);margin-top:.5rem;">
        <div class="d-flex gap-3 align-items-center mb-3">
          <div class="skeleton-box skeleton-avatar" style="width:64px;height:64px;"></div>
          <div style="flex:1">
            <div class="skeleton-box skeleton-text" style="width:60%;height:18px;margin-bottom:8px;"></div>
            <div class="skeleton-box skeleton-text" style="width:40%;height:14px;"></div>
          </div>
        </div>
        <div class="skeleton-box" style="height:80px;border-radius:12px;margin-bottom:12px;"></div>
        <div class="skeleton-box skeleton-text" style="width:100%;height:14px;margin-bottom:6px;"></div>
        <div class="skeleton-box skeleton-text" style="width:80%;height:14px;"></div>
      </div>`;

    try {
      const res=await fetch(`/api/cek-status?no_daftar=${encodeURIComponent(no)}`);
      const data=await res.json();
      if(data.error){
        result.innerHTML=`
          <div style="background:white;border-radius:var(--radius-xl);padding:2rem;box-shadow:var(--bayangan);margin-top:.5rem;border-left:5px solid #EF9A9A;text-align:center;">
            <i class="bi bi-search" style="font-size:3rem;color:var(--abu);display:block;margin-bottom:1rem;opacity:.4;"></i>
            <h6 style="font-weight:800;color:var(--teks-gelap);">Data Tidak Ditemukan</h6>
            <p style="font-size:.83rem;color:var(--abu);margin-bottom:1rem;">${data.error}</p>
            <a href="${window.location.pathname}" style="font-size:.82rem;color:var(--hijau);font-weight:600;"><i class="bi bi-arrow-left me-1"></i>Coba Lagi</a>
          </div>`;
        return;
      }

      const statusMeta={
        pending:{color:'#F9A825',bg:'#FFF8E1',icon:'bi-hourglass-split',label:'MENUNGGU SELEKSI',msg:'Data kamu sedang diverifikasi oleh tim admin.'},
        proses:{color:'#1565C0',bg:'#E3F2FD',icon:'bi-arrow-repeat',label:'DALAM PROSES',msg:'Kamu sedang mengikuti tahapan seleksi.'},
        diterima:{color:'#2E7D32',bg:'#E8F5E9',icon:'bi-check-circle-fill',label:'SELAMAT DITERIMA! 🎉',msg:'Kamu berhasil lolos seleksi PeTIK II Jombang!'},
        ditolak:{color:'#C62828',bg:'#FFEBEE',icon:'bi-x-circle-fill',label:'BELUM LOLOS',msg:'Semangat! Kamu bisa mendaftar di gelombang berikutnya.'},
      };
      const m=statusMeta[data.status]||{color:'#9E9E9E',bg:'#F5F5F5',icon:'bi-info-circle',label:data.status?.toUpperCase(),msg:''};
      const tahap=data.tahap_seleksi||1;
      const steps=['Daftar Online','Seleksi Administrasi','Tes IT Dasar','Wawancara','Pengumuman'];

      const stepsHTML=steps.map((n,i)=>{
        const done=i+1<tahap, curr=i+1===tahap, future=i+1>tahap;
        return `<div style="display:flex;align-items:center;gap:.8rem;padding:.65rem .9rem;border-radius:12px;background:${done?'var(--hijau-terang)':curr?m.bg:'var(--bg-light)'};border:1px solid ${done?'rgba(46,125,50,.2)':curr?m.color+'44':'rgba(0,0,0,.05)'};margin-bottom:.4rem;transition:all .3s;">
          <div style="width:30px;height:30px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:.75rem;font-weight:800;flex-shrink:0;background:${done?'var(--hijau)':curr?m.color:'#e0e0e0'};color:${done||curr?'white':'#9E9E9E'};">
            ${done?'<i class="bi bi-check-lg"></i>':i+1}
          </div>
          <div style="flex:1">
            <div style="font-size:.83rem;font-weight:${curr?'800':'600'};color:${done?'var(--hijau)':curr?m.color:'var(--abu)'};">${n}</div>
            ${curr?`<div style="font-size:.7rem;color:${m.color};font-weight:600;">← Tahap saat ini</div>`:''}
          </div>
          ${done?`<i class="bi bi-check-circle-fill" style="color:var(--hijau);font-size:.9rem;"></i>`:''}
        </div>`;
      }).join('');

      result.innerHTML=`
        <div style="background:white;border-radius:var(--radius-xl);padding:0;box-shadow:var(--bayangan-md);overflow:hidden;margin-top:.5rem;animation:slideUp .5s ease both;">
          <!-- Status Header -->
          <div style="background:${m.bg};padding:1.5rem 2rem;border-bottom:1px solid ${m.color}22;">
            <div style="display:flex;align-items:center;gap:1rem;flex-wrap:wrap;">
              <i class="bi ${m.icon}" style="font-size:2.5rem;color:${m.color};filter:drop-shadow(0 4px 8px ${m.color}44);"></i>
              <div>
                <div style="font-size:1.1rem;font-weight:900;color:${m.color};font-family:'Plus Jakarta Sans',sans-serif;">${m.label}</div>
                <div style="font-size:.8rem;color:var(--abu);margin-top:2px;">${m.msg}</div>
              </div>
            </div>
          </div>
          <!-- Data Pendaftar -->
          <div style="padding:1.5rem 2rem;border-bottom:1px solid rgba(0,0,0,.05);">
            <div style="font-size:.72rem;font-weight:800;color:var(--abu);text-transform:uppercase;letter-spacing:1px;margin-bottom:.8rem;">Data Pendaftar</div>
            <div style="display:grid;grid-template-columns:1fr 1fr;gap:.6rem;font-size:.83rem;">
              ${[['Nomor Daftar',`<code style="background:var(--hijau-terang);color:var(--hijau-tua);padding:2px 8px;border-radius:6px;font-size:.78rem;">${data.no_daftar||'—'}</code>`],['Nama',data.nama_lengkap||'—'],['Program',data.nama_program||'—'],['Gelombang',data.gelombang||'—']].map(([k,v])=>`
              <div style="padding:.6rem .8rem;background:var(--bg-light);border-radius:8px;">
                <div style="font-size:.68rem;color:var(--abu);font-weight:700;margin-bottom:2px;">${k}</div>
                <div style="font-weight:700;color:var(--teks-gelap);">${v}</div>
              </div>`).join('')}
            </div>
          </div>
          <!-- Progress tahapan -->
          <div style="padding:1.5rem 2rem;border-bottom:1px solid rgba(0,0,0,.05);">
            <div style="font-size:.72rem;font-weight:800;color:var(--abu);text-transform:uppercase;letter-spacing:1px;margin-bottom:.8rem;">Progres Seleksi</div>
            ${stepsHTML}
          </div>
          ${data.catatan_admin?`
          <div style="padding:1rem 2rem;border-bottom:1px solid rgba(0,0,0,.05);background:var(--biru-terang);">
            <div style="font-size:.8rem;"><i class="bi bi-chat-text me-2" style="color:var(--biru);"></i><strong>Catatan Admin:</strong> ${data.catatan_admin}</div>
          </div>`:''}
          <!-- Actions -->
          <div style="padding:1.2rem 2rem;display:flex;gap:.7rem;flex-wrap:wrap;">
            <a href="/kartu/${data.no_daftar}" target="_blank" class="btn-emas" style="font-size:.8rem;padding:.5rem 1.2rem;">
              <i class="bi bi-download"></i> Download Kartu PDF
            </a>
            <a href="https://wa.me/6281234567890?text=Halo%20PeTIK%20II,%20saya%20pendaftar%20dengan%20nomor%20${data.no_daftar}" target="_blank" class="btn-hijau" style="font-size:.8rem;padding:.5rem 1.2rem;">
              <i class="bi bi-whatsapp"></i> Tanya via WhatsApp
            </a>
            <button onclick="document.getElementById('result-status').innerHTML='';document.getElementById('inputNoDaftar').value='';document.getElementById('inputNoDaftar').focus();" style="background:var(--bg-light);border:1px solid var(--abu-mid);border-radius:30px;padding:.5rem 1.2rem;font-size:.8rem;font-weight:600;cursor:pointer;transition:var(--t-fast);">
              <i class="bi bi-arrow-left me-1"></i>Cek Nomor Lain
            </button>
          </div>
        </div>`;
    } catch(err){
      result.innerHTML=`
        <div style="background:white;border-radius:var(--radius-xl);padding:2rem;box-shadow:var(--bayangan);margin-top:.5rem;text-align:center;">
          <i class="bi bi-wifi-off" style="font-size:2.5rem;color:var(--abu);display:block;margin-bottom:.8rem;opacity:.4;"></i>
          <h6 style="font-weight:800;">Koneksi Bermasalah</h6>
          <p style="font-size:.83rem;color:var(--abu);">Pastikan server Flask sudah berjalan, lalu coba lagi.</p>
          <code style="font-size:.72rem;background:var(--bg-light);padding:.4rem .8rem;border-radius:8px;display:inline-block;margin-top:.5rem;">python app.py</code>
        </div>`;
    }
  });
}

// ── CHARTS ─────────────────────────────────────────────────────
function initCharts() {
  const defaults={responsive:true,plugins:{legend:{labels:{font:{family:'Plus Jakarta Sans',size:11}}}}};
  const dCtx=document.getElementById('chartAlumniStatus');
  if(dCtx&&window.Chart) new Chart(dCtx,{type:'doughnut',data:{labels:['Bekerja IT','Lanjut Kuliah','Wirausaha','Lainnya'],datasets:[{data:[70,15,10,5],backgroundColor:['#2E7D32','#1565C0','#F9A825','#9E9E9E'],borderWidth:0,hoverOffset:8}]},options:{...defaults,cutout:'68%'}});
  const bCtx=document.getElementById('chartPendaftaran');
  if(bCtx&&window.Chart) new Chart(bCtx,{type:'bar',data:{labels:['Jan','Feb','Mar','Apr','Mei','Jun','Jul','Agu','Sep','Okt','Nov','Des'],datasets:[{label:'Pendaftar',data:window._chartPendaftaran||[8,12,5,15,20,18,10,22,14,19,11,7],backgroundColor:'rgba(46,125,50,.75)',borderRadius:8,borderSkipped:false}]},options:{...defaults,plugins:{legend:{display:false}},scales:{y:{beginAtZero:true,grid:{color:'rgba(0,0,0,.04)'}},x:{grid:{display:false}}}}});
  const lCtx=document.getElementById('chartVisitor');
  if(lCtx&&window.Chart) new Chart(lCtx,{type:'line',data:{labels:['Jan','Feb','Mar','Apr','Mei','Jun','Jul','Agu','Sep','Okt','Nov','Des'],datasets:[{label:'Pengunjung',data:window._chartVisitor||[120,145,98,201,178,220,155,189,240,210,175,290],borderColor:'#1565C0',backgroundColor:'rgba(21,101,192,.08)',tension:.4,fill:true,pointBackgroundColor:'#1565C0',pointRadius:4}]},options:{...defaults,plugins:{legend:{display:false}},scales:{y:{beginAtZero:true},x:{grid:{display:false}}}}});
  const sCtx=document.getElementById('chartStatusPendaftaran');
  if(sCtx&&window.Chart){const sd=window._statusData||{pending:5,proses:3,diterima:10,ditolak:2};new Chart(sCtx,{type:'pie',data:{labels:['Pending','Proses','Diterima','Ditolak'],datasets:[{data:[sd.pending||0,sd.proses||0,sd.diterima||0,sd.ditolak||0],backgroundColor:['#F9A825','#1565C0','#2E7D32','#C62828'],borderWidth:0}]},options:{...defaults}});}
}

// ── TOAST ──────────────────────────────────────────────────────
function showToast(msg,type='success'){
  const c=document.getElementById('toast-container')||document.body.appendChild(Object.assign(document.createElement('div'),{id:'toast-container',style:'position:fixed;top:80px;right:20px;z-index:9999;display:flex;flex-direction:column;gap:8px;'}));
  const t=document.createElement('div');
  t.style.cssText=`background:${type==='success'?'var(--hijau)':type==='error'?'#C62828':'#1565C0'};color:white;padding:.85rem 1.5rem;border-radius:14px;font-size:.85rem;font-weight:600;box-shadow:0 8px 25px rgba(0,0,0,.2);animation:slideRight .4s ease;max-width:320px;`;
  t.innerHTML=`<i class="bi bi-${type==='success'?'check-circle':'info-circle'} me-2"></i>${msg}`;
  c.appendChild(t);
  setTimeout(()=>{t.style.opacity='0';t.style.transform='translateX(100%)';t.style.transition='all .4s';setTimeout(()=>t.remove(),400);},4000);
}

// ── SMOOTH SCROLL ──────────────────────────────────────────────
function initSmoothScroll() {
  document.querySelectorAll('a[href^="#"]').forEach(a=>{
    a.addEventListener('click',e=>{
      const t=document.querySelector(a.getAttribute('href'));
      if(t){e.preventDefault();t.scrollIntoView({behavior:'smooth',block:'start'});}
    });
  });
}

// ── FORM VALIDATION ────────────────────────────────────────────
function initFormValidation() {
  document.querySelectorAll('form.needs-validation').forEach(f=>{
    f.addEventListener('submit',e=>{
      if(!f.checkValidity()){e.preventDefault();e.stopPropagation();}
      f.classList.add('was-validated');
    });
  });
}

// ── INIT ALL ───────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded',()=>{
  DarkMode.init();

  // Dark mode toggle handled via DarkMode.toggle() in base.html
  initCursor();
  initLoader();
  initScrollProgress();
  initNavbar();
  initScrollReveal();
  initCounters();
  initTyping();
  initBackToTop();
  initCountdown();
  initTestiParallax();
  initAlerts();
  initFilters();
  initAdminSidebar();
  initParticles();
  initParallax();
  initStatusTracker();
  initSmoothScroll();
  initFormValidation();
  console.log('%c✅ PeTIK II Jombang v3.0 PREMIUM loaded!','color:#2E7D32;font-weight:bold;font-size:14px;background:#E8F5E9;padding:4px 10px;border-radius:6px;');
});

/* ══════════════════════════════════════════════════════════════
   HERO FLOATING PARTICLES
   ══════════════════════════════════════════════════════════════ */
function initHeroParticles() {
  const hero = document.querySelector('.video-hero-section');
  if (!hero) return;
  const count = 18;
  for (let i = 0; i < count; i++) {
    const p = document.createElement('div');
    p.className = 'hero-particle';
    const size = Math.random() * 5 + 2;
    p.style.cssText = `
      width:${size}px; height:${size}px;
      left:${Math.random()*100}%;
      animation-duration:${8 + Math.random()*12}s;
      animation-delay:${Math.random()*10}s;
      opacity:${Math.random()*.3};
      background:${Math.random()>.5 ? 'rgba(249,168,37,.2)' : 'rgba(46,125,50,.2)'};
    `;
    hero.appendChild(p);
  }
}

/* ══════════════════════════════════════════════════════════════
   STAT SECTION FLOATING NUMBERS BACKGROUND
   ══════════════════════════════════════════════════════════════ */
function initStatFloatingNums() {
  const section = document.querySelector('.stat-section');
  if (!section) return;
  const dots = section.querySelector('.stat-bg-dots');
  if (!dots) return;

  const nums = ['89%','320+','45+','12','100%','27','✓','∞','IT','PLN'];
  const colors = ['rgba(249,168,37,.08)','rgba(46,125,50,.07)','rgba(255,255,255,.05)'];

  for (let i = 0; i < 20; i++) {
    const el = document.createElement('div');
    el.className = 'stat-float-num';
    el.textContent = nums[Math.floor(Math.random() * nums.length)];
    const size = 14 + Math.random() * 28;
    el.style.cssText = `
      left:${Math.random()*95}%;
      top:${Math.random()*90}%;
      font-size:${size}px;
      color:${colors[Math.floor(Math.random()*colors.length)]};
      animation-duration:${5 + Math.random()*6}s;
      animation-delay:${Math.random()*5}s;
    `;
    dots.appendChild(el);
  }
}

/* ══════════════════════════════════════════════════════════════
   STAT CARD STAGGERED ENTRANCE via IntersectionObserver
   ══════════════════════════════════════════════════════════════ */
function initStatEntrance() {
  const titleEl = document.querySelector('.stat-title-reveal');
  const cards   = document.querySelectorAll('.stat-card-new.reveal');
  if (!cards.length) return;

  const obs = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        entry.target.classList.add('visible');
        obs.unobserve(entry.target);
      }
    });
  }, { threshold: 0.15, rootMargin: '0px 0px -40px 0px' });

  if (titleEl) obs.observe(titleEl);
  cards.forEach(c => obs.observe(c));
}

/* ══════════════════════════════════════════════════════════════
   HERO TITLE SCRAMBLE on load
   ══════════════════════════════════════════════════════════════ */
function initHeroScramble() {
  const words = document.querySelectorAll('.hero-title .word');
  if (!words.length) return;
  // Words already animate via CSS, tapi kita bisa tambah
  // subtle text shimmer saat hover hero
  const hero = document.querySelector('.video-hero-section');
  if (!hero) return;
}

/* ══════════════════════════════════════════════════════════════
   HERO COUNTDOWN TIMER
   ══════════════════════════════════════════════════════════════ */
function initCountdown() {
  const el = document.getElementById('hero-countdown');
  if (!el) return;

  const deadlineStr = el.dataset.deadline;
  if (!deadlineStr) return;

  // Parse tanggal — set ke akhir hari (23:59:59) timezone lokal
  const deadline = new Date(deadlineStr + 'T23:59:59');

  const elHari  = document.getElementById('cd-hari');
  const elJam   = document.getElementById('cd-jam');
  const elMenit = document.getElementById('cd-menit');
  const elDetik = document.getElementById('cd-detik');

  if (!elHari || !elJam || !elMenit || !elDetik) return;

  function pad(n) { return String(Math.max(0, Math.floor(n))).padStart(2, '0'); }

  function tick() {
    const now  = new Date();
    const diff = deadline - now;

    if (diff <= 0) {
      // Waktu habis — semua 00
      elHari.textContent  = '00';
      elJam.textContent   = '00';
      elMenit.textContent = '00';
      elDetik.textContent = '00';
      // Ubah label jadi "Pendaftaran Ditutup"
      const label = el.querySelector('.countdown-label');
      if (label) label.innerHTML = '<span style="color:#ef4444;font-weight:800;">⚠ Pendaftaran Telah Ditutup</span>';
      return;
    }

    const totalDetik = Math.floor(diff / 1000);
    const hari  = Math.floor(totalDetik / 86400);
    const jam   = Math.floor((totalDetik % 86400) / 3600);
    const menit = Math.floor((totalDetik % 3600) / 60);
    const detik = totalDetik % 60;

    elHari.textContent  = pad(hari);
    elJam.textContent   = pad(jam);
    elMenit.textContent = pad(menit);
    elDetik.textContent = pad(detik);

    // Animasi detik flip
    elDetik.style.transform = 'scale(1.15)';
    elDetik.style.color = '#FFD54F';
    setTimeout(() => {
      elDetik.style.transform = '';
      elDetik.style.color = '';
    }, 200);
  }

  tick(); // langsung jalankan sekali
  setInterval(tick, 1000);
}

/* ══════════════════════════════════════════════════════════════
   VIDEO PROFIL — Lazy load iframe saat klik play
   ══════════════════════════════════════════════════════════════ */
function vpPlay() {
  const thumb  = document.getElementById('vp-thumb');
  const iframe = document.getElementById('vp-iframe');
  if (!thumb || !iframe) return;

  // Set src dari data-src (lazy load)
  iframe.src = iframe.dataset.src;
  // Tampilkan iframe
  iframe.classList.add('playing');

  // Fade out thumbnail
  thumb.style.transition = 'opacity .35s ease';
  thumb.style.opacity = '0';
  setTimeout(() => {
    thumb.style.display = 'none';
  }, 350);
}
// Backward compat
function playVideo() { vpPlay(); }

/* ══════════════════════════════════════════════════════════════
   PARALLAX — Testimoni background
   ══════════════════════════════════════════════════════════════ */
function initTestiParallax() {
  const img = document.querySelector('.testi-bg-img');
  if (!img) return;
  img.classList.add('parallax');

  let ticking = false;
  window.addEventListener('scroll', () => {
    if (ticking) return;
    requestAnimationFrame(() => {
      const section = document.querySelector('.testi-section');
      if (!section) return;
      const rect   = section.getBoundingClientRect();
      const vh     = window.innerHeight;
      // Hanya aktif saat section visible
      if (rect.bottom < 0 || rect.top > vh) { ticking = false; return; }
      const progress = (vh - rect.top) / (vh + rect.height);
      const shift    = (progress - 0.5) * 60; // max 30px up/down
      img.style.transform = `scale(1.12) translateY(${shift}px)`;
      ticking = false;
    });
    ticking = true;
  }, { passive: true });
}