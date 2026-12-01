# GD Freixianda

Static site for GD Freixianda (Grupo Desportivo da Freixianda). Plain HTML, CSS, and vanilla JavaScript, with no build step. It is served from the repository root.

The red `#a51b18` is the background of the club crest in `assets/crest.jpg`. The crest stays the G.D.F. mark. There is no shop and no ticketing.

## What is on the page

The competition record comes from Fundação INATEL:

- League: Liga Futebol INATEL Santarém, season 25/26, Fut11, masculino
- [Ranking](https://desporto.inatel.pt/pt/tournament/1340815/ranking) — the page shows Group A, where GD Freixianda plays.
- [Team page](https://desporto.inatel.pt/pt/team/15901796) — four recent results and four upcoming matches

The results list on that team page does not include dates, so the recent results here have scores only. Upcoming matches use the dates published there (6 Dec 2026, 20 Dec 2026, 10 Jan 2027, 17 Jan 2027).

The team page lists Jogadores (0) and no player names. The squad section says the roster is to be confirmed and does not invent a list. The INATEL pages also do not give a founding year, a ground, or a contact.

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
| `index.html` | Page content: fixtures, standings, squad note, history |
| `styles.css` | Layout and the red and white theme |
| `script.js` | Mobile menu, current section in the nav, footer year |
| `assets/crest.jpg` | The club crest, used in the header, hero, history, and gallery |
| `assets/favicon.svg` | Browser icon |
| `assets/fonts/` | Self-hosted Oswald and Source Sans 3 (SIL Open Font License) |

## Updating the record

When INATEL publishes a new round, edit `index.html`:

- **Fixtures.** The next-match card and the lists under `#fixtures`. The left name is Equipe 1. Use `match-win`, `match-draw`, `match-loss`, or `match-next`.
- **Standings.** The Group A ladder under `#standings`. GD Freixianda’s row uses `class="is-club"`.
- **Squad.** Add players under `#squad` only when a real roster is published. Keep the “roster to be confirmed” note until then.
- **History.** `#history` only states what the INATEL pages publish. Add a founding story when you have one.
- **Crest.** Replace `assets/crest.jpg` and keep that path, or update every `src="assets/crest.jpg"`.
- **Colour.** `--red` in `styles.css` is sampled from the crest.
