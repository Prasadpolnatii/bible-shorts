# One Clap · 4K colour master

The 80-second film uses the 2,400 colour frames at 2160 × 3840 and 30 fps. The opening camera flight, map and 0.45-second jewel hold use the G3 picture clock. The closing invitation is a gold SUBSCRIBE title with a bell. The narrator continues into the opening line on repeat.

## Dialogue edit

The delivery uses the same narrator and story as the colour review. Five alternate readings from the original recording session replace B1, C1, F1, H1 and K2. Only the final sentence from K2 is used. The original dialogue is subtracted from the stereo mix before the new voice is laid in. No voice recording is time-stretched. Phrases enter across the picture transitions. The longest break within the story now lasts 1.715 seconds around the cannon shot. A separate music and bell break follows the name at the end.

Each take is resampled at its original speed, matched with a broad equalizer and levelled by sentence. One short room response carries through the track. The 41 cards use the revised word onsets. Montserrat and Inter are drawn at full delivery resolution. Neither the channel watermark nor the old promotional line appears in this cut.

## Reproducing this version

1. Keep the selected WAV and JSON files from the original voice session in the local, ignored directory `audio/continuity/`. The five take IDs are B1-114, C1-89, F1-97, H1-113 and K2-98.
2. Run `bash scripts/uhd_sound.sh` from the film directory. This prepares the final mix, voice track, word times and caption data.
3. The picture render uses the 40 parts defined by `scripts/split.py`, with the 2160-pixel settings in the branch's render configuration. Run `bash scripts/get_plates.sh RUN_ID` to check and fetch completed pieces from the project workflow. Existing verified pieces are reused.
4. Run `python3 scripts/uhd_fonts.py` with fontTools and Brotli, then `python3 scripts/uhd_type.py` with Pillow. The font files are local to this project.
5. With fresh output directories, run `bash scripts/uhd_release.sh`. The edit groups neighbouring pieces when a dissolve crosses a boundary. The final mux checks every presentation timestamp on the 30 fps clock. For a changed edit, use a fresh `out/masters` directory so prior completed groups are not reused.
6. Run `python3 checks/continuity.py out/One-Clap-4K.mp4 MODEL_DIR` with faster-whisper and its small.en model. Use `python3 scripts/watch_page.py` to lay out the private watch page and timed transcript beside both encodes, the audio and the cover image.

The production checkpoint contains the code and caption times. The master, browser copy, mix and alternate recordings stay in the rendering workspace.
