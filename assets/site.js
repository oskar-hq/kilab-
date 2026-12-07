// Ylva Labs – Stilvariante „Öl“: intro, scroll depth, reveals, count-up and the enquiry quiz.
{
  const root = document.documentElement;
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;

  // Intro: the painting opens from an arch to the full stage once it has loaded
  const paint = document.querySelector('.hero-paint');
  const start = () => {
    root.classList.add('ready');
    setTimeout(() => paint && paint.classList.add('drift'), 2800);
  };
  const pic = new Image();
  pic.onload = pic.onerror = () => requestAnimationFrame(start);
  pic.src = 'assets/img/hero-ruisdael.webp';
  setTimeout(start, 2500); // never wait forever

  // Reveal on scroll
  const io = new IntersectionObserver(es => es.forEach(e => {
    if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); }
  }), { rootMargin: '0px 0px -10% 0px' });
  document.querySelectorAll('.rv').forEach(el => io.observe(el));

  // Count-up for the figures
  const fmt = n => n.toLocaleString('de-DE');
  const counter = new IntersectionObserver(es => es.forEach(e => {
    if (!e.isIntersecting) return;
    counter.unobserve(e.target);
    const el = e.target, to = +el.dataset.count, suf = el.dataset.suffix || '';
    if (calm) { el.textContent = fmt(to) + suf; return; }
    const t0 = performance.now(), dur = 1600;
    const step = t => {
      const p = Math.min(1, (t - t0) / dur), k = 1 - (1 - p) ** 3;
      el.textContent = fmt(Math.round(to * k)) + suf;
      if (p < 1) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  }), { threshold: .6 });
  document.querySelectorAll('[data-count]').forEach(el => counter.observe(el));

  // Eigene Zahlen live aus dem Outreach-Cockpit (07.12.): alle 14 Tage ein neuer Stand, veröffentlicht werden nur
  // Verbesserungen. Antwortet das Cockpit nicht (oder ist das Veröffentlichen aus), bleiben die festen Werte stehen.
  const live = document.querySelector('[data-live-stats]');
  if (live && window.fetch && window.AbortController) {
    const ctl = new AbortController();
    setTimeout(() => ctl.abort(), 5000);
    const slot = name => live.querySelector(`[data-live="${name}"]`);
    const num = (name, value, suffix) => {
      const el = slot(name);
      if (!el || !Number.isFinite(value)) return;
      el.dataset.count = String(value);
      el.textContent = fmt(value) + suffix;
    };
    const text = (name, value) => { const el = slot(name); if (el) el.textContent = value; };
    const day = ms => new Date(ms).toLocaleDateString('de-DE', { day: 'numeric', month: 'long', year: 'numeric' });
    const month = iso => new Date(`${iso}T12:00:00`).toLocaleDateString('de-DE', { month: 'long', year: 'numeric' });
    fetch('https://system.ylvalabs.de/api/public/stats', { signal: ctl.signal, credentials: 'omit' })
      .then(r => (r.ok ? r.json() : null))
      .then(s => {
        if (!s || !s.updatedAt) return;
        if (s.acceptRate) {
          num('acceptRate', s.acceptRate.percent, ' %');
          text('acceptText', `${fmt(s.acceptRate.count)} von ${fmt(s.acceptRate.of)} angefragten Entscheidern haben die Anfrage angenommen.`);
        }
        if (s.replyRate) {
          num('replyRate', s.replyRate.percent, ' %');
          text('replyText', `${fmt(s.replyRate.count)} Antworten auf ${fmt(s.replyRate.of)} persönliche Erstnachrichten.`);
        }
        if (s.meetings && s.replies) {
          num('meetings', s.meetings.value, '');
          text('meetingsText', `aus ${fmt(s.replies.value)} Antworten${s.since ? ` seit ${month(s.since)}` : ''}.`);
        }
        text('stand', `Stand ${day(s.updatedAt)}.`);
      })
      .catch(() => {});
  }

  // Scroll depth: the hero painting sinks back, the niche sky drifts, the ruin rises
  const heroCopy = document.querySelector('.hero-copy');
  const nicheBg = document.querySelector('.niche .bg');
  const niche = document.querySelector('.niche');
  const ruin = document.querySelector('.ruin');
  let ticking = false;
  const onScroll = () => {
    ticking = false;
    const y = scrollY, h = innerHeight;
    if (y < h * 1.2) {
      const p = y / h;
      paint.style.transform = `translateY(${p * 18}%) scale(${1.02 + p * .08})`;
      heroCopy.style.transform = `translateY(${p * -60}px)`;
      heroCopy.style.opacity = String(Math.max(0, 1 - p * 1.4));
    }
    if (niche) {
      const r = niche.getBoundingClientRect(), q = (r.top + r.height / 2 - h / 2) / h;
      nicheBg.style.transform = `translateY(${q * 40}px) scale(1.05)`;
    }
    if (ruin) {
      const r = ruin.getBoundingClientRect(), q = Math.max(0, Math.min(1, (h - r.top) / (h + r.height)));
      ruin.style.backgroundPosition = `50% ${100 - q * 20}%`;
    }
  };
  if (!calm) addEventListener('scroll', () => { if (!ticking) { ticking = true; requestAnimationFrame(onScroll); } }, { passive: true });

  // ---------- quiz ----------
  const dlg = document.getElementById('quiz');
  const form = document.getElementById('q-form');
  const steps = [...form.querySelectorAll('.q-step')];
  const questions = steps.length - 1; // the last one is the summary
  const roman = ['I.', 'II.', 'III.', 'IV.', 'V.', 'VI.'];
  const $ = id => document.getElementById(id);
  let at = 0, text = '';
  const objs = [...dlg.querySelectorAll('.q-obj')];
  const caps = ['Erzählt uns, was ihr sucht.', 'Und kurz, wer ihr seid.', 'Wir passen den Aufwand an euch an.',
    'Sagt uns, wen ihr erreichen wollt.', 'Nur noch, wie wir euch erreichen.', 'Danke. Den Rest erledigen wir.'];

  const show = i => {
    at = i;
    steps.forEach((s, k) => s.classList.toggle('on', k === i));
    const done = i === questions;
    $('q-step-no').textContent = done ? '✓' : roman[i];
    $('q-count').textContent = done ? 'Fertig' : `Frage ${i + 1} von ${questions}`;
    $('q-bar').style.width = `${(done ? 1 : i / questions) * 100}%`;
    $('q-back').style.visibility = i > 0 && !done ? 'visible' : 'hidden';
    $('q-nav').style.display = done ? 'none' : '';
    $('q-next').textContent = i === questions - 1 ? 'Anfrage fertigstellen →' : 'Weiter →';
    $('q-err').textContent = '';
    objs.forEach((o, k) => o.classList.toggle('on', k === i));
    $('q-cap').textContent = caps[i];
    const first = steps[i].querySelector('input, a.btn');
    if (first && matchMedia('(pointer:fine)').matches) first.focus({ preventScroll: true });
  };

  const valuesOf = step => {
    const out = [];
    step.querySelectorAll('input:checked').forEach(x => out.push(x.value));
    step.querySelectorAll('input[type=text]:not([name=name]):not([name=firma])').forEach(x => { if (x.value.trim() && x.name === 'ziel_text') out.push(x.value.trim()); });
    return out;
  };

  const check = () => {
    const s = steps[at];
    if (at < questions - 1) {
      if (s.querySelector('[data-single]') && !s.querySelector('input:checked')) return 'Bitte wählt eine Antwort.';
      if (!valuesOf(s).length) return 'Bitte wählt mindestens eine Antwort.';
      return '';
    }
    const f = form.elements;
    if (!f.name.value.trim()) return 'Wie dürfen wir euch ansprechen?';
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(f.email.value.trim())) return 'Bitte eine gültige E-Mail-Adresse eintragen.';
    return '';
  };

  const summary = () => {
    const f = form.elements, lines = ['Hallo Ylva Labs,', '', 'hier unsere Kurzanfrage:', ''];
    steps.slice(0, questions - 1).forEach(s => lines.push(`${s.dataset.name}: ${valuesOf(s).join(', ')}`));
    lines.push('', `Name: ${f.name.value.trim()}`);
    if (f.firma.value.trim()) lines.push(`Firma: ${f.firma.value.trim()}`);
    lines.push(`E-Mail: ${f.email.value.trim()}`);
    if (f.tel.value.trim()) lines.push(`Telefon: ${f.tel.value.trim()}`);
    lines.push('', 'Wir freuen uns auf 15 Minuten am Telefon.');
    return lines.join('\n');
  };

  form.addEventListener('submit', e => {
    e.preventDefault();
    const err = check();
    if (err) { $('q-err').textContent = err; return; }
    if (at === questions - 1) {
      text = summary();
      $('q-sum').textContent = text;
      const to = document.body.dataset.contact;
      $('q-mail').href = `mailto:${to}?subject=${encodeURIComponent('Anfrage über ylvalabs.de')}&body=${encodeURIComponent(text)}`;
    }
    show(at + 1);
  });
  // a single-choice answer moves on by itself
  form.addEventListener('change', e => {
    if (e.target.type === 'radio') setTimeout(() => form.requestSubmit(), 260);
  });
  $('q-back').addEventListener('click', () => show(Math.max(0, at - 1)));
  $('q-copy').addEventListener('click', async () => {
    try { await navigator.clipboard.writeText(text); $('q-copied').textContent = 'Kopiert. Fügt den Text einfach in eine E-Mail an info@ylvalabs.de ein.'; }
    catch { $('q-copied').textContent = 'Kopieren ging nicht, bitte den Text oben markieren.'; }
  });

  const open = () => {
    if (at === questions) { form.reset(); show(0); } else show(at);
    dlg.showModal();
    document.body.classList.add('locked');
  };
  const close = () => dlg.close();
  dlg.addEventListener('close', () => document.body.classList.remove('locked'));
  dlg.addEventListener('click', e => { if (e.target === dlg) close(); });
  dlg.querySelector('[data-close]').addEventListener('click', close);
  document.querySelectorAll('[data-quiz]').forEach(b => b.addEventListener('click', open));
  if (location.hash === '#anfrage') open();
  show(0);
}
