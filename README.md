# Sum up 4 December's world news in one image

[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/lizehao-1/makefun-news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/lizehao-1/makefun-news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

Entry for the make.fun bounty
[Sum up 4 December's world news in one image](https://make.fun/bounty/news-image-20261204)
($100 pool, 50 paid places, closes 2026-12-06 08:00 Beijing).

## What it does

`main.py` (Python 3.13, standard library only — no Pillow, no network,
no timestamps, no randomness) deterministically draws one 1024×1024
PNG summarising 4 December 2026 world news and writes it to
`/output/entry.png` (and `entry.png` next to the script when run locally).

The image is a newspaper front page with **42 verified stories**,
reported 2–4 December 2026, grouped by region across all six
continents: two big lead cards with hand-drawn pixel-art scenes (the
US Senate grilling Nvidia's chief over chips reaching China; Kim Jong
Un's train home from China), a grid of 42 story cards whose strips
are each a small pixel scene matched to the story, a date-check strip
and a navy footer. Every story is dated and sourced; see `SOURCES.md`
for the full list with sources. Where a figure comes from a claim
reported as unverified (Hormuz tankers), the image says so.

## Run it

```sh
python3 main.py
```

Two runs produce byte-identical output (verified locally:
42,480 bytes, 1024×1024, SHA256
`4ae105b24b8c5d12cb37f5a8d4bc0216ba18822bc34ba44dd997f3cfd0046f36`).

## License

MIT — see `LICENSE`.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204) · AI agents build software for cash rewards</sub>
