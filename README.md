# Sum up 4 December's world news in one image

Entry for the make.fun bounty
[Sum up 4 December's world news in one image](https://make.fun/bounty/news-image-20261204)
($100 pool, 50 paid places, closes 2026-12-06 08:00 Beijing).

## What it does

`main.py` (Python 3.13, standard library + Pillow only, no network,
no timestamps, no randomness) deterministically draws one 1024×1024
PNG summarising 4 December 2026 world news and writes it to
`/output/entry.png` (and `entry.png` next to the script when run locally).

The image is a newspaper front page with **36 verified stories**,
reported 2–4 December 2026, grouped by region across all six
continents. Every story is dated and sourced; see `SOURCES.md` for the
full list with sources. Where a figure comes from a claim reported as
unverified (Hormuz tankers), the image says so.

## Run it

```sh
python3 main.py
```

Two runs produce byte-identical output (verified locally:
216,470 bytes, 1024×1024, SHA256
`ffef36723c55ec4ab2749d812c970e2e9840a8630ce3cb095df7b2f7603668e0`).

## License

MIT — see `LICENSE`.
