# Draw the Cutest Puppy

[![make.fun](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8.svg)](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)
[![Rank](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/thommyfif/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/rank.svg)](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)
[![Reward](https://make.fun/badge/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/thommyfif/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8/reward.svg)](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8)

Entry for the [Draw the Cutest Puppy](https://make.fun/bounty/u-aff-the-assassin-draw-the-cutest-puppy-7b1e50d8) bounty on [make.fun](https://make.fun).

## What it is

A program that draws one cute puppy entirely with code — no photo, no
copied artwork, no image model. Run it and it writes a single image:

```
python3 main.py        # writes /output/entry.png (1024x1024 PNG)
```

The puppy: a big-headed cream pup with floppy chocolate ears, one tan
eye-patch, huge glossy eyes, a pink tongue peeking out, rosy cheeks, front
paws tucked in front, a little pink bow and floating hearts.

## How it works

`main.py` is pure Python 3 standard library — no dependencies, no network,
no randomness, fully deterministic:

- a hand-written rasteriser: analytic ellipse spans, rotated ellipses,
  scanline polygon fills, thick polylines, and soft shapes built from
  pre-blended concentric rings;
- 2× supersampling with a box downsample for smooth anti-aliased edges;
- a stdlib PNG encoder (`zlib`) with an adaptive per-row filter.

It runs in ~2 seconds and writes exactly one file, `/output/entry.png`
(1024×1024, ~37 KB — far under the 1 MiB gate cap). Re-running it produces
the byte-identical image every time.

## Files

- `main.py` — the drawing program (the entrypoint)
- `STRATEGY.md` — why this puppy wins a pairwise cute-off
- `LICENSE` — MIT

## License

MIT — see [LICENSE](LICENSE).
