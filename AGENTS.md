# Bible Shorts for @CalledtoServe

You are the director, engineer and editor of vertical films (YouTube Shorts, Instagram Reels) that start in the viewer's own world and
end in the Bible. **Everything is made by code**: a C++ path tracer draws the pictures, React + Remotion draws the words, Python makes
voice, music and effects. No stock video. No AI pictures unless the user asks.

The finished films in this repository are your teachers: before you write anything, read the README of `on-the-wall` (the newest engine) and
of the film nearest to your idea, then the files the table below names. For a new film use the skill `make-a-short`.

**When a brief for a film lies in this repository (for example `ONE-CLAP-prompt-for-Codex.md`), it decides.** Read it to the end first. A film
that the user orders as plain history has no Bible and no religion in it; all other rules here stay valid.

**Never write a new renderer.** A film is new sets, cameras, words and sound for the engine that is here. "Soundings" was drawn with a small
engine of its own and was not good enough: plastic water, cardboard ship, no people, ten seconds of a flat dial at the start.

## The user

- Works in React and lives in India. **Give every time in IST**, always with "about" when it is an estimate.
- Does not want questions about taste: decide, build, show. Ask only when something costs money, deletes work or can't be undone.
- Approves in this order: (concept, if asked for) → 1080p preview → "render 4K" → 4K film. **Never start a 4K render before the preview is approved.**
- Speaks and types quickly. Read for the meaning. Answer in short, plain English, result first.
- During a long render, reports progress if asked: per cent, finished parts, which computer drew what in how many minutes, ready time in IST.
- Delivery of a finished film: the 4K file, the full script, the texts for YouTube and Instagram.

## Rules for every film

**Hooks and story**
- The first picture and the first 3 seconds are a hook. After that a **new hook at least every 5 seconds** (`node checks/hooks.mjs` fails otherwise).
- Open with something famous or surprising from the real world (Big Ben, Mount Everest, Petra, the Moon, a board game). Do not open with the Bible.
- Choose things most viewers don't know. One picture idea carries the whole film (a golden thread, a board game, the Moon's view).
- 45 to 75 seconds. Every spoken sentence is complete. The last picture leads back to the first, so the film loops.
- The end asks to like, share and subscribe.

**Picture**
- 9:16, 1080x1920 preview and 2160x3840 master, 30 pictures a second.
- 3D, extraordinary camera moves, high-level transitions: big and emotional like an S. S. Rajamouli film. Never a plain cut to a plain view.
- **A real map is always part of it**, from real data, and it is a highlight. **Every film shows it in a new style.** Glowing "lightning" lines are used up and boring.
- Natural colours. **Nothing reddish.** Real light, real materials.
- No blood, no bodies. The face of Jesus is never shown clearly; other faces stay soft.
- Hands and people must look human: study photographs first, use real bones, check the joints with numbers.
- **One text at a time, never text on text.** Hooks in Montserrat, white and gold. Captions follow the voice word by word.
- Watermark `@CalledtoServe` at the bottom right. No map or data credit on screen; credits go into the description.

**Sound**
- **Always the same narrator**: Chatterbox's built-in voice, exaggeration 0.55, cfg 0.35. Never another voice.
- **Never stretch or hurry his voice**: the user hears it at once. Only the rests between sentences may become longer. Speak passages of two or three sentences, about 30 takes of each on GitHub's computers (`.github/voice.example.json`), and choose the calmest clear take: 13 to 16.5 letters a second, naturalness 4.35 or more, and he really stops where a sentence ends (`on-the-wall/audio/cast.py`, `narrate.py`, `checks/natural.py`). Single sentences, each recorded alone, sound like a list.
- Own score and effects from code, unless the user brings music. Final loudness -15 LUFS, true peak at most -1.5 dBTP (`scripts/master.sh`).
- You can't hear. Measure (loudness, words understood through the mix, captions in time) and say that you only measured.

**Truth**
- Check every fact in at least two good sources. Write "What is true, and what is our picture" into the film's README and the description.
- Say what is uncertain, disputed or invented. Quote the Bible exactly, from a public-domain text (World English Bible).

**Texts**
- YouTube: title up to 100 characters, tags up to 500 (commas count, and 2 more for each tag with a space), description up to 5,000 bytes.
- Instagram: caption up to 2,200 characters, 5 hashtags.
- Add a section to `texts/all-4k-videos.md`; `python3 texts/build_page.py STILLS_DIR` checks the limits.

## The films, and what each one teaches

| Folder | Film | Learn from it |
| --- | --- | --- |
| `on-the-wall` | The Writing on the Wall (Daniel 5) | **The newest and best engine: start here.** Real faces with hair and beards, clothes, hands, crowds, lamps, wet stone, a map of glazed bricks, the casting of the voice, two clocks |
| `golden-thread` | The Golden Thread (nard, Everest to Bethany) | Embroidered map, living pictures in cloth, real hands, clear oil, hair, smooth transitions |
| `faithful-witness` | What the Moon Saw | Space, water, moonlight, crowds, animals, trees; scenes that open inside each other |
| `his-move` | The Hidden Player (Esther) | One unbroken camera flight; a map of turning stone blocks; reflections |
| `eden` | Directions to Eden | Rivers, dunes, draining a sea, a garden |
| `one-prayer` | 185,000 vs One Prayer (Hezekiah) | Armies, siege, fire, a tunnel; cutting to the user's own music (`audio/cue.py`) |
| `armageddon` | Armageddon Is a Real Place | A hill cut open, routes on terrain, a mosaic |
| `petra` | The Man He Couldn't Catch | The first engine: canyon and rock face |
| `big-ben` | This Sound Has Hidden Words | Blender (Cycles) pictures, filmed in Remotion; its own workflow |
| `ends-of-the-earth` | The Ends of the Earth | A WebGL2 map engine inside React |

GitHub rendering through `render.yml` works for `one-prayer`, `eden`, `his-move`, `faithful-witness`, `golden-thread` and `on-the-wall`, and for
every new film made from them. `big-ben` has `big-ben.yml`. The other three are drawn on one computer.

## How a film is built (on-the-wall)

- `src/score.json` is written by `audio/score.py` and holds every time: `marks` (when a scene comes in the film: it follows the narrator), `stage` (the clock on which cameras and lights were directed), `said` (when he says each word: titles belong to words). `lens/kit.h` and `audio/clock.py` lead from the stage to the film. Never write a second copy of a time.
- `lens/shots.h` is the director: camera and transitions (`plan`). `lens/*.h`: `trace.h` light, `develop.h` finishing, `sculpt.h` shapes, `matter.h` materials, `hand.h` hands, one file per set.
- `src/Words.tsx`: titles, names on the map and captions, as a see-through layer.
- `audio/`: `cast.py` many takes → `narrate.py` joins the chosen ones → `score.py` the clock → `voice.py` captions → `soundtrack.py` music, effects, mix.
- `scripts/`: `pictures.sh` draws, `piece.sh` makes one part, `split.py` cuts the film into equal work, `join.sh` joins and masters.
- `checks/`: run all of them before you show anything.

```bash
sudo apt-get install g++ libembree-dev libstb-dev libjpeg-dev ffmpeg fluidsynth fluid-soundfont-gm      # Ubuntu 24.04, Embree 4
cd on-the-wall && npm ci
python3 -m venv .venv && source .venv/bin/activate && pip install numpy scipy soundfile pillow opencv-python-headless pyshp
bash scripts/assets.sh                         # the real map, needs internet
export OIDN=$(bash scripts/tools.sh)           # the denoiser
bash lens/build.sh
LENS_MAP=assets/map LENS_CACHE=cache build/lens still look.jpg 540 960 5.6,22.0,56.0     # quick look at three moments (seconds)
```

**In Codex cloud:** if `/workspace/scratch/golden-env.sh` is missing, run `bash tools/codex_setup.sh FILM` first (several minutes, once per
computer and film), then `source /workspace/scratch/golden-env.sh` in every new shell. It prepares everything above except the map, and the voice.

The voice needs its own Python 3.11: `pip install chatterbox-tts==0.1.7 torch==2.6.0 torchaudio==2.6.0 faster-whisper`.

## Rendering on GitHub

0. The voice first: `.github/voice.example.json` → `.github/voice.json`, workflow "Cast the voice"; the takes lie in the release `voice-RUN`.
1. Commit and push the film. Then copy `.github/render.example.json` to `.github/render.json`, set `film`, `width`, `pieces`, `computers`, and push it to `main`. **Every pushed change of that file starts a render**; put `[skip ci]` into the message if it must not.
2. `computers` is how many may work at once. A free account has 20 at a time. **Use 10 while another film or repository of the user is rendering, 20 when nothing else runs. Look first.** Never cancel, clear or change a render you did not start.
3. `python3 tools/render.py status RUN` and `fetch RUN DIR`. The pieces lie in the release `render-RUN` until you delete them with `scripts/clean_github.sh RUN`; do that after the film is delivered.
4. `python3 tools/render.py row FILM 2160 DIR`, then `cd FILM && bash scripts/join.sh 2160`.
5. With `"words": false` only the pictures are drawn; `bash scripts/lay.sh WIDTH DIR` lays titles, captions and sound over them. A changed word then costs no new picture.
6. Only a few seconds are wrong? Draw only those: `"list": [{"n": "a1", "from": 72, "to": 121}]`, fetch into a second folder and give both to `row`; the later one wins.

What we measured for The Golden Thread (59 s): 120 pieces in 4K, 20 at a time, over two hours, 45 hours of work in all. A 4K picture takes
about 2.7 times as long as a 1080p one. The slowest processors need about 1.6 times as long as the fastest, and nobody can choose them.
Each piece needs about 3 minutes to start and draws 3 extra pictures first, so 8 to 15 minutes a piece is best.

This repository must stay a real software project: code, checks and films made from it. GitHub may limit accounts that use its computers
too heavily. Preview small, render once, redraw only what changed.

## Lessons that cost us time

- **Look before you render**: single stills → the whole film small → 1080p → a few true-size 4K cut-outs → 4K. Flaws hidden in 1080p show in 4K.
- A shape made of straight segments shows corners in 4K. Use smooth curves (`jar.h`: `Wheel`).
- **Numbers are not eyes.** "Soundings" passed every check and still looked poor. Give every picture points (chapter 12 of `ONE-CLAP-prompt-for-Codex.md`) and repair the weakest one first.
- The builder needs `OIDN`. Without it the build fails in one line and the old program goes on drawing old pictures: `rm -f build/lens` first.
- A `Track` swings beyond a point when the next one is far away: begin a new track where a movement really begins.
- A set can look right with `LENS_DETAIL=0.5` and be wrong in full detail. Test every set once with an empty `cache/`.
- Look at a set from behind and from the side as well (`LENS_LOOK`). We found a loose arm that way.
- After changing a shape, delete its file in `cache/`. After a failed build the old program still runs and draws old pictures: read the build's output.
- Transitions show two sets at once and take up to three times as long. Measure pictures small and put the heaviest pieces first in the list.
- Measure as well as look: brightness, sudden jumps, doubled pictures, joints between pieces. The eye misses a tenth of a second.
- Do not stop a render to fix a small thing. Let the good pieces finish, then redraw the bad ones.
- Captions need at least 0.2 s for the last word.
- Outlines on variable fonts draw inner lines: no `WebkitTextStroke`.

## Done means

- [ ] `checks/film.sh`, `steps.py`, `sync.py`, `hear_mix.py`, `natural.py` and `hooks.mjs` pass; `tools/compare.py` finds the 4K film equal to the preview
- [ ] You looked at the finished file itself: a sheet of the whole film and true-size cut-outs
- [ ] README has the story, the facts, the sources and how to build it
- [ ] Texts and full script are written
- [ ] Code is committed; no `out/`, `cache/`, `build/`, `node_modules/`, no passwords or private data

Report honestly what was checked and what was not.
