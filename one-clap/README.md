# ONE CLAP

Golconda Fort, India, 1687. A historical short in progress for @CalledtoServe.

The [film order](../ONE-CLAP-prompt-for-Codex.md) governs this build. Only the individual test sets are ready for review. The inherited timeline, titles, audio scripts and publishing text still belong to the previous production. Keep them out of previews. The copied takes, captions and mixed audio have been cleared.

## G0 · Passed on 27 December 2026 at 16:21 IST

Copied with `bash tools/new_film.sh one-clap on-the-wall` from main at `a81251a`. The source and the copy built independently. Both used empty mesh caches and full detail for the same control frame.

```sh
source /workspace/scratch/golden-env.sh
rm -f build/lens
bash lens/build.sh
SET=hall LENS_THREADS=2 LENS_SPP=8 build/lens still hall.jpg 360 640 22.4
```

Both JPEGs were byte-identical, with zero pixel difference. The eyes, patterned crown and crowd line up exactly. This frame checks the engine only.

| Frame | Points in chapter 12 order | Total | Weakest point |
| --- | --- | --- | --- |
| Hall, 22.40 s | 2 2 2 1 2 2 1 2 1 2 | 17/20 | 4 · The bright band on the crown draws the eye before the expression. |
