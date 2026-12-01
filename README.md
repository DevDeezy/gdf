# G.D.F.

Static showcase for the football club G.D.F. The page is plain HTML, CSS, and vanilla JavaScript, with no build step. It is served from the repository root.

The red `#a51b18` is the background of the club crest. The rest of the site is white, warm paper, and near-black.

There is no shop and no ticketing.

## Preview locally

Open `index.html` in a browser, or serve the repository root:

```bash
python3 -m http.server 8080
```

Then visit `http://localhost:8080/`.

GitHub Pages publishes this same root. The workflow is `.github/workflows/deploy.yml` (`Deploy Frontend to GitHub Pages`). It runs on every push to `main`, and it can be started by hand with `workflow_dispatch`.

## Files

| Path | What it is |
| --- | --- |
| `index.html` | All of the page content |
| `styles.css` | Layout, type, and the red and white theme |
| `script.js` | Mobile menu, squad filter, current section in the nav, footer year |
| `assets/crest.jpg` | The club crest, used in the header, hero, history, and gallery |
| `assets/favicon.svg` | Browser icon |
| `assets/fonts/` | Self-hosted Oswald and Source Sans 3 (SIL Open Font License) |

## Where to replace the placeholder content

Everything about results, players, and history is sample copy. It is not the club’s real record.

- **Fixtures.** Edit the next-match card and the two lists under `#fixtures` in `index.html`. Each result is an `<article class="match">`. Keep a class of `match-win`, `match-draw`, `match-loss`, or `match-next` so the coloured edge matches the word Win, Draw, Loss, or Upcoming. Home team is the left name, away team is the right name, and the score reads left to right.
- **Squad.** Edit the lists under `#squad`. Names and shirt numbers are placeholders. Each group has `data-position`: `goalkeeper`, `defender`, `midfielder`, or `forward`. Keep those values so the filter buttons still work.
- **History.** Replace the text in `#history`. The current blurb says, on purpose, that the founding year, ground, and honours are unknown. Do not treat it as the real story.
- **Gallery.** The frames under `#gallery` are the crest plus inline SVG and CSS (pitch, ball, shirts, scoreboard). There are no hotlinked images. To use club photos, add files under `assets/` and point an `<img>` at them with a relative path such as `assets/photo.jpg`. Give each image a useful `alt`.
- **Footer.** The ground and contact lines in `.footer-note` are placeholders. Add the real ground and a way to get in touch there. Footer links are the same in-page sections as the header.
- **Crest.** Replace `assets/crest.jpg` and keep that path, or update every `src="assets/crest.jpg"` (header, hero, history panel, gallery). The hero image is the one with the long description of the mark.
- **Colours.** `--red` in `styles.css` is sampled from the crest. Change it there if the mark changes.

The squad filter and the mobile menu need JavaScript. The fixtures, names, and history are in the HTML, so they still show if a script does not run.
