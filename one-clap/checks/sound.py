"""Acceptance measurements on the voice track, captions and exported G2 master."""
import json
import pathlib
import sys
import numpy as np
import soundfile as sf

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"audio"))
from cast import ORDER,sentences
from score import BEAT,STAGE,SCENES,AFTER,beat

score = json.loads((ROOT/"src/score.json").read_text())
words = json.loads((ROOT/"audio/takes/words.json").read_text())
marks = score["marks"]
assert score["stage"] == STAGE and score["beat"] == BEAT
assert abs(marks["guard"]-marks["clap"]-2.61)<1e-7
assert marks["clap"] == .60
assert marks["end"] % (4*BEAT) == 0
for k,scene in SCENES.items():
    if k != "A1":
        assert beat(score["said"][k][0]) == marks[scene]
for k,(scene,lag) in AFTER.items():
    assert abs(score["ends"][k]+lag-marks[scene])<.0001
for a,b in zip(STAGE,list(STAGE)[1:]):
    ratio=(STAGE[b]-STAGE[a])/(marks[b]-marks[a])
    if a=="jewel":
        print(f"Map timing for review {ratio:.3f}x")
    else:
        assert .799999<=ratio<=1.250001
voice,sr = sf.read(ROOT/"public/audio/voice.wav")
levels = []
starts = {}
for k,cut,stop,at in score["voice"]:
    assert cut == 0 and stop is None
    assert [w[0] for w in words[k]] == ORDER["passages"][k].split()
    for w,t in zip(words[k],score["said"][k]):
        assert abs(at+w[1]-t)<.0001
        starts[t] = w[0]
    for sentence in sentences(words[k]):
        a,b = at+sentence[0][1],at+sentence[-1][2]
        clip = voice[round(a*sr):round(b*sr)]
        levels.append(10*np.log10(np.mean(clip**2)+1.e-12))
for k,n in zip(words,list(words)[1:]):
    assert score["said"][n][0]-score["ends"][k]>=ORDER["rests"][k][-1]-.0001
for card in json.loads((ROOT/"src/captions.json").read_text()):
    for w in card["words"]:
        assert starts[w["at"]]==w["text"]
print(f"{len(levels)} sentences, voice level range {np.ptp(levels):.3f} dB")
assert np.ptp(levels)<=1.5
# The unfinished final sentence feeds back into the opening in the loop.
tail=voice[round(score["ends"]["K2"]*sr):]
print(f"After the final word {len(tail)/sr:.3f} s, peak {abs(tail).max():.6f}")
assert abs(tail).max() < .01 and not tail[-round(.25*sr):].any()
x,s = sf.read(ROOT/"out/ONE-CLAP-G2.wav")
assert sr == s == 48000 and len(x)==len(voice)==round(marks["end"]*sr)
print(f"{len(x)} samples, loop step {np.max(np.abs(x[-1]-x[0])):.6f}")
a = round(score["ends"]["G1"]*sr)
assert not x[a:a+round(.83*sr)].any()
assert x[a+round(.83*sr):a+sr].any()
assert not x[a+sr:a+round(1.6*sr)].any()
print("Only the water drop breaks the 1.6 s pause.")
