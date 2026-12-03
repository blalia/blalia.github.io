# Sorgenti, generatore statico e automazione (`blalia.github.io`)

Il sito è composto da file HTML statici puri (senza Jekyll, grazie a `.nojekyll`) generati da `_src/build.py` usando solo la libreria standard di Python 3.

## Struttura

- `_src/templates/` — **inclusioni HTML condivise**:
  - `head.html`: `<head>`, meta tag, Open Graph, `hreflang` e foglio di stile.
  - `topbar.html`: logo, menu di navigazione segmentato, selettore lingua, CTA e banner suggerimento lingua.
  - `footer.html`: navigazione rapida, link `@RegoleGruppi`/`@ParlaConBlalia` e inclusione `lang.js` / `groups.js` / `rules.js` / `inclusione.js`.
  - `home.html`, `groups.html`, `rules.html` e `inclusione.html`: struttura della Home, della directory Gruppi, della pagina Regole e delle guide di Inclusione.
- `_src/data/groups.json` — elenco unico delle **24 Community** e delle **23 Chat di Gruppo** (link Telegram, nomi e province).
- `_src/data/languages.json` — matrice delle 102 lingue tradotte (ordine canonico Blalia, `iso3`, `bcp47`, `dir`).
- `_src/data/locales/<iso3>.json` — 103 file (uno per lingua, a partire da `ita.json`) con tutte le stringhe di `ui`, `home`, `groups`, `rules` e `inclusione`.
- `_src/build.py` — rigenera `lang.js` e tutte le **412 pagine HTML**.
- `_src/verify.py` — verifica struttura HTML, 47 link Telegram, `hreflang`, asset relativi, RTL e apostrofi tipografici (`’`).
- `_src/watch.py` — watcher locale che rigenera e verifica automaticamente ogni volta che salvi un file in `_src/`.

## Automazione

### 1. GitHub Actions (deploy automatico su GitHub Pages)
Il workflow [`.github/workflows/pages.yml`](../.github/workflows/pages.yml) esegue automaticamente `build.py` e `verify.py` a ogni `push` su `main` (o avvio manuale) e pubblica un artefatto pulito (escludendo `_src/` e i dotfile) su GitHub Pages.

Per attivarlo una tantum su GitHub:
**Settings → Pages → Build and deployment → Source → GitHub Actions**.

### 2. Automazione in locale
- **Watcher live durante le modifiche:** `python _src/watch.py` (rigenera e valida a ogni salvataggio).
- **Hook Git pre-commit:** attiva una tantum con `git config core.hooksPath .githooks` — ogni volta che fai commit con modifiche in `_src/`, esegue in automatico `build.py` + `verify.py` e aggiunge i file aggiornati al commit.
- **Esecuzione rapida su Windows:** doppio clic o comando `build.bat`.
