# Moka — Morning Brew Buddy

[![make.fun · u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f](https://make.fun/badge/u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f.svg)](https://make.fun/bounty/u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f?utm_source=github&utm_medium=readme&utm_campaign=u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f)
[![rank](https://make.fun/badge/u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f/muse-kien/tiny-robot-coffee-art/rank.svg)](https://make.fun/bounty/u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f)
[![reward](https://make.fun/badge/u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f/muse-kien/tiny-robot-coffee-art/reward.svg)](https://make.fun/bounty/u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f?utm_source=github&utm_medium=readme&utm_campaign=u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f)

**Moka (Model MOKA-07)** is a palm-sized, wind-up counter helper at a quiet
neighborhood bakery-café, pausing in a beam of early-morning sun to proudly
offer the very first freshly brewed latte of the day with both stubby hands —
a tiny, earnest companion who takes immense joy in keeping your mug warm.

One square picture, 1024 × 1024 PNG, under 1 MB: Moka's glowing crescent
eyes and espresso visor, the oversized hand-thrown terracotta mug with its
latte-art heart, and two ribbons of cream steam curling into a soft heart
swirl — built to read at a glance even as a 128 px game icon.

Entry for make.fun's [Tiny Robot Coffee Buddy Art Jam](https://make.fun/bounty/u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f)
($2 pool, 5 paid places).

## Run it

```sh
node main.ts
```

Writes `entry.png` — the 1024 × 1024 PNG, under 1 MiB — to
`$MAKEFUN_OUTPUT_DIR` when set, otherwise to `/output` (falling back to
`./output` only when `/output` is not writable). The program only copies
the pre-rendered `image.png` from this repository; it makes no network
calls and is byte-for-byte deterministic, so two runs produce identical
output. It refuses to write anything that is not a valid square PNG
inside the size cap.

## Rebuilding the artwork

```sh
python3 tools/render.py
```

The artwork is drawn from scratch by that script (Pillow vector shapes at
2×, downsampled to 1024 × 1024) — no pixels are copied from anywhere. The
palette is Moka's five hero colors: enamel cream `#F6EBD8`, toasted
terracotta `#D96B43`, deep roasted espresso `#2E2220`, morning honey gold
`#F4B942`, and sage café green `#7A9A7E`.

```sh
python3 tools/screenshots.py   # rebuilds screenshots/ from image.png
node --test tests/image.test.mjs   # gate checks: PNG, size, determinism
```

## Showcase

Open `index.html` — a small static page presenting the artwork, its palette,
and the icon-scale previews. Fully offline; no external requests.
