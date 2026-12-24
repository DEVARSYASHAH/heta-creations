(() => {
  const $ = (s, r = document) => r.querySelector(s);
  // scroll progress
  const bar = $('#progress');
  const prog = () => { const h = document.documentElement; const m = h.scrollHeight - h.clientHeight;
    bar.style.transform = `scaleX(${m > 0 ? h.scrollTop / m : 0})`; };
  addEventListener('scroll', prog, { passive: true }); prog();
  // images already cached
  document.querySelectorAll('.img img').forEach(i => { if (i.complete && i.naturalWidth) i.classList.add('loaded'); });
  // mobile menu
  const burger = $('#burger'), menu = $('#mmenu');
  burger?.addEventListener('click', () => {
    const o = !menu.classList.contains('open');
    menu.classList.toggle('open', o); burger.classList.toggle('open', o);
    document.body.style.overflow = o ? 'hidden' : '';
  });
  // copy email
  const toast = $('#toast'); let t;
  document.addEventListener('click', async e => {
    const b = e.target.closest('.copy-mail'); if (!b) return;
    try { await navigator.clipboard.writeText(b.dataset.email); } catch (_) {
      const x = document.createElement('textarea'); x.value = b.dataset.email; document.body.append(x); x.select();
      document.execCommand('copy'); x.remove();
    }
    toast.classList.add('show'); clearTimeout(t); t = setTimeout(() => toast.classList.remove('show'), 2200);
  });
  // springy cursor
  const dot = $('#cursor');
  if (!matchMedia('(hover:hover) and (pointer:fine)').matches || matchMedia('(prefers-reduced-motion:reduce)').matches) return;
  let tx = innerWidth / 2, ty = innerHeight / 2, x = tx, y = ty, vx = 0, vy = 0, s = 1, vs = 0, ts = 1;
  addEventListener('mousemove', e => { tx = e.clientX; ty = e.clientY; dot.style.opacity = 1; });
  document.addEventListener('mouseleave', () => dot.style.opacity = 0);
  document.addEventListener('mouseover', e => {
    const big = e.target.closest('a,button'); ts = big ? 4 : 1;
    dot.style.background = big ? 'rgba(42,33,26,.16)' : '#2a211a';
  });
  (function loop() {
    vx += (tx - x) * 0.16; vy += (ty - y) * 0.16; vx *= 0.68; vy *= 0.68; x += vx; y += vy;
    vs += (ts - s) * 0.18; vs *= 0.7; s += vs;
    dot.style.transform = `translate(${x}px,${y}px) scale(${s})`;
    requestAnimationFrame(loop);
  })();
})();
