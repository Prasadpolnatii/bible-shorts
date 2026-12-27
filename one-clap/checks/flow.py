"""Report the mix dynamics and test the deliberate silences against the spoken clock."""
import json
import pathlib
import numpy as np
import soundfile as sf

R = pathlib.Path(__file__).resolve().parents[1]
score = json.loads((R / "src/score.json").read_text())
bed,sr = sf.read(R/"out/bed.wav")
music,_ = sf.read(R/"out/music.wav")
voice,_ = sf.read(R/"out/voice.wav")
mix,_ = sf.read(R/"public/audio/mix.wav")
nobody = score["said"]["G1"][9]
clapped = score["ends"]["G1"]
wake = score["said"]["H1"][0]
h = sr//10


def level(x):
    e = np.r_[0, np.cumsum(x.mean(1)**2)]
    i = np.arange(len(x)//h-4)*h
    return 10*np.log10((e[i+4*h]-e[i])/(4*h)+1e-12)


def span(x,a,b):
    return x[round(a*sr):round(b*sr)]


assert len(mix) == round(score["duration"]*sr)
assert wake-clapped >= 1.6-1e-6
for k,x in (("music",music),("music and effects",bed)):
    b = level(x)
    t = np.arange(len(b))/10
    keep = (t+.4<nobody) | (t>wake)
    d = b[8:]-b[:-8]
    idx = np.flatnonzero(keep[8:] & keep[:-8])
    pick = []
    for i in idx[np.argsort(-abs(d[idx]))]:
        if all(abs(i-j)>12 for j in pick):
            pick.append(i)
        if len(pick)==6:
            break
    print(k, "largest 0.8 s changes away from S10",[(round(i/10+.6,1),round(float(d[i]),1)) for i in map(int,pick)])
for x,start in [(bed,nobody),(mix,clapped)]:
    assert not span(x,start,clapped+.83).any()
    assert span(x,clapped+.83,clapped+1).any()
    assert not span(x,clapped+1,clapped+1.6).any()
first = np.max(abs(bed[:10*sr]),axis=1)
print(f"First ten seconds, largest effect at {first.argmax()/sr:.4f} s")
assert .60 <= first.argmax()/sr < .64
voiced = level(voice)>-27
margin = level(voice)[voiced]-level(bed)[voiced]
print(f"Median voice margin {np.median(margin):.2f} dB")
print(f"Seam {abs(mix[0]-mix[-1]).max():.6f} full scale")
print("1.60 s after clapped contains only the drop")
