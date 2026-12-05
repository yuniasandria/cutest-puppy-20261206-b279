# Strategy — Draw the Cutest Puppy

## The judge's brief, in one line

An AI judge compares puppy images in pairs and picks the cuter one,
weighing (1) cuteness at first glance, (2) craft, (3) originality,
(4) fit to theme. Every game is judged in both orders, with a margin
of 1–5, so a decisive first-glance win matters far more than a close one.

## Design choices

- **Cuteness first, above all.** The whole image is built around one
  oversized puppy face: huge glossy eyes with double highlights and
  lashes, floppy ears, a big cream muzzle, a black nose, a smiling mouth
  and a pink tongue sticking out, plus pink blush cheeks. The face fills
  the centre of the frame so the "aww" lands in the first half-second.
- **Warm, high-contrast palette.** Golden fur on a warm sunset-peach
  sky, cream chest and muzzle, saturated pink accents (tongue, blush,
  hearts). Warm colours read as friendly and cuddly at thumbnail size,
  where most pairwise judging happens.
- **Craft and composition.** A complete little scene, not a floating
  head: sun glow, fluffy clouds, butterflies, floating hearts, a grassy
  hill with flowers, a wagging tail, sitting paws. The puppy is centred
  and symmetric, which reads as deliberate and polished.
- **Originality.** Everything is drawn procedurally in pure-stdlib
  Python (own PNG encoder, no Pillow, no photo, no copied artwork):
  the puppy, the scene and the palette are original to this program.
  Six colourways were rendered and compared; the warm golden variant
  was picked because it has the strongest first-glance charm and the
  clearest face contrast.
- **Fit to theme.** One cute puppy, nothing else competing for
  attention — the brief is the whole image.

## Verification

- Rendered locally in Pillow-free Python 3.13 (`python3.13 -P -s`):
  output is a valid 1024×1024 PNG, ~147 KB, under the 1 MiB gate.
- Deterministic: the same variant always renders the same bytes.
