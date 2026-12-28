# ONE CLAP

Golconda Fort, India, 1687. A historical short in progress for @CalledtoServe.

The [film order](../ONE-CLAP-prompt-for-Codex.md) governs this build. The [G1 pictures](review/G1) include the [approved landscape study](review/G1/revised). [Watch G3](review/G3/ONE-CLAP-G3.mp4) · [Scored pictures](review/G3/pictures.jpg) · [Review notes](review/G3/README.md) · [Timeline](review/G3/timeline.jpg)

## 4K colour edition

See the [dialogue revision and delivery notes](review/uhd/README.md) for the revised narration, captions and 4K workflow. The previous [colour review](review/colour/) and [grey cut](review/G3/) remain available for comparison.

## G3 · Grey picture review

The grey film runs for 80 seconds at 270 × 480, 30 fps. This is a rebuild from `9b4c36c`. The saved [G2 source mix](public/audio/mix.wav) is unchanged. The original G2 export script reproduces the [approved G2 review](review/G2/ONE-CLAP-G2.mp3) byte for byte. G3 uses its 48 kHz WAV master throughout. The MP4 uses AAC for playback. The local MOV contains the exact PCM samples of that master.

The original score, word times and three tested headers remain intact. The derived picture clock adds 0.45 seconds to the jewel stage before the camp. The stage span is now 5.25 seconds over 6.5625 seconds of film, or 0.8×. The camera rests on the vacated settings for the final 0.45 seconds of that interval while the stones keep rolling. The tested sound flight covers 896.31 m in 2.61 s. After the terrace, the guard shot eases to the tested close-up position to prevent the long track's tangent from swinging behind him.

The project lens draws simple grey geometry with a directional key and fill. The three sets in chapter 18 supply the flight, map and animal forms. Remotion supplies the title and word layer. For this blocking pass, the torch ring is compressed to fit the frame, the climbers and followers are proxies, and the orbit and return titles are screen overlays. The short dissolves are temporary joins. The object matches, clothing, facial motion, crowds and animal movement need picture review. No G4 or 4K render has been started.

### G3 measurements

The MP4 decodes to 2,400 pictures, and the mean absolute change across the loop is 1.203/255. There were no alternating pairs or isolated frame jumps. The freeze detector flagged short holds on the scales, door, horse, shield and hand. The dark transition from the door to the eye includes 0.27 s of black at 45.43 s. The soundtrack measures −15.0 LUFS integrated with a −2.3 dBTP peak. The G2 master and the local MOV have identical decoded audio samples. These are signal measurements. No listening test or independent silent-viewer test was performed.

### Reproduce G3 locally

Run from `one-clap/` with the project's compiler, Embree 4, OIDN, ffmpeg, Chromium, Node and Python environment. The working directories under `out/` and `cache/` are local. The review outputs are saved in Git.

```sh
source /workspace/scratch/golden-env.sh
export OIDN=$(bash scripts/tools.sh "$OIDN")
export REMOTION_BROWSER_EXECUTABLE=/usr/bin/chromium
npm ci
bash scripts/assets.sh
bash scripts/grey.sh build
bash scripts/grey.sh words
bash scripts/grey.sh frames 0 2399
bash scripts/grey.sh finish
python3 scripts/g3_review.py
python3 checks/order.py
bash checks/film.sh out/grey.mp4
python3 checks/steps.py out/grey.mp4
```

Repeat the frames command after an interruption. It skips existing JPEGs. Move any incomplete or outdated frames out of `out/pics/` first and use the same command with the affected first and last frame numbers. When changing a cached model, give it a fresh cache name. The `finish` command validates both sequences and checks the exported picture count, dimensions, timing, loop and audio against G2. The scored images are extracted from the actual MP4.

The review uses `lens/g3.cpp` and `scripts/grey.sh` only. The inherited full-resolution movie plan is outside this gate.

## What is true, and what is our picture

The producer confirmed on 27 December 2026 that the quotations in chapter 3 had been checked against the source pages. This production uses those excerpts. The cloud network denied direct access to the four pages during casting.

* [T. W. Haig, *Historic Landmarks of the Deccan* (1907), chapter 11](https://en.wikisource.org/wiki/Historic_Landmarks_of_the_Deccan/Chapter_11) follows Khafi Khan. The barking dog and gold collar, flooded mines, bareback ride with at most twelve followers, palm, nearly seventy wounds, two surgeons and the emperor’s praise come from this account. The narration paraphrases the praise.
* S. Lane-Poole, *Aurangzib* (1893), chapter 11, also describes a bribe. He writes that “money and promises at last won the day” and that the officer “had charge of a postern gate, and admitted the enemy”. The accounts disagree about his identity, so the officer remains unnamed.
* [Siege of Golconda](https://en.wikipedia.org/wiki/Siege_of_Golconda) gives 28 January to 22 September 1687. The army and gun totals are estimates.
* [Golconda](https://en.wikipedia.org/wiki/Golconda) describes the clap. Its use as a warning is traditional. The 896 m camera path illustrates the effect without claiming a measured acoustic survey.
* [Golconda diamonds](https://en.wikipedia.org/wiki/Golconda_diamonds) gives the background to the Hope and Regent. The Koh-i-Noor’s origin remains uncertain.

The missing clap, scales, diamond ring, staging of the horse and fight under the dome, architecture in 1687, faces and clothes are artistic reconstructions. The [publishing draft](texts/post.md) repeats the historical qualifications.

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

## G1 revision · Golconda landscape

The historical landscape test is available as `SET=fort-detail`. It uses the original `Fort::show` and `rideCam` with the same cast, sunlight direction and flight timing. `SET=fort` reproduces the chapter 18 baseline. The three supplied headers, the engine and the film plan are unchanged.

The hill keeps its 118 m summit and two ring walls. A fixed displaced mesh, stacked granite, stone stairs, gatehouses, lime mouldings and patches of moss give the route landmarks. Broadleaf cutouts use the same mask for visibility and shadow rays. The set places 1,207 trees and 11,610 grass and flower clumps. Petals use the engine's subsurface scattering with a thin-petal backlight approximation. Shallow rainwater reflects the archway, with time-dependent ripples. The sun has a finite disc and the air carries slight daylight haze.

The steps, gateways, 121 houses, pennants, plant locations and recent rain are artistic choices. Their placement is not an archaeological reconstruction of 1687. Snow, alpine trees, lake scenery, sunset fog and glowing windows were excluded to preserve the historical setting and the late-morning light.

### Picture scores

The six frames finished on 27 December 2026 at 17:17 IST. Scores are out of 20 under the same ten criteria as the first G1 pass. The original and revised scores refer to picture quality.

| Seconds | Frame | Criteria 1–10 | Original | Revised | Weakest point |
| ---: | --- | --- | ---: | ---: | --- |
| 0.25 | Open hands | 2 2 2 2 2 2 1 2 1 2 | 18 | 18 | 7 · The arches have more depth. Their edges are still quite even. |
| 0.60 | Clap | 2 2 2 0 2 2 1 1 2 1 | 14 | 15 | 4 · The camera focuses on the fort. Finger contact stays blurred. |
| 0.83 | Leaving the gate | 2 2 2 1 2 1 1 2 0 1 | 10 | 14 | 9 · The trees streak past but do not yet react to the clap. |
| 1.75 | Ring walls | 2 2 2 1 2 2 1 2 1 1 | 13 | 16 | 4 · The stairs connect the gates. The sky takes nearly half the frame. |
| 2.55 | Summit | 2 2 2 1 1 1 1 2 1 1 | 11 | 14 | 4 · The flag marks the summit, but the pavilion still looks small. |
| 3.80 | Guard | 2 1 2 1 2 2 1 1 0 1 | 13 | 13 | 9 · The pose stays static. The original test costume remains. |

Two extra detail views use the inspection camera only. The wet threshold scores 14/20 (2 2 2 1 2 1 1 2 0 1). The reflections are faint. The verge scores 12/20 (2 2 2 1 1 1 1 1 0 1). The close view exposes stiff stems and grass blades.

The camera centre travelled 896.315 m between 0.60 and 3.21 seconds, averaging 343.416 m/s. A segment test at 1,200 samples per second through the static scene at 1.75 seconds found zero crossings from 0.60 through 3.80 seconds. This checks the camera centre against the scenery. It does not test finger contact or motion continuity between rendered stills.

### Reproduce the landscape test

Use the G1 build commands above. The empty cache variable disables persistent meshes. The last two commands are optional material inspections.

```sh
mkdir -p out/realism
export SET=fort-detail LENS_CACHE='' LENS_DETAIL=1 LENS_THREADS=2
LENS_SPP=8 build/lens still out/realism/fort.jpg 432 768 0.25,0.60,0.83,1.75,2.55,3.8
LENS_SPP=12 LENS_LOOK=0,.41,-10.7,0,.05,-14.1,28 build/lens still out/realism/water.jpg 640 360 .45
LENS_SPP=12 LENS_LOOK=2.15,.52,-25.6,3.12,.32,-27.2,35 build/lens still out/realism/verge.jpg 640 360 .83
```

## G2 · Voice and music review

[Voice with music](review/G2/ONE-CLAP-G2.mp3) · [Approved script changes in chapter 4](../ONE-CLAP-prompt-for-Codex.md#4-the-narration-these-words-exactly) · [Casting run](https://github.com/Prasadpolnatii/bible-shorts/actions/runs/52105385946)

The branch workflow recorded 30 complete takes for each of the 13 updated passages, using Chatterbox 0.1.7, built-in voice, exaggeration 0.55 and CFG 0.35. The script says “Some of the world’s most famous diamonds”, “One man woke up” and “two surgeons”. Alternate transcriptions of Razzaq are preserved in the take metadata. The caption uses Abdur Razzaq.

Twelve passages use one complete take each. E1 combines the first two sentences of E1-91 and the last sentence of E1-90. Both were recorded as complete passages. The slowest complete E1 measured 16.508 letters/s. The join is in the existing pause after “water”, at mel columns 200 and 178 respectively, producing 16.216 letters/s. The system adds quiet columns between sentences, leaves every spoken column intact and synthesizes the passage in one piece. The selected spectrograms are in `audio/takes/parts`. To reproduce the selection from the original release, extract the takes into a separate directory, run `checks/natural.py --cast DIR` in the voice environment, then `audio/comp.py DIR COMBINED`, `checks/natural.py --cast COMBINED` and `audio/choose.py DIR COMBINED`.

The score uses the two supplied themes in D Keeravani and the hand rhythm at 96 bpm. The dry three-burst clap has six darkening echoes under the dome. The musical bed drops away on “nobody”. A single drop follows “clapped”. The reading lasts 128 beats, exactly 80 seconds. This was the audio checkpoint before picture work began.

### Rebuild the sound

Use the environment from G0, with Chatterbox, faster-whisper, SpeechMOS v1.2.0 and the official UTMOS checkpoint available to the voice Python. `SPEECHMOS` can point to the local SpeechMOS checkout with `utmos22.pt` at its root. The audio scripts use the same FluidSynth orchestra as the source engine.

```sh
python checks/order.py
"$VOICE" audio/narrate.py
python audio/score.py --music-only
python audio/voice.py
"$VOICE" checks/natural.py
python audio/soundtrack.py --parts
python checks/flow.py
bash scripts/listen.sh
"$VOICE" checks/hear_mix.py out/ONE-CLAP-G2.wav
```

### Timing decision before G3

The revision to B1 adds six letters. At 16.5 letters/s its 71 letters plus the required 0.45 s and 1.60 s pauses take at least 6.353 s. With the original stage span of 4.8 s, a minimum stage speed of 0.8× and cues on half beats, the largest usable span is 5.9375 s, plus at most 0.3125 s of combined word offsets. All three constraints cannot hold together.

The music review preserves the original stage and uses the actual reading. The jewel and camp marks are 5.9375 and 12.5 s, giving a 0.731× ratio. The strict schedule rejects this combination. The audio-only mode allows this one exception. A proposed 0.45 s hold on the empty settings would provide a 5.25 s stage span for a 0.8× ratio. No camera or stage constant has been changed.

### Measured results

All [13 final readings](review/G2/natural.txt) passed the joined voice check, with 14.21–16.23 letters/s and UTMOS 4.412–4.512. The smallest measured drop between sentences was 32.1 dB. The processed voice varied by 1.115 dB across the 31 sentences. The median voice margin was 11.44 dB. The first ten seconds’ strongest effect was the clap.

The 48 kHz WAV master measured −15.00 LUFS integrated and −2.30 dBTP. The 1.60 s pause contains one drop. The two boundary samples match. Run `python checks/sound.py` after mastering for the word cues, final levels and silence checks. These are measurements. The listener judges the voice, music and name pronunciation.
