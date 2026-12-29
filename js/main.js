import { MOMENTI, momentoDi, PIATTI, MESI, STAGIONI, TAVOLI, CHIUSO } from './dati.js';

const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const el = (tag, props = {}, ...figli) => { const n = Object.assign(document.createElement(tag), props); n.append(...figli); return n; };
const fermo = matchMedia('(prefers-reduced-motion: reduce)').matches;
const hhmm = (h) => `${String(Math.floor(h) % 24).padStart(2, '0')}:${String(Math.round((h % 1) * 60)).padStart(2, '0')}`;

// L'ora di Napoli, ovunque si trovi chi guarda. ?ora=20.5 la forza, per le prove.
function adesso() {
  const parti = Object.fromEntries(new Intl.DateTimeFormat('en-GB', { timeZone: 'Europe/Rome', weekday: 'short', year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit', hourCycle: 'h23' }).formatToParts(new Date()).map((p) => [p.type, p.value]));
  const forzata = parseFloat(new URLSearchParams(location.search).get('ora'));
  return {
    h: Number.isFinite(forzata) ? forzata : +parti.hour + +parti.minute / 60,
    giorno: ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'].indexOf(parti.weekday),
    mese: +parti.month, data: `${parti.year}-${parti.month}-${parti.day}`,
  };
}
const ORA = adesso();
const aperto = ORA.giorno !== CHIUSO && ORA.h >= 12;

/* ---------- navigazione su telefono ---------- */
const apri = $('.apri-nav'), nav = $('#nav');
const chiudiNav = () => { nav.classList.remove('aperta'); apri.setAttribute('aria-expanded', 'false'); };
apri.addEventListener('click', () => { const s = nav.classList.toggle('aperta'); apri.setAttribute('aria-expanded', s); });
nav.addEventListener('click', (e) => e.target.closest('a') && chiudiNav());
addEventListener('keydown', (e) => { if (e.key === 'Escape' && nav.classList.contains('aperta')) { chiudiNav(); apri.focus(); } });

/* ---------- la luce segue l'ora ---------- */
const passo = (a, b, v) => { const t = Math.min(1, Math.max(0, (v - a) / (b - a))); return t * t * (3 - 2 * t); };
const foto = { controra: $('[data-luce=controra]'), sera: $('[data-luce=sera]') };
const cursore = $('#ora');
function luce(h, conPiatto = true) {
  foto.controra.style.opacity = passo(13.75, 16, h);
  foto.sera.style.opacity = passo(18, 20.25, h);
  const m = momentoDi(Math.min(h, 23.9));
  $('#ora-testo').textContent = `Ore ${hhmm(h)}`; $('#ora-nome').textContent = m;
  cursore.setAttribute('aria-valuetext', `${hhmm(h)}, ${m}`);
  cursore.style.setProperty('--p', `${((h - 12) / 12) * 100}%`);
  if (conPiatto) $('#ora-piatto').textContent = MOMENTI[m].frase;
}
const oraIniziale = aperto ? Math.round(ORA.h * 4) / 4 : 16.5;
let animazione = 0;
function vaiAllora(h, da = 12, ms = 2200) {
  if (fermo) { cursore.value = h; return luce(h); }
  const t0 = performance.now();
  const giro = (t) => {
    const k = Math.min(1, (t - t0) / ms), v = da + (h - da) * (1 - (1 - k) ** 3);
    cursore.value = v; luce(k < 1 ? Math.round(v * 4) / 4 : h); foto.controra.style.opacity = passo(13.75, 16, v); foto.sera.style.opacity = passo(18, 20.25, v);
    if (k < 1) animazione = requestAnimationFrame(giro);
  };
  animazione = requestAnimationFrame(giro);
}
cursore.addEventListener('input', () => { cancelAnimationFrame(animazione); luce(+cursore.value); });
luce(12);
Promise.all($$('.luci img').map((i) => i.decode().catch(() => {}))).then(() => vaiAllora(oraIniziale));

/* ---------- menu ---------- */
const scelto = () => $('input[name=momento]:checked').value;
function menu() {
  const m = scelto(), filtri = $$('.filtri input:checked').map((i) => i.value);
  const del = PIATTI.filter((p) => p.q.includes(m)), ok = del.filter((p) => filtri.every((f) => p.t.includes(f)));
  const gruppi = Map.groupBy ? Map.groupBy(ok, (p) => p.g) : ok.reduce((g, p) => g.set(p.g, [...(g.get(p.g) || []), p]), new Map());
  $('#piatti').replaceChildren(...[...gruppi].map(([g, lista]) => el('section', { className: 'gruppo' }, el('h3', { textContent: g }),
    el('ul', {}, ...lista.map((p) => el('li', { className: p.f ? 'con-foto' : '' }, ...(p.f ? [el('img', { src: `foto/${p.f}-m.webp`, alt: '', width: 160, height: 120, loading: 'lazy' })] : []), el('div', { className: 'riga' }, el('strong', { textContent: p.n }), el('span', { className: 'prezzo', textContent: `${p.p} €` })), el('p', { textContent: p.d }), el('small', { textContent: `Allergeni: ${p.a}` })))))));
  $('#menu-conto').textContent = filtri.length ? `${ok.length} ${ok.length === 1 ? 'piatto' : 'piatti'} su ${del.length}` : `${del.length} piatti`;
  if (!ok.length) $('#piatti').append(el('p', { className: 'vuoto', textContent: 'Nessun piatto con questi filtri. Togline uno.' }));
}
$$('.menu input').forEach((i) => i.addEventListener('change', menu));
const mettiMomento = (m) => { $(`input[name=momento][value=${m}]`).checked = true; menu(); };
$$('[data-vai]').forEach((a) => a.addEventListener('click', () => mettiMomento(a.dataset.vai)));
mettiMomento(momentoDi(oraIniziale));

/* ---------- stagioni ---------- */
{
  const ora = STAGIONI.filter(([, m]) => m.includes(ORA.mese)).map(([n]) => n.toLowerCase());
  $('#stag-ora').textContent = `A ${MESI[ORA.mese - 1]} dal mercato arrivano ${new Intl.ListFormat('it').format(ora)}.`;
  const testa = el('thead', {}, el('tr', {}, el('td'), ...MESI.map((m, i) => { const th = el('th', { scope: 'col', className: i + 1 === ORA.mese ? 'oggi' : '' }); th.append(el('abbr', { title: m, innerHTML: `${m[0]}<span>${m.slice(1, 3)}</span>` })); return th; })));
  const corpo = el('tbody', {}, ...STAGIONI.map(([n, mesi]) => el('tr', {}, el('th', { scope: 'row', textContent: n }), ...MESI.map((m, i) => {
    const si = mesi.includes(i + 1), prima = mesi.includes(i || 12), dopo = mesi.includes((i + 1) % 12 + 1);
    return el('td', { className: `${si ? 'si' : ''} ${si && (!prima || i === 0) ? 'capo' : ''} ${si && (!dopo || i === 11) ? 'coda' : ''} ${i + 1 === ORA.mese ? 'oggi' : ''}` }, el('span', { className: 'nascosto', textContent: si ? 'sì' : 'no' }));
  }))));
  $('#cal').append(testa, corpo);
}

/* ---------- prenotazione ---------- */
let persone = 2, tavolo = null;
const data = $('#data'), orario = $('#orario'), sala = $('#sala');
const giornoDi = (iso) => new Date(`${iso}T12:00`).getDay();
const piuGiorni = (iso, n) => { const d = new Date(`${iso}T12:00Z`); d.setUTCDate(d.getUTCDate() + n); return d.toISOString().slice(0, 10); };
{
  let primo = ORA.h > 21.5 ? piuGiorni(ORA.data, 1) : ORA.data;
  if (giornoDi(primo) === CHIUSO) primo = piuGiorni(primo, 1);
  data.min = ORA.data; data.max = piuGiorni(ORA.data, 60); data.value = primo;
}
for (const t of TAVOLI) {
  const r = el('input', { type: 'radio', name: 'tavolo', value: t.id });
  const l = el('label', { className: `tavolo posti-${t.posti}` }, r, el('span', { textContent: t.id }), el('span', { className: 'nascosto', textContent: `, ${t.posti} posti, ${t.dove}` }));
  l.style.left = `${t.x}%`; l.style.top = `${t.y}%`; sala.append(l);
  r.addEventListener('change', () => { tavolo = t; sala.classList.remove('manca'); vista(t); info(); });
}
const viste = [$('#vista-a'), $('#vista-b')]; let davanti = 0;
function vista(t) {
  $('#vista-t').textContent = `Tavolo ${t.id}: ${t.dove}`; const src = `foto/${t.vista}-m.webp`; if (viste[davanti].getAttribute('src') === src) return;
  const nuova = viste[1 - davanti]; nuova.src = src; nuova.hidden = false; nuova.decode().catch(() => {}).then(() => { nuova.classList.add('su'); viste[davanti].classList.remove('su'); davanti = 1 - davanti; });
}
viste[0].classList.add('su');
// occupazione finta ma stabile: stesso giorno e stessa ora danno sempre gli stessi tavoli
const occupato = (t) => { let h = 2166136261; for (const c of `${data.value}${orario.value}${t.id}`) h = Math.imul(h ^ c.charCodeAt(0), 16777619); h ^= h >>> 13; return ((h >>> 0) % 100) < (momentoDi(parseFloat(orario.value) || 12) === 'controra' ? 18 : 42); };
function orari() {
  const prima = orario.value, min = data.value === ORA.data ? ORA.h + .25 : 0, slot = [];
  if (data.value && giornoDi(data.value) !== CHIUSO) for (let h = 12; h <= 22.5; h += .5) if (h > min) slot.push(h);
  orario.replaceChildren(...slot.map((h) => el('option', { value: h, textContent: hhmm(h) })));
  orario.disabled = !slot.length;
  if (slot.includes(+prima)) orario.value = prima; else if (slot.includes(20)) orario.value = 20;
}
function tavoli() {
  const chiuso = orario.disabled;
  $$('.tavolo input').forEach((r, i) => {
    const t = TAVOLI[i], pieno = chiuso || occupato(t), stretto = t.posti < persone;
    r.disabled = pieno || stretto; r.parentElement.classList.toggle('pieno', pieno); r.parentElement.classList.toggle('stretto', !pieno && stretto);
    if (r.disabled && tavolo === t) { r.checked = false; tavolo = null; }
  });
  info();
}
function info() {
  const liberi = $$('.tavolo input:not(:disabled)').length, p = $('#tavolo-info');
  if (orario.disabled) p.textContent = data.value && giornoDi(data.value) === CHIUSO ? 'Il lunedì siamo chiusi. Scegli un altro giorno.' : 'Per questo giorno non ci sono più orari. Scegline un altro.';
  else if (tavolo) p.textContent = `Tavolo ${tavolo.id}, ${tavolo.dove}. Fino a ${tavolo.posti} persone.`;
  else p.textContent = liberi ? `${liberi === 1 ? 'Un tavolo va' : `${liberi} tavoli vanno`} bene per ${persone}. Toccane uno sulla pianta.` : 'A quest’ora non c’è un tavolo adatto. Prova mezz’ora prima o dopo.';
}
$$('[data-passo]').forEach((b) => b.addEventListener('click', () => {
  persone = Math.min(8, Math.max(1, persone + +b.dataset.passo)); $('#persone').textContent = persone;
  $('[data-passo="-1"]').disabled = persone === 1; $('[data-passo="1"]').disabled = persone === 8; tavoli();
}));
data.addEventListener('change', () => { orari(); tavoli(); }); orario.addEventListener('change', tavoli);
orari(); tavoli();

$('#modulo').addEventListener('submit', (e) => {
  e.preventDefault();
  const nome = $('#nome'), err = $('#nome-err');
  if (!tavolo) { sala.classList.add('manca'); info(); $('.tavolo input:not(:disabled)')?.focus(); return; }
  err.textContent = nome.value.trim() ? '' : 'Scrivi un nome per il tavolo.'; nome.setAttribute('aria-invalid', !nome.value.trim());
  if (!nome.value.trim()) return nome.focus();
  const h = +orario.value, giorno = new Intl.DateTimeFormat('it-IT', { weekday: 'long', day: 'numeric', month: 'long' }).format(new Date(`${data.value}T12:00`));
  const stamp = (x) => `${data.value.replaceAll('-', '')}T${hhmm(x).replace(':', '')}00`;
  const testoIcs = (s) => s.replace(/[\\;,]/g, '\\$&').replace(/\r?\n/g, ' ');
  const ics = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//Controra//Demo//IT', 'BEGIN:VEVENT', `UID:${Date.now()}@controra.example`, `DTSTAMP:${new Date().toISOString().replace(/[-:]|\.\d+/g, '')}`,
    `DTSTART;TZID=Europe/Rome:${stamp(h)}`, `DTEND;TZID=Europe/Rome:${stamp(Math.min(h + 1.5, 23.98))}`, `SUMMARY:${testoIcs(`Controra, tavolo ${tavolo.id} (demo)`)}`, `DESCRIPTION:${testoIcs(`${persone} persone, a nome ${nome.value.trim()}. Prenotazione di prova.`)}`, 'END:VEVENT', 'END:VCALENDAR'].join('\r\n');
  const b = $('#biglietto'), chiudi = el('button', { type: 'button', className: 'testuale', textContent: 'Cambia prenotazione' });
  chiudi.addEventListener('click', () => { b.hidden = true; $('#modulo').hidden = false; $('#modulo .bottone').focus(); });
  b.replaceChildren(el('h3', { textContent: `Tavolo ${tavolo.id}, ore ${hhmm(h)}` }), el('p', { textContent: `${giorno[0].toUpperCase()}${giorno.slice(1)}, ${persone} ${persone === 1 ? 'persona' : 'persone'}, a nome ${nome.value.trim()}. Sei ${tavolo.dove}.` }),
    el('p', { className: 'nota', textContent: 'È una prova: nessuno ha ricevuto la richiesta.' }),
    el('div', { className: 'biglietto-azioni' }, el('a', { className: 'bottone', href: URL.createObjectURL(new Blob([ics], { type: 'text/calendar' })), download: 'controra.ics', textContent: 'Salva nel calendario' }), chiudi));
  $('#modulo').hidden = true; b.hidden = false; b.focus({ preventScroll: true }); $('#prenota').scrollIntoView({ behavior: fermo ? 'auto' : 'smooth' });
});

/* ---------- tavolate ---------- */
const euro = (n) => new Intl.NumberFormat('it-IT', { style: 'currency', currency: 'EUR', maximumFractionDigits: 0, useGrouping: 'always' }).format(n);
function conto() {
  const n = +$('#quanti').value, p = +$('input[name=formula]:checked').value;
  $('#quanti-n').textContent = n; $('#quanti').style.setProperty('--p', `${((n - 8) / 22) * 100}%`);
  $('#tot').textContent = euro(n * p); $('#tot-nota').textContent = `${n} persone per ${p} €, coperto compreso`;
}
$$('.tavolate input').forEach((i) => i.addEventListener('input', conto)); conto();

/* ---------- orari ---------- */
{
  const giorni = ['Domenica', 'Lunedì', 'Martedì', 'Mercoledì', 'Giovedì', 'Venerdì', 'Sabato'];
  $('#orari').append(el('tbody', {}, ...[1, 2, 3, 4, 5, 6, 0].map((g) => el('tr', { className: g === ORA.giorno ? 'oggi' : '' }, el('th', { scope: 'row', textContent: giorni[g] }), el('td', { textContent: g === CHIUSO ? 'chiuso' : '12:00–24:00' })))));
  $('#stato').textContent = aperto ? `Ora a Napoli sono le ${hhmm(ORA.h)}: la cucina è aperta.` : ORA.giorno === CHIUSO ? 'Oggi è lunedì: siamo chiusi, si riapre domani a mezzogiorno.' : `Ora a Napoli sono le ${hhmm(ORA.h)}: si apre a mezzogiorno.`;
}
$('.stecche').append(...Array.from({ length: 11 }, () => el('i')));
