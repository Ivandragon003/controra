// Navigazione su telefono e prenotazione di prova. Non parte nessun dato.
const $ = (s) => document.querySelector(s);
const apri = $('.apri-nav'), nav = $('#nav'), mostra = (v) => { nav.classList.toggle('aperta', v); apri.setAttribute('aria-expanded', v); };
apri.addEventListener('click', () => mostra(!nav.classList.contains('aperta')));
nav.addEventListener('click', (e) => e.target.closest('a') && mostra(false));
addEventListener('keydown', (e) => { if (e.key === 'Escape' && nav.classList.contains('aperta')) { mostra(false); apri.focus(); } });

const CHIUSO = 1, NOME_CHIUSO = 'lunedì';
const oggi = new Intl.DateTimeFormat('sv-SE', { timeZone: 'Europe/Rome' }).format(new Date());
const piu = (iso, n) => { const d = new Date(iso + 'T12:00Z'); d.setUTCDate(d.getUTCDate() + n); return d.toISOString().slice(0, 10); };
const giorno = (iso) => new Date(iso + 'T12:00Z').getUTCDay();
const f = $('#modulo'), data = f.elements.giorno, nome = f.elements.nome, err = $('#errore'), fatto = $('#fatto');
data.min = piu(oggi, 1); data.max = piu(oggi, 60); data.value = giorno(data.min) === CHIUSO ? piu(data.min, 1) : data.min;
f.addEventListener('submit', (e) => {
  e.preventDefault();
  const male = !data.value || data.value < data.min || data.value > data.max ? [data, 'Scegli un giorno da domani in poi, entro due mesi.'] : giorno(data.value) === CHIUSO ? [data, `Il ${NOME_CHIUSO} siamo chiusi. Scegli un altro giorno.`] : !nome.value.trim() ? [nome, 'Scrivi il nome per il tavolo.'] : null;
  for (const c of [data, nome]) c.setAttribute('aria-invalid', male?.[0] === c);
  err.textContent = male ? male[1] : ''; if (male) return male[0].focus();
  const g = new Intl.DateTimeFormat('it-IT', { weekday: 'long', day: 'numeric', month: 'long', timeZone: 'UTC' }).format(new Date(data.value + 'T12:00Z'));
  $('#riepilogo').textContent = `${g[0].toUpperCase()}${g.slice(1)} alle ${f.elements.ora.value}, tavolo per ${f.elements.persone.value} a nome ${nome.value.trim()}.`;
  f.hidden = true; fatto.hidden = false; fatto.focus();
});
$('#cambia').addEventListener('click', () => { fatto.hidden = true; f.hidden = false; data.focus(); });

const v = $('.apertura video'), stop = $('#ferma'); let fermo = matchMedia('(prefers-reduced-motion: reduce)').matches; const agg = () => { stop.textContent = fermo ? 'Avvia il video' : 'Ferma il video'; fermo ? v.pause() : v.play().catch(() => {}); };
stop.addEventListener('click', () => { fermo = !fermo; agg(); }); if (fermo) agg();
new IntersectionObserver(([e]) => { if (!fermo) e.isIntersecting ? v.play().catch(() => {}) : v.pause(); }).observe(v);

const testa = $('.testata'), piena = () => testa.classList.toggle('piena', scrollY > innerHeight * .75); addEventListener('scroll', piena, { passive: true }); piena();
