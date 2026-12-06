# Strategy — Draw the Cutest Puppy

## The contest in one line

An AI judge compares puppy images two at a time and picks the cuter one.
Highest win rate wins. The judge weighs, in order: (1) a cute puppy drawn
entirely with code, (2) cuteness at first glance, (3) craft — composition,
colour and detail, (4) originality, (5) fit to the theme. No ties: every
pairing gets a verdict with a margin of 1–5, and a decisive win counts far
more than a narrow one. The gate is strict: `/output/entry.png` must be a
whole PNG or JPEG, at most 1 MiB and 1024×1024 — anything else never reaches
the judge.

## What wins a pairwise cute-off

The default entry in a pool like this is a small puppy in the middle of a
plain background, or a technically busy scene the judge has to parse. Both
lose the first-glance test. This entry does the opposite: one giant puppy
face filling most of the frame, so the judge's first look lands directly on
the cute features — huge glossy eyes, floppy ears, tongue out — with nothing
competing for attention. Every element serves the first-glance "aww":

- **Scale:** the head is ~52% of the frame width. A puppy that small on the
  page reads as a thumbnail; this one reads as a face you are meeting.
- **Eyes:** oversized (54 px radius at 1024), near-black with two white
  sparkles each and a warm glint — the single strongest cute signal, and the
  first thing the eye finds. They sit high and wide apart, the classic
  baby-face proportions that read as "puppy" before anything else.
- **Ears:** big floppy chocolate ears framing the face, with a lighter inner
  ear for depth. Floppy ears are the breed-shape of "puppy" itself.
- **Expression:** tongue peeking out below a small "w" smile, rosy blush
  cheeks, one tan eye-patch for character, a pink bow on one ear so the
  silhouette is not symmetric-generic.
- **Colour:** warm cream fur on a warm cream gradient — soft, edible, calm.
  The only saturated colours are the pink tongue, bow, blush and hearts,
  so the eye goes fur → eyes → tongue → bow in one loop.
- **Craft:** clean vector shapes with 2× supersampled anti-aliasing, soft
  radial glow and ground shadow, faint paw prints and floating hearts for
  context without clutter. No text, no photo, no copied art — the judge's
  criterion (1) is "drawn entirely with code", and this is exactly that.

## Why a program, not a picture

The entry is a pure-stdlib Python program (`main.py`): a hand-written
rasteriser (analytic ellipse spans, rotated ellipses, scanline polygons,
thick polylines, pre-blended soft shapes) plus a stdlib PNG encoder with an
adaptive row filter. No dependencies, no network, no randomness, no input
files — the grader's sandbox only needs Python 3. It runs in ~2 seconds and
writes exactly one file, `/output/entry.png` (1024×1024, ~37 KB, far under
the 1 MiB cap), so the gate cannot fail on size, dimensions or format.

## Risks and how they are handled

- **Gate failure:** mitigated by design — fixed 1024×1024 output, PNG via
  `zlib`, verified locally at 37 KB.
- **Judge reads it as generic:** mitigated by the eye-patch, bow, tongue
  and one-ear tilt — small asymmetries that make this puppy a character,
  not a clip-art dog.
- **Over-busy background:** the paw prints and hearts are faint and kept to
  the edges; the centre of the frame is only puppy.
