"""Speak the script in the channel's own narrator voice: Chatterbox's built-in voice, the same one as the map Shorts.

    pip install chatterbox-tts==0.1.7 torch==2.6.0 torchaudio==2.6.0     # Python 3.11
    python audio/narrate.py [ID ...]    # -> audio/takes/ID.wav, only the missing ones

About half a minute a line on a plain CPU. The chosen takes are kept in audio/takes; delete one to speak it again,
then run audio/hear.py to write its word times into audio/takes/words.json (audio/voice.py cuts and captions by them).
"""
import pathlib
import sys

OUT = pathlib.Path(__file__).resolve().parent / "takes"

# id: (seed, line[, seconds of it that are used])
LINES = {
  "A": [
    85,
    "What if your depth finder showed you this?"
  ],
  "B": [
    85,
    "The water is twenty fathoms deep."
  ],
  "C": [
    85,
    "Moments later, it's only fifteen."
  ],
  "D": [
    85,
    "The bottom is coming up fast."
  ],
  "E": [
    85,
    "Both readings are in the Bible."
  ],
  "F": [
    85,
    "A storm swept Paul's ship away from Crete."
  ],
  "G": [
    85,
    "For days, they saw neither sun nor stars."
  ],
  "H": [
    85,
    "On the fourteenth night, around midnight, the sailors sensed land."
  ],
  "I": [
    85,
    "They measured the depth twice."
  ],
  "J": [
    85,
    "Then they dropped four anchors from the stern."
  ],
  "K": [
    85,
    "They longed for daylight."
  ],
  "L": [
    85,
    "But Paul had already told them what would happen."
  ],
  "M": [
    85,
    "He said an angel of God had spoken to him."
  ],
  "N": [
    85,
    "They would lose the ship, but nobody would die."
  ],
  "O": [
    85,
    "The ship ran aground and began to break apart."
  ],
  "P": [
    85,
    "Some swam. Others rode pieces of the wreck."
  ],
  "Q": [
    85,
    "All two hundred and seventy six made it to shore."
  ],
  "R": [
    85,
    "That island was Malta."
  ],
  "S": [
    85,
    "Like, share and subscribe."
  ],
  "T": [
    85,
    "Now watch those numbers again."
  ]
}

def main():
    import torch
    import torchaudio
    from chatterbox.tts import ChatterboxTTS

    OUT.mkdir(parents=True, exist_ok=True)
    model = ChatterboxTTS.from_pretrained(device="cpu")
    for key in sys.argv[1:] or LINES:
        if (OUT / f"{key}.wav").exists():
            continue
        seed, line, *used = LINES[key]
        torch.manual_seed(seed)
        wave = model.generate(line, exaggeration=0.55, cfg_weight=0.35)
        torchaudio.save(str(OUT / f"{key}.wav"), wave[:, : round(used[0] * model.sr)] if used else wave, model.sr)
        print("spoke", key, flush=True)


if __name__ == "__main__":
    main()
