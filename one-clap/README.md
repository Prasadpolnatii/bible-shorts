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

## G1 · Reference comparison ready for review

All 16 test frames finished on 27 December 2026 at 16:29 IST. Each matches its reference in composition. The 3.00 s jewel frame shows the most variation in fine gold texture. The tested files and their cameras remain unchanged. No G2 work or 4K rendering has started.

The score measures picture quality. A close match can still score low. The horse, for example, matches the reference but lacks a mane, tail and convincing contact with the ground.

The ten numbers follow chapter 12 in order. Each earns 0, 1 or 2 points for recognition, depth, lighting, emphasis, scale, materials, surface detail, contact, movement and stopping power. Movement is judged from the sampled poses and the set code. The last column names the weakest point. For the clap, the still alone cannot establish whether the fingers intersect.

Times are seconds within the named set. The difference column is the mean absolute RGB difference on a 0–255 scale after resizing the test frame to the matching reference crop. JPEG compression and resizing affect these figures.

| Set | Seconds | Frame | Criteria 1–10 | /20 | Difference | Weakest point |
| --- | ---: | --- | --- | ---: | ---: | --- |
| fort | 0.25 | Open hands | 2 2 2 2 2 2 1 2 1 2 | **18** | 1.58 | 7 · The arch edges look freshly cut. The distant fort is soft. |
| fort | 0.60 | Clap | 2 2 2 0 2 1 1 1 2 1 | **14** | 2.19 | 4 · The hill is sharp, but the fingertips blur into an X. |
| fort | 0.83 | Leaving the gate | 2 1 2 1 1 1 0 2 0 0 | **10** | 1.34 | 7 · The bare foreground looks like a single smooth surface. |
| fort | 1.75 | Ring walls | 2 2 2 1 1 1 1 2 0 1 | **13** | 1.39 | 9 · Both walls read clearly. Nothing reacts to the passing sound. |
| fort | 2.55 | Summit | 1 2 2 1 1 1 1 2 0 0 | **11** | 1.31 | 10 · The tiny pavilion loses attention to the blurred rocks. |
| fort | 3.80 | Guard | 2 1 2 1 2 2 1 1 0 1 | **13** | 2.26 | 9 · The raised arm is static. The guard has no turban yet. |
| jewel | 0.10 | Diamond close-up | 1 2 2 1 1 1 1 2 0 1 | **12** | 3.58 | 6 · Reflections of gold obscure the outline of the clear stone. |
| jewel | 1.30 | Gold settings | 2 2 2 1 1 2 1 2 0 2 | **15** | 4.95 | 4 · The rear stone is sharper than the larger stone in front. |
| jewel | 3.00 | Three stones | 1 1 2 1 1 2 1 2 0 1 | **12** | 12.73 | 1 · The three stones read first. The land is hard to recognise. |
| jewel | 5.00 | Deccan coast | 2 2 2 1 1 2 1 2 0 2 | **15** | 7.30 | 4 · Blue enamel defines the coast. The green marker is tiny. |
| beasts | 0.50 | Dog at rest | 2 1 1 2 1 1 1 1 1 1 | **12** | 1.67 | 7 · The curled tail has visible bends and the eye is a dot. |
| beasts | 2.20 | Bark | 2 1 1 1 1 1 0 1 2 1 | **11** | 1.68 | 7 · The bark reads clearly, but the open mouth has no interior. |
| beasts | 5.05 | Gallop 1 | 2 1 1 1 1 0 0 0 1 0 | **7** | 1.52 | 8 · No clear hoof shadow. The horse appears to float. |
| beasts | 5.30 | Gallop 2 | 2 1 1 2 1 0 0 0 2 1 | **10** | 1.55 | 6 · The stretched pose reads well. The glossy coat looks moulded. |
| beasts | 5.55 | Gallop 3 | 2 1 1 1 1 0 0 0 2 0 | **8** | 1.52 | 7 · The folded foreleg has a sharp bend and little muscle. |
| beasts | 5.80 | Gallop 4 | 2 1 1 1 1 0 0 0 2 0 | **8** | 1.51 | 8 · The hind legs seem to land without taking any weight. |

### Reproduce G1

The three headers are verbatim copies of chapter 18. The only other source changes register those sets in `lens/shots.h` and apply the three chapter 17 edits in `map/build_map.py`. The real map yielded 1881 × 1281 samples, heights from 0 to 1.65 km, 21 rivers and 62% land.

Run from `one-clap/` after the repository setup in chapter 17. Use a new cache for each set. The review sheets pair each crop from `ONE-CLAP-reference-pictures.jpg` on the left with the corresponding test on the right.

```sh
set -e
source /workspace/scratch/golden-env.sh
bash scripts/assets.sh
export OIDN=${OIDN:-$(bash scripts/tools.sh)}
rm -f build/lens
bash lens/build.sh
export LENS_DETAIL=1 LENS_THREADS=2
mkdir -p cache out/review
LENS_CACHE=$(mktemp -d cache/fort.XXXXXX) SET=fort LENS_SPP=8 build/lens still out/review/fort.jpg 432 768 0.25,0.60,0.83,1.75,2.55,3.8
LENS_CACHE=$(mktemp -d cache/jewel.XXXXXX) SET=jewel LENS_SPP=10 build/lens still out/review/jewel.jpg 432 768 0.1,1.3,3.0,5.0
LENS_CACHE=$(mktemp -d cache/beasts.XXXXXX) SET=beasts LENS_SPP=8 build/lens still out/review/beasts.jpg 480 480 0.5,2.2,5.05,5.3,5.55,5.8
```
