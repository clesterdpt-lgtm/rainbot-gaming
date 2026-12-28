# Rainbot

Indie studio site for [rainbot.games](https://rainbot.games). The first featured game is **Tardigrade Sim: Micro Mayhem**.

This is a static site. There is no build step.

## Run locally

```bash
python3 -m http.server 8000
```

Then open <http://localhost:8000>.

## Add a game

1. Add an entry to `data/site.json`.
2. Add a page under `games/`.
3. Add the page to `sitemap.xml`.

The homepage lineup and the coming-soon store block read from `data/site.json`.

## Add store links later

When a store page exists, add it to that game’s `stores` array:

```json
"stores": [
  { "label": "Steam", "url": "PASTE_REAL_STORE_URL_HERE" }
]
```

Leave `stores` empty while the game is unreleased. Do not invent store URLs, prices, or dates.

## Contact

Public addresses already used on rainbot.games:

- Studio: `hello@rainbot.games`
- Press: `press@rainbot.games`

These live in `data/site.json`.

## Deploy

GitHub Pages serves this repository from `main` at `/`. Keep `CNAME` set to `rainbot.games` and keep `.nojekyll` in the root.

## Tests

```bash
python3 tests/check_site.py
bash scripts/security-prepublish-check.sh
```
