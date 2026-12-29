// Tutti i dati del ristorante stanno qui: sono inventati, si cambiano senza toccare il resto.
export const MOMENTI = {
  pranzo:   { da: 12, a: 15, frase: 'In cucina ora: pasta e patate, genovese, polpette.' },
  controra: { da: 15, a: 19, frase: 'In cucina ora: taralli, alici, frittatine.' },
  sera:     { da: 19, a: 24, frase: 'In cucina ora: baccalà, salsiccia, vongole.' },
};
export const momentoDi = (h) => (h < 15 ? 'pranzo' : h < 19 ? 'controra' : 'sera');

const P = 'pranzo', C = 'controra', S = 'sera';
export const PIATTI = [ // f: nome della foto in /foto, se c'e'
  { n: 'Alici fritte e cipolla', d: 'Alici intere, anelli di cipolla, limone', p: 10, q: [C, S], t: ['sl'], a: 'pesce, glutine', g: 'Per cominciare', f: 'alici' },
  { n: 'Caprese', d: 'Fiordilatte, pomodoro, basilico', p: 10, q: [P, C, S], t: ['veg', 'sg'], a: 'latte', g: 'Per cominciare', f: 'caprese' },
  { n: 'Taralli ’nzogna e pepe', d: 'Sugna, pepe nero, mandorle', p: 5, q: [C], t: ['sl'], a: 'glutine, frutta a guscio', g: 'Per cominciare' },
  { n: 'Frittatina di pasta', d: 'Bucatini, besciamella, piselli, provola', p: 5, q: [C, S], t: ['veg'], a: 'glutine, latte', g: 'Per cominciare' },
  { n: 'Spaghetti, pomodoro e burrata', d: 'Burrata intera, basilico', p: 14, q: [P, C, S], t: ['veg'], a: 'glutine, latte', g: 'Primi', f: 'burrata' },
  { n: 'Spaghetti alle vongole', d: 'Aglio, olio, prezzemolo', p: 16, q: [P, S], t: ['sl'], a: 'glutine, molluschi', g: 'Primi', f: 'vongole' },
  { n: 'Spaghetti con le cozze', d: 'Pomodorini, prezzemolo', p: 13, q: [C, S], t: ['sl'], a: 'glutine, molluschi', g: 'Primi', f: 'cozze' },
  { n: 'Pasta e patate con provola', d: 'Pasta mista, crosta di formaggio', p: 12, q: [P], t: ['veg'], a: 'glutine, latte, sedano', g: 'Primi' },
  { n: 'Ziti alla genovese', d: 'Manzo e cipolle, cinque ore di fuoco basso', p: 14, q: [P, S], t: ['sl'], a: 'glutine, sedano, solfiti', g: 'Primi' },
  { n: 'Polpette al ragù', d: 'Tre pezzi, pane per la scarpetta', p: 12, q: [P], t: [], a: 'glutine, uova, latte', g: 'Secondi' },
  { n: 'Salsiccia e friarielli', d: 'Salsiccia a punta di coltello', p: 14, q: [P, S], t: ['sg', 'sl'], a: 'nessuno tra i 14 principali', g: 'Secondi' },
  { n: 'Baccalà alla napoletana', d: 'Olive, capperi, pomodorini', p: 17, q: [S], t: ['sl'], a: 'pesce, glutine', g: 'Secondi' },
  { n: 'Tiramisù', d: 'Tagliato dalla teglia', p: 6, q: [P, C, S], t: ['veg'], a: 'glutine, latte, uova', g: 'Dolci', f: 'tiramisu' },
  { n: 'Sorbetto al limone', d: 'Servito nel limone', p: 5, q: [P, C, S], t: ['veg', 'sg', 'sl'], a: 'nessuno tra i 14 principali', g: 'Dolci' },
];

export const MESI = ['gennaio', 'febbraio', 'marzo', 'aprile', 'maggio', 'giugno', 'luglio', 'agosto', 'settembre', 'ottobre', 'novembre', 'dicembre'];
export const STAGIONI = [ // mesi da 1 a 12
  ['Friarielli', [11, 12, 1, 2, 3]], ['Carciofi', [2, 3, 4, 5]], ['Fave', [4, 5]], ['Limoni', [2, 3, 4, 5, 6, 7, 8, 9, 10]],
  ['Melanzane', [6, 7, 8, 9]], ['Pomodori', [7, 8, 9]], ['Fichi', [8, 9]], ['Castagne', [9, 10, 11]], ['Cavolfiore', [11, 12, 1, 2, 3]],
];

// x, y in percentuale sulla pianta; vista: la foto del punto in cui ci si siede
export const TAVOLI = [
  { id: 1, x: 17, y: 25, posti: 2, dove: 'accanto alla porta sul vicolo', vista: 'sala' }, { id: 2, x: 42, y: 25, posti: 2, dove: 'accanto alla credenza verde', vista: 'sala' },
  { id: 3, x: 58, y: 25, posti: 2, dove: 'nell’angolo con la lampada', vista: 'lampada' }, { id: 4, x: 16, y: 54, posti: 4, dove: 'nella sala d’ingresso', vista: 'sala' },
  { id: 5, x: 36, y: 57, posti: 4, dove: 'davanti alla parete dei vini', vista: 'cantina' }, { id: 6, x: 55, y: 57, posti: 4, dove: 'davanti alla parete dei vini', vista: 'cantina' },
  { id: 7, x: 74.5, y: 28, posti: 4, dove: 'in cortile', vista: 'ingresso' }, { id: 8, x: 91, y: 28, posti: 2, dove: 'in cortile, contro il muro', vista: 'ingresso' },
  { id: 9, x: 82, y: 73, posti: 8, dove: 'in cortile, il tavolo lungo', vista: 'ingresso' },
];
export const CHIUSO = 1; // lunedì
