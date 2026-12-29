# Controra

Sito dimostrativo di una trattoria napoletana inventata. HTML, CSS e JavaScript senza librerie né build.

- **Cursore dell'ora**: la stessa tavola resa in Blender con tre luci diverse. Parte dall'ora di Napoli; `?ora=20.5` la forza.
- **Menu** per momento della giornata, con filtri e allergeni.
- **Prenotazione di prova** con pianta dei tavoli e file `.ics`. Non invia e non salva nulla.
- **Conto per le tavolate** e calendario delle stagioni (indicativo).

## Provarlo

```
npx serve .
```

I moduli JavaScript non partono aprendo `index.html` con un doppio clic: serve un server locale.

## Cambiare i contenuti

Piatti, prezzi, tavoli e stagioni: `js/dati.js`. Testi: `index.html`.

## Rifare le immagini

`blender/tavola.py` genera tutta la scena (Blender 4.5):

```
blender -b -P blender/tavola.py -- --state controra --cam wide --res 1920x1080 --spp 72 --out controra-wide.png
```

Font: Familjen Grotesk e Instrument Sans, licenza OFL (in `fonts/`).
