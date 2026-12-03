# Thursday 3 December 2026: the world in one day

[![news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/c/news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/kenziexbt0-dot/news-image-20261203/rank.svg)](https://make.fun/c/news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/kenziexbt0-dot/news-image-20261203/reward.svg)](https://make.fun/c/news-image-20261203)

One-page newspaper image summing up Thursday 3 December 2026's world news,
for the make.fun bounty **news-image-20261203** ($100).

## What's in the image

- **Masthead = the date**: "Thursday 3 December 2026", with the three biggest
  stories of the day underneath.
- **38 stories · 6 regions · 13 fields**, every one happened or first
  reported on Thursday 3 December 2026. Region bar: Americas 9, Europe 9,
  Asia 7, Middle East 10, Africa 2, Oceania 1 — the counts add up to 38.
- **THE DAY IN UTC**: 8 timed slots, from Japan's services PMI (00:35) to
  Nvidia's Huang testifying to the US Senate (15:00).
- **IN NUMBERS**: 25 killed in Ukraine strikes, 5,366 Nepal flood toll,
  100+ feared dead off Mauritania, Brent $95.37, Japan PMI 50.9, Salesforce -10%.
- **13 featured cards (1–13)**, each with a coded illustration, a claim
  label (CONFIRMED / OFFICIAL / REPORTED), a two-sentence summary and a
  named source. Lead: Russian strikes kill 25 across Ukraine and damage the
  German embassy in Kyiv.
- **ALSO ON (14–38)**: 25 more stories, numbered, with region and source.
- **World map** with pins 1–13 and a region legend.
- **Markets box**: Thursday's session — dollar index above 105.00 (a 21-month
  high), 10-yr Treasury 5.07%, Brent $95.37, gold below $3,700, Bitcoin -10%,
  Asian shares up a sixth straight day.
- **DATE CHECK footer**: the stories deliberately left off because they
  belong to other days (Buffett dies at 96, Caine dies at 93 — 1 Dec; Epstein
  bill passes the Senate, Champions League results, Fed hike poll, ADP jobs
  +76k — 2 Dec) and the ones not yet news (Gambia votes 6 Dec, US jobs
  report 4 Dec, Fort Hood execution 5 Dec).

## Files

- `stories.json` — all 38 stories, timeline, numbers, markets, date check.
- `draw.py` — renders `entry.png` (1024×1024) from `stories.json` with
  Pillow. Deterministic: fixed fonts, no randomness, no clock, no network.
- `main.ts` — the entrypoint (Node 22, stdlib only): validates `entry.png`
  (PNG magic bytes, 1 MiB cap) and copies it byte-for-byte to
  `$MAKEFUN_OUTPUT_DIR/entry.png`.
- `prompt.txt` — the build brief for this entry.

## Build & verify

```sh
python3 draw.py            # writes entry.png
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

Verified 3 Dec 2026: draw.py twice gives the same entry.png sha256
(`84f86bc42112a025b2aaeb82abba3d57be75efe9236c3efeae4d20a85d223a7b`,
239,751 bytes, 1024×1024); main.ts twice gives byte-identical output;
zero overflow warnings; visual check passed (no clipped text, all 13
map pins visible).

## License

MIT — see `LICENSE`.
