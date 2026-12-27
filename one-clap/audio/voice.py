"""Lay the narrator's passages on the film's clock, whole, and write the caption timing.

    python audio/score.py && python audio/voice.py     # audio/takes -> public/audio/voice.wav, src/captions.json

The narrator is the channel's own: Chatterbox's built-in voice, exaggeration 0.55, cfg 0.35 (see narrate.py), with the channel's
"voice B" tone. A passage is never cut: he speaks it in one breath, and the pictures wait for him.
"""
import json
import pathlib
import subprocess

import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, sosfiltfilt

SR = 48000
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
SCORE = json.loads((ROOT / "src" / "score.json").read_text())
TAKES = HERE / "takes"
HEARD = json.loads((TAKES / "words.json").read_text())
TONE = "highpass=f=50,lowshelf=g=6:f=170:w=0.7,equalizer=f=3200:t=q:w=1:g=1.5"
# "|" = new caption card, "*" = gold, "~" = written on the picture or in a title already: no caption
CARDS = {
    "A1": "~One clap at this gate, | and a *guard hears it | on top of that *hill. | ~Almost a kilometre away.",
    "B1": "This is *Golconda, in *India. | Some of the world's | most famous *diamonds | came from its mines.",
    "C1": "~In sixteen eighty-seven, | an *emperor came to take it. | ~A hundred guns. | ~A hundred thousand men.",
    "D1": "One night, | they climbed the wall. | ~One stray dog barked. | The king gave it | ~a collar of gold.",
    "E1": "They packed *gunpowder | under the wall. | The defenders crept in, | with *water. | It blew up | ~the wrong way.",
    "F1": "~After eight months, | the wall *still stood. | So the emperor | stopped using *iron. | He used | ~gold.",
    "G1": "~One officer | opened one small *door. | And that night, | *nobody clapped.",
    "H1": "One *man woke up. | No *armour. | A *sword, a *shield, | a horse without a saddle.",
    "H2": "*Twelve men followed him. | An *army stood | in front of him.",
    "I1": "In the morning, | they found him | under a *palm tree. | ~Nearly seventy wounds. | And he was | ~alive.",
    "J1": "The emperor sent him | two *surgeons. | He said, | one more *man like this, | and *Golconda would have | been much harder to take.",
    "K1": "~His name was Abdur Razzaq.",
    "K2": "~Please like, share, and subscribe. | And if you ever stand | at that *gate...",
}


def load(name):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(TAKES / f"{name}.wav"), "-af", f"aresample={SR},{TONE}", "-ac", "1", "-f", "f32le", "-"], check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.float32).astype(float)


def gentle_s(x, limit=0.085):
    """Holds back only the sharpest "s" sounds: the 4.3-10 kHz band, and only where it rises above `limit`."""
    band = sosfiltfilt(butter(2, [4300, 10000], "band", fs=SR, output="sos"), x); level = np.sqrt(sosfiltfilt(butter(1, 45, "low", fs=SR, output="sos"), band**2).clip(1e-9)); return x + band * (np.minimum(1, (limit / level) ** 0.75) - 1)


def main():
    n = round(SCORE["duration"] * SR); out = np.zeros(n); cards = []; ready = {}; last = []
    for take, a, b, at in SCORE["voice"]:
        if take not in ready:                                                        # one level for the whole passage, a slow and shallow hand on it
            x = load(take); env = np.sqrt(sosfilt(butter(1, 4, "low", fs=SR, output="sos"), x**2).clip(1e-9)); x = x * np.minimum(1, (np.maximum(env, 0.02) / 0.07) ** (1 / 2.2 - 1)); ready[take] = x * 0.16 / np.sqrt(np.mean(x[np.abs(x) > 0.01] ** 2))
        x = ready[take]; seg = x[int(a * SR) : int(b * SR) if b else None].copy(); r, f = int((0.012 if a else 0.004) * SR), int((0.05 if b else 0.02) * SR); seg[:r] *= np.linspace(0, 1, r); seg[-f:] *= np.linspace(1, 0, f); k = int(at * SR); m = min(len(seg), n - k); out[k : k + m] += seg[:m]
        words = [w for w in HEARD[take] if w[1] >= a - 0.12 and (not b or w[1] < b)]; first = HEARD[take].index(words[0]); i = 0
        assert CARDS[take].translate(str.maketrans("", "", "~*|")).split() == [w[0] for w in HEARD[take]]
        for part in CARDS[take].split("|"):
            says = part.split(); here = [(s, HEARD[take][i + j]) for j, s in enumerate(says)]; i += len(says)
            if i - len(says) < first or i > first + len(words) or says[0].startswith("~"): continue
            card = [{"text": s.replace("*", ""), "gold": "*" in s, "at": round(at + w[1] - a, 3)} for s, w in here]; end = at + here[-1][1][2] - a
            cards.append({"from": card[0]["at"], "to": round(end + 0.30, 3), "words": card})
        assert i == len(HEARD[take]), f"{take}: the caption cards have {i} words, he says {len(HEARD[take])}"
        last.append((take, round(at + words[-1][2] - a, 2)))
    cards.sort(key=lambda c: c["from"])
    for c, d in zip(cards, cards[1:]): c["to"] = round(min(c["to"], d["from"] - 0.04), 3)
    cards[-1]["to"] = round(min(cards[-1]["to"], SCORE["duration"] - 0.02), 3)
    out = gentle_s(np.tanh(out * 1.05))
    # End the quiet tail at the measured end of "clapped" and honour the full pause.
    k = round(SCORE["ends"]["G1"]*SR)
    out[k-96:k] *= np.linspace(1,0,96)
    out[k:k+round(1.60*SR)] = 0
    (ROOT / "public" / "audio").mkdir(parents=True, exist_ok=True); sf.write(ROOT / "public" / "audio" / "voice.wav", out, SR, subtype="PCM_16"); (ROOT / "src" / "captions.json").write_text(json.dumps(cards, indent=1) + "\n")
    spoken = [(w[1] + at - a, w[2] + at - a) for take, a, b, at in SCORE["voice"] for w in HEARD[take] if w[1] >= a - 0.12 and (not b or w[1] < b)]; gaps = sorted((round(q[0] - p[1], 2), round(p[1], 2)) for p, q in zip(sorted(spoken), sorted(spoken)[1:]))
    print("voice peak", round(float(np.abs(out).max()), 2), "|", len(cards), "caption cards | passages end", last, "| longest pauses", gaps[-4:])


if __name__ == "__main__":
    main()
