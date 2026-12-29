// Tutti i dati del ristorante stanno qui: sono inventati, si cambiano senza toccare il resto.
export const MOMENTI = {
  pranzo:   { da: 12, a: 15, frase: 'In cucina ora: pasta e patate, genovese, polpette.' },
  controra: { da: 15, a: 19, frase: 'In cucina ora: taralli, alici, frittatine.' },
  sera:     { da: 19, a: 24, frase: 'In cucina ora: baccalà, salsiccia, parmigiana.' },
};
export const momentoDi = (h) => (h < 15 ? 'pranzo' : h < 19 ? 'controra' : 'sera');

const P = 'pranzo', C = 'controra', S = 'sera';
export const PIATTI = [
  { n: 'Taralli ’nzogna e pepe', d: 'Sugna, pepe nero, mandorle', p: 5, q: [C], t: ['sl'], a: 'glutine, frutta a guscio', g: 'Per cominciare' },
  { n: 'Frittatina di pasta', d: 'Bucatini, besciamella, piselli, provola', p: 5, q: [C, S], t: ['veg'], a: 'glutine, latte', g: 'Per cominciare' },
  { n: 'Alici marinate', d: 'Limone, olio, prezzemolo', p: 9, q: [C, S], t: ['sg', 'sl'], a: 'pesce', g: 'Per cominciare' },
  { n: 'Insalata di rinforzo', d: 'Cavolfiore, papaccelle, olive, acciughe', p: 8, q: [P, C], t: ['sg', 'sl'], a: 'pesce, solfiti', g: 'Per cominciare' },
  { n: 'Spaghetti al pomodorino', d: 'Pomodorini del piennolo, aglio, basilico', p: 11, q: [P, C, S], t: ['veg', 'sl'], a: 'glutine', g: 'Primi' },
  { n: 'Pasta e patate con provola', d: 'Pasta mista, crosta di formaggio', p: 12, q: [P], t: ['veg'], a: 'glutine, latte, sedano', g: 'Primi' },
  { n: 'Ziti alla genovese', d: 'Manzo e cipolle, cinque ore di fuoco basso', p: 14, q: [P, S], t: ['sl'], a: 'glutine, sedano, solfiti', g: 'Primi' },
  { n: 'Polpette al ragù', d: 'Tre pezzi, pane per la scarpetta', p: 12, q: [P], t: [], a: 'glutine, uova, latte', g: 'Secondi' },
  { n: 'Salsiccia e friarielli', d: 'Salsiccia a punta di coltello', p: 14, q: [P, S], t: ['sg', 'sl'], a: 'nessuno tra i 14 principali', g: 'Secondi' },
  { n: 'Parmigiana di melanzane', d: 'Fiordilatte, basilico, pomodoro', p: 12, q: [C, S], t: ['veg', 'sg'], a: 'latte', g: 'Secondi' },
  { n: 'Baccalà alla napoletana', d: 'Olive, capperi, pomodorini', p: 17, q: [S], t: ['sl'], a: 'pesce, glutine', g: 'Secondi' },
  { n: 'Pastiera', d: 'Grano, ricotta, fiori d’arancio', p: 6, q: [P, C, S], t: ['veg'], a: 'glutine, latte, uova', g: 'Dolci' },
  { n: 'Sorbetto al limone', d: 'Servito nel limone', p: 5, q: [P, C, S], t: ['veg', 'sg', 'sl'], a: 'nessuno tra i 14 principali', g: 'Dolci' },
];

export const MESI = ['gennaio', 'febbraio', 'marzo', 'aprile', 'maggio', 'giugno', 'luglio', 'agosto', 'settembre', 'ottobre', 'novembre', 'dicembre'];
export const STAGIONI = [ // mesi da 1 a 12
  ['Friarielli', [11, 12, 1, 2, 3]], ['Carciofi', [2, 3, 4, 5]], ['Fave', [4, 5]], ['Limoni', [2, 3, 4, 5, 6, 7, 8, 9, 10]],
  ['Melanzane', [6, 7, 8, 9]], ['Pomodori', [7, 8, 9]], ['Fichi', [8, 9]], ['Castagne', [9, 10, 11]], ['Cavolfiore', [11, 12, 1, 2, 3]],
];

// x, y in percentuale sulla pianta
export const TAVOLI = [
  { id: 1, x: 17, y: 25, posti: 2, dove: 'sotto la finestra sul vicolo' }, { id: 2, x: 42, y: 25, posti: 2, dove: 'sotto la finestra sul vicolo' },
  { id: 3, x: 58, y: 25, posti: 2, dove: 'nell’angolo tranquillo' }, { id: 4, x: 16, y: 54, posti: 4, dove: 'vicino all’ingresso' },
  { id: 5, x: 36, y: 57, posti: 4, dove: 'davanti alla cucina' }, { id: 6, x: 55, y: 57, posti: 4, dove: 'davanti alla cucina' },
  { id: 7, x: 74.5, y: 28, posti: 4, dove: 'in cortile' }, { id: 8, x: 91, y: 28, posti: 2, dove: 'in cortile, contro il muro' },
  { id: 9, x: 82, y: 73, posti: 8, dove: 'in cortile, il tavolo lungo' },
];
export const CHIUSO = 1; // lunedì
