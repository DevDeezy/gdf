# GD Freixianda

Static site for GD Freixianda (Grupo Desportivo da Freixianda). Plain HTML, CSS, and vanilla JavaScript, with no build step. It is served from the repository root.

The red `#a51b18` is the background of the club crest in `assets/crest.jpg`. The crest stays the G.D.F. mark. There is no shop and no ticketing.

The page is in Portuguese. `script.js` reads `data/groupA.json` and `data/matches.json` and fills the classification, plantel, and fixtures. Player photos are in `assets/squad/` and Group A crests are in `assets/logos/`.

## What is on the page

- League: Liga Futebol INATEL Santarém, época 25/26, Grupo A
- Classification, results, and the plantel come from those local JSON files
- The plantel is grouped as guarda-redes, defesas, médios, and avançados

## Preview locally

Open `index.html`, or serve the repository root:

```bash
python3 -m http.server 8080
```

Then visit `http://localhost:8080/`.

GitHub Pages is set up in `.github/workflows/deploy.yml` (`Deploy Frontend to GitHub Pages`). It runs on every push to `main`, and it can be started by hand with `workflow_dispatch`.

## Files

| Path | What it is |
| --- | --- |
| `index.html` | Page in Portuguese |
| `styles.css` | Layout and the red and white theme |
| `script.js` | Menu, and the classification, plantel, and fixtures loaded from `data/` |
| `data/groupA.json` | Group A table and the plantel |
| `data/matches.json` | Played results and upcoming fixtures |
| `assets/squad/` | Player photos |
| `assets/logos/` | Group A crests |
| `assets/crest.jpg` | The club crest, used in the header, hero, history, and gallery |
| `assets/favicon.svg` | Browser icon |
| `assets/fonts/` | Self-hosted Oswald and Source Sans 3 (SIL Open Font License) |

## Updating the record

When the record changes, edit the JSON files. The page reads them when it loads.

- **Jogos.** Edit `data/matches.json` (`played` and `upcoming`).
- **Classificação e plantel.** Edit `data/groupA.json`. Logos are `assets/logos/<logo>` and photos are `assets/squad/<photo>`.
- **Plantel.** Each player needs `name`, `position` (`Guarda-redes`, `Defesa`, `Medio`, or `Avancado`), `number` (or `null`), and `photo`.
- **History.** `#history` only states what the INATEL pages publish. Add a founding story when you have one.
- **Crest.** Replace `assets/crest.jpg` and keep that path, or update every `src="assets/crest.jpg"`.
- **Colour.** `--red` in `styles.css` is sampled from the crest.
