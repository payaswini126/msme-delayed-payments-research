/* Paid Late, Paid Less: interactions (plain JS + Lenis + Motion from CDN). */
(() => {
  const root = document.documentElement;
  root.classList.add('js');
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* Lenis smooth scroll */
  let lenis = null;
  function startLenis() {
    if (reduce || !window.Lenis || lenis) return;
    lenis = new window.Lenis({ duration: 1.15, easing: t => 1 - Math.pow(1 - t, 4), smoothWheel: true });
    const raf = t => { lenis.raf(t); requestAnimationFrame(raf); };
    requestAnimationFrame(raf);
    document.querySelectorAll('a[href^="#"], a[href^="/#"]').forEach(a => a.addEventListener('click', e => {
      const id = a.getAttribute('href').replace('/', '');
      const el = id.length > 1 && document.querySelector(id);
      if (el && location.pathname === '/') { e.preventDefault(); lenis.scrollTo(el, { offset: -80 }); }
    }));
  }

  /* frosted nav shrinks on scroll */
  const nav = document.getElementById('nav');
  const onScroll = () => nav && nav.classList.toggle('shrink', scrollY > 40);
  addEventListener('scroll', onScroll, { passive: true }); onScroll();

  /* appear-on-scroll: fade + rise + blur, clip-path wipes, bars draw in, count-up (after Magic UI Number Ticker, MIT) */
  const fmt = n => Math.round(n).toLocaleString('en-IN');
  function countUp(el) {
    const to = parseFloat(String(el.dataset.to).replace(/,/g, '')); if (isNaN(to)) return;
    if (reduce) { el.textContent = fmt(to); return; }
    const t0 = performance.now(), d = 1400;
    const step = t => { const k = Math.min(1, (t - t0) / d); el.textContent = fmt(to * (1 - Math.pow(1 - k, 3))); if (k < 1) requestAnimationFrame(step); };
    requestAnimationFrame(step);
  }
  const io = new IntersectionObserver(entries => entries.forEach(e => {
    if (!e.isIntersecting) return;
    const el = e.target; io.unobserve(el);
    const delay = el.classList.contains('rise') ? (Array.from(el.parentNode.children).filter(c => c.classList.contains('rise')).indexOf(el) % 6) * 90 : 0;
    setTimeout(() => { el.classList.add('in'); el.querySelectorAll && el.querySelectorAll('.count').forEach(countUp); }, reduce ? 0 : delay);
  }), { threshold: 0.15, rootMargin: '0px 0px -40px 0px' });
  document.querySelectorAll('.rise, .bar').forEach(el => io.observe(el));
  /* clip-path wipes: observe the parent (a fully clipped element can report zero intersection) */
  const wio = new IntersectionObserver(entries => entries.forEach(e => {
    if (!e.isIntersecting) return; wio.unobserve(e.target);
    e.target.querySelectorAll(':scope > .wipe').forEach(w => w.classList.add('in'));
  }), { threshold: 0, rootMargin: '0px 0px -60px 0px' });
  new Set(Array.from(document.querySelectorAll('.wipe'), w => w.parentElement)).forEach(p => wio.observe(p));

  /* hover tilt on tiles via Motion (spring) when available */
  function motionHover() {
    if (reduce || !window.Motion) return;
    const { animate } = window.Motion;
    document.querySelectorAll('.btn').forEach(b => {
      b.addEventListener('pointermove', e => { const r = b.getBoundingClientRect(); animate(b, { x: (e.clientX - r.left - r.width / 2) * 0.12, y: (e.clientY - r.top - r.height / 2) * 0.18 }, { type: 'spring', stiffness: 300, damping: 20 }); });
      b.addEventListener('pointerleave', () => animate(b, { x: 0, y: 0 }, { type: 'spring', stiffness: 300, damping: 18 }));
    });
  }

  const vt = fn => (document.startViewTransition && !reduce) ? document.startViewTransition(fn) : fn();

  /* funnel pill toggle with sliding indicator */
  const tg = document.querySelector('#funnel .toggle');
  if (tg) {
    const ind = tg.querySelector('.ind'), btns = tg.querySelectorAll('button');
    const place = b => { ind.style.width = b.offsetWidth + 'px'; ind.style.transform = `translateX(${b.offsetLeft - 4}px)`; };
    place(btns[0]); addEventListener('resize', () => place(tg.querySelector('[aria-pressed=true]')));
    btns.forEach(b => b.addEventListener('click', () => {
      btns.forEach(x => x.setAttribute('aria-pressed', x === b)); place(b);
      const m = b.dataset.mode;
      document.querySelectorAll('#funnelBars .frow').forEach(r => {
        const i = r.querySelector('i'), v = r.querySelector('.val');
        i.style.setProperty('--w', i.dataset[m]); v.textContent = v.dataset[m];
      });
    }));
  }

  /* state cluster filter with View Transitions */
  const chips = document.querySelectorAll('#states .chip');
  chips.forEach(c => c.addEventListener('click', () => vt(() => {
    chips.forEach(x => x.setAttribute('aria-pressed', x === c));
    const f = c.dataset.f;
    document.querySelectorAll('#slist .srow').forEach(r => { r.hidden = !(f === 'all' || r.dataset.cluster === f); });
  })));

  /* s.16 interest calculator */
  const amt = document.getElementById('amt'), days = document.getElementById('days'), rate = document.getElementById('rate');
  if (amt) {
    const out = document.getElementById('calcRes'), sub = document.getElementById('calcSub'), dOut = document.getElementById('daysOut');
    const calc = () => {
      const P = Math.max(0, +amt.value || 0), d = +days.value, br = Math.max(0, +rate.value || 0);
      const m = d / 30.4375, i = 3 * br / 100 / 12;
      const interest = P * (Math.pow(1 + i, m) - 1);
      dOut.textContent = d;
      out.textContent = '₹' + fmt(interest);
      sub.textContent = `on top of ₹${fmt(P)}, after ${d} days late at ${(3 * br).toFixed(2)}% a year (compounded monthly).`;
    };
    [amt, days, rate].forEach(x => x.addEventListener('input', calc)); calc();
  }

  /* hero: interactive invoice field (canvas). Coins = claims, coloured by outcome share; cursor repels, drag flings, scroll stirs. */
  const cv = document.getElementById('field');
  if (cv) {
    const ctx = cv.getContext('2d');
    const cols = [['#F26B5B', .32], ['#BDEFD5', .09], ['#A99BF0', .26], ['#F9D65C', .20], ['#F7A8D8', .13]];
    let W, H, dpr, P = [], mouse = { x: -999, y: -999, down: false, px: 0, py: 0 }, freed = 0, scrollV = 0, lastY = scrollY, vis = true;
    const freedEl = document.getElementById('freed');
    const pick = () => { let r = Math.random(), a = 0; for (const [c, w] of cols) { a += w; if (r < a) return c; } return cols[0][0]; };
    function size() {
      dpr = Math.min(2, devicePixelRatio || 1); W = cv.clientWidth; H = cv.clientHeight;
      cv.width = W * dpr; cv.height = H * dpr; ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      const n = Math.round(Math.min(150, W * H / 9000));
      P = Array.from({ length: n }, () => spawn(true));
    }
    const well = () => ({ x: W * (W < 700 ? .62 : .8), y: H * (W < 700 ? .2 : .46) });
    function spawn(init) {
      const w = well(), a = Math.random() * Math.PI * 2, r = init ? 40 + Math.random() * Math.min(W, H) * .34 : Math.max(W, H) * .6;
      return { x: w.x + Math.cos(a) * r, y: w.y + Math.sin(a) * r, vx: 0, vy: 0, s: 7 + Math.random() * 9, c: pick(), rot: Math.random() * 6, free: false };
    }
    addEventListener('resize', size); size();
    cv.addEventListener('pointermove', e => { const r = cv.getBoundingClientRect(); mouse.px = mouse.x; mouse.py = mouse.y; mouse.x = e.clientX - r.left; mouse.y = e.clientY - r.top; });
    cv.addEventListener('pointerdown', () => mouse.down = true);
    addEventListener('pointerup', () => mouse.down = false);
    cv.addEventListener('pointerleave', () => { mouse.x = mouse.y = -999; });
    addEventListener('scroll', () => { scrollV += (scrollY - lastY) * .02; lastY = scrollY; }, { passive: true });
    new IntersectionObserver(([e]) => vis = e.isIntersecting).observe(cv);
    function tick() {
      if (vis) {
        ctx.clearRect(0, 0, W, H);
        const w = well();
        ctx.save(); ctx.strokeStyle = 'rgba(21,19,31,.25)'; ctx.setLineDash([4, 8]);
        [60, 120, 190].forEach(r => { ctx.beginPath(); ctx.arc(w.x, w.y, r, 0, 7); ctx.stroke(); }); ctx.restore();
        if (W >= 700) { ctx.font = '600 11px "JetBrains Mono", monospace'; ctx.fillStyle = 'rgba(21,19,31,.75)'; ctx.fillText('BACKLOG · ₹20,029 CR', w.x - 70, w.y + 4); }
        for (const p of P) {
          const dx = w.x - p.x, dy = w.y - p.y, d = Math.hypot(dx, dy) + .01;
          if (!p.free) { p.vx += dx / d * .06 - dy / d * (.05 + scrollV * .02); p.vy += dy / d * .06 + dx / d * (.05 + scrollV * .02); }
          else { p.vy -= .12; }
          const mx = p.x - mouse.x, my = p.y - mouse.y, md = Math.hypot(mx, my);
          if (md < 110) {
            const f = (110 - md) / 110;
            p.vx += mx / md * f * 1.6; p.vy += my / md * f * 1.6;
            if (mouse.down) { p.vx += (mouse.x - mouse.px) * .25; p.vy += (mouse.y - mouse.py) * .25; if (!p.free && d > 150) { p.free = true; freed++; freedEl && (freedEl.textContent = 'Invoices freed: ' + freed); } }
          }
          p.vx *= .94; p.vy *= .94; p.x += p.vx; p.y += p.vy; p.rot += p.vx * .02;
          if (p.y < -40 || p.x < -60 || p.x > W + 60 || p.y > H + 60) Object.assign(p, spawn(false));
          ctx.save(); ctx.translate(p.x, p.y); ctx.rotate(p.rot);
          ctx.fillStyle = p.c; ctx.strokeStyle = '#15131F'; ctx.lineWidth = 1.6;
          ctx.beginPath(); ctx.roundRect(-p.s, -p.s * .7, p.s * 2, p.s * 1.4, 4); ctx.fill(); ctx.stroke();
          ctx.fillStyle = '#15131F'; ctx.font = `700 ${p.s}px "Space Grotesk", sans-serif`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('₹', 0, 1);
          ctx.restore();
        }
        scrollV *= .95;
      }
      if (!reduce) requestAnimationFrame(tick);
    }
    tick();
  }

  addEventListener('load', () => { startLenis(); motionHover(); });
})();
