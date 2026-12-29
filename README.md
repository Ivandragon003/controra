# Controra

Sito dimostrativo di una trattoria napoletana inventata. HTML, CSS e JavaScript senza librerie né build.

- **Cursore dell'ora**: tre angoli della trattoria a tre ore diverse. Parte dall'ora di Napoli; `?ora=20.5` la forza.
- **Menu** per momento della giornata, con filtri e allergeni.
- **Prenotazione di prova** con pianta dei tavoli, foto del posto scelto e file `.ics`. Non invia e non salva nulla.
- **Conto per le tavolate** e calendario delle stagioni (indicativo).

## Provarlo

```
npx serve .
```

I moduli JavaScript non partono aprendo `index.html` con un doppio clic: serve un server locale.

## Cambiare i contenuti

Piatti, prezzi, tavoli e stagioni: `js/dati.js`. Testi: `index.html`.

Foto da Pexels: vedi [CREDITI.md](CREDITI.md).

Font: Familjen Grotesk e Instrument Sans, licenza OFL (in `fonts/`).
