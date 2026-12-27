"""Screen raw takes with --cast DIR, or test the selected narration after joining.
Run in the voice environment with SPEECHMOS pointing at SpeechMOS v1.2.0 and utmos22.pt.
"""
import json
import os
import pathlib
import sys

import numpy as np
import soundfile as sf
import torch

R = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R/"audio"))
from cast import ORDER, pace, sentences


def model():
    if os.environ.get("SPEECHMOS"):
        d = pathlib.Path(os.environ["SPEECHMOS"])
        sys.path.insert(0, str(d))
        from speechmos.utmos22.strong.model import UTMOS22Strong
        rate = UTMOS22Strong()
        rate.load_state_dict(torch.load(d/"utmos22.pt", map_location="cpu", weights_only=True))
        return rate.eval()
    return torch.hub.load("tarepan/SpeechMOS:v1.2.0", "utmos22_strong", trust_repo=True)


def pitch(x, sr):
    """Median fundamental of voiced 50 ms windows via normalised autocorrelation."""
    stride = sr//50
    frames = np.lib.stride_tricks.sliding_window_view(x,sr//20)[::stride]
    frames = frames[np.std(frames,axis=1) > .012]
    frames = (frames-frames.mean(axis=1,keepdims=True))*np.hanning(frames.shape[1])
    corr = np.fft.irfft(abs(np.fft.rfft(frames,n=frames.shape[1]*2))**2)
    lo = sr//260
    lag = corr[:,lo:sr//70].argmax(axis=1)+lo
    good = corr[np.arange(len(lag)),lag] > .4*corr[:,0]
    return float(np.median(sr/lag[good])) if good.any() else 0.


def measure(path, words):
    x,sr = sf.read(path)
    def level(a,b):
        y = x[round(a*sr):round(b*sr)]
        return float(10*np.log10(1.e-12+np.mean(y*y))) if len(y) else 0.
    spans = [(s[0][1],s[-1][2]) for s in sentences(words)]
    levels = [level(a,b) for a,b in spans]
    rests = [round(b-a,3) for (_,a),(b,_) in zip(spans,spans[1:])]
    gaps = [min(levels[i:i+2])-level(a,b) for i,((_,a),(b,_)) in enumerate(zip(spans,spans[1:]))]
    data = dict(pace=pace(words), pitch=pitch(x,sr), levels=levels, rests=rests, gaps=gaps)
    return data,x,sr


def check(key, data, joined):
    bad = []
    if not 13 <= data["pace"] <= 16.5:
        bad.append("pace")
    if min(data["gaps"],default=99)<8 or min(data["rests"],default=1)<.04:
        bad.append("stop")
    if data["pitch"] <= 0:
        bad.append("pitch")
    if joined and any(a+.0001<b for a,b in zip(data["rests"],ORDER["rests"][key])):
        bad.append("short rest")
    if "mos" in data and data["mos"] < 4.35:
        bad.append("naturalness")
    return bad


@torch.inference_mode()
def screen(folder, rate):
    for p in sorted(folder.glob("*-*.json")):
        t = json.loads(p.read_text())
        if "ok" in t and not t["ok"]:
            from narrate import words_of
            aligned = words_of(ORDER["passages"][t["key"]],t["words"])
            if aligned:
                t.update(ok=True, heard=t["words"], words=aligned, pace=round(pace(aligned),1))
        if "ok" not in t or "metrics" in t or not t["ok"]:
            continue
        d,x,sr = measure(p.with_suffix(".wav"),t["words"])
        if not check(t["key"],d,False):
            d["mos"] = float(rate(torch.from_numpy(x.astype("f"))[None],sr))
        t["metrics"] = d
        t["failures"] = check(t["key"],d,False)
        print(t["name"],round(d["pace"],2),round(d["pitch"]), round(d.get("mos",0),3),t["failures"],flush=True)
        p.write_text(json.dumps(t)+"\n")


@torch.inference_mode()
def joined(rate):
    takes = R/"audio/takes"
    words = json.loads((takes/"words.json").read_text())
    chosen = json.loads((takes/"selected.json").read_text())
    previous, levels, good = None, [], True
    for k,line in ORDER["passages"].items():
        meta = json.loads((takes/"parts"/(chosen[k]+".json")).read_text())
        d,x,sr = measure(takes/f"{k}.wav",words[k])
        d["mos"] = float(rate(torch.from_numpy(x.astype("f"))[None],sr))
        bad = check(k,d,True)
        if not meta["ok"] or [w[0] for w in words[k]] != line.split():
            bad.append("script")
        if "mos" not in meta["metrics"] or check(k,meta["metrics"],False):
            bad.append("raw take")
        if previous and abs(previous-d["pitch"]) > 25:
            bad.append("pitch change")
        previous = d["pitch"]
        levels.extend(d["levels"])
        good &= not bad
        print(f'{k} {chosen[k]}   {d["pace"]:.2f} letters/s   {d["pitch"]:.1f} Hz   UTMOS {d["mos"]:.3f}   pauses {d["rests"]} s   drops {[round(v,1) for v in d["gaps"]]} dB   {bad or "ok"}')
    delta = max(levels)-min(levels)
    print(f"Sentence level range {delta:.3f} dB")
    return good and delta <= 1.5


if __name__ == "__main__":
    if sys.argv[1:2] == ["--cast"]:
        screen(pathlib.Path(sys.argv[2]),model())
    else:
        sys.exit(0 if joined(model()) else 1)
