"""ONE CLAP. The 96 bpm sketch uses the two supplied themes and one recurring hand rhythm.
python audio/soundtrack.py --guide    # stage-only rehearsal, no spoken words
python audio/soundtrack.py --parts    # follows the selected recordings
"""
import pathlib
import sys
import numpy as np
import soundfile as sf
from scipy.ndimage import maximum_filter1d, minimum_filter1d, uniform_filter1d
from scipy.signal import butter, sosfiltfilt
from instruments import SR, bandpass, env, frame_drum, highpass, lowpass, place, rng, taiko
from orchestra import Part
from score import STAGE, BEAT, beat

ROOT = pathlib.Path(__file__).resolve().parents[1]
GUIDE = "--guide" in sys.argv
if GUIDE:
    M = STAGE
    film = lambda s:s
else:
    from clock import SCORE,film
    M = SCORE["marks"]
    assert SCORE["stage"] == STAGE and SCORE["beat"] == BEAT
DUR = M["end"]
N = round(DUR*SR)
TAIL = 3
S = lambda name,offset:film(STAGE[name]+offset)


def word(key,idx,scene,offset):
    return S(scene,offset) if GUIDE else SCORE["said"][key][idx]


def end(key,scene,offset):
    return S(scene,offset) if GUIDE else SCORE["ends"][key]


NOBODY = word("G1",9,"door",3.05)
CLAPPED = end("G1","door",3.9)
BARK = S("night",3.0)
BLAST = S("months",-.74)
JUMP = np.ceil((end("B1","camp",-1.6)+.03)*2/BEAT)*BEAT/2
RHYTHM = [0,3,6,8,10,11,14]
FORT = "D3:2 A3:1 Bb3:1 A3:4 F3:1.5 G3:.5 A3:1 C#4:1 D4:4"
MAN = "A4:1.5 Bb4:.5 A4:1 G4:1 F4:1 E4:1 D4:2 D5:1.5 C#5:.5 Bb4:1 A4:1 A4:4"


def buf():
    return np.zeros((N + TAIL * SR, 2))


def circle(x):
    """What still rings after the end belongs to the beginning: the film runs in a circle."""
    y = x[:N].copy(); r = x[N:]; y[: len(r)] += r; return y


def secs(d):
    return np.arange(int(d * SR)) / SR


def rush(d, lo, hi, peak=0.6, pan=(0, 0)):
    """Air rushing past: noise whose colour rises and falls."""
    n = int(d * SR); t = np.arange(n) / n; x = rng.standard_normal(n); out = np.zeros(n); steps = 28
    for k in range(steps):
        a, b = k * n // steps, (k + 1) * n // steps; c = lo * (hi / lo) ** np.exp(-((k / steps - peak) / 0.33) ** 2); out[a:b] = bandpass(x[max(0, a - 800) : b], c * 0.6, c * 1.7)[-(b - a) :]
    out *= np.where(t < peak, (t / peak) ** 2.2, ((1 - t) / (1 - peak)) ** 1.6); p = np.linspace(pan[0], pan[1], n); return np.stack([out * np.cos((p + 1) * np.pi / 4), out * np.sin((p + 1) * np.pi / 4)], 1) * 1.6


def burst(d, lo, hi, fall, attack=0.004):
    t = secs(d); return np.stack([bandpass(rng.standard_normal(len(t)), lo, hi) for _ in range(2)], 1) * (np.minimum(1, t / attack) * np.exp(-t * fall))[:, None]


def knock(f=1900, d=0.09, size=1.0):
    """Glazed brick on glazed brick."""
    t = secs(d); return size * (sum(g * np.sin(2 * np.pi * f * m * t + m) * np.exp(-t * k) for m, g, k in ((1, 1, 60), (1.62, 0.6, 80), (2.41, 0.4, 110))) * 0.5 + bandpass(rng.standard_normal(len(t)), 700, 5200) * np.exp(-t * 140))


def stone(size=1.0, f=170):
    """Something heavy lands."""
    t = secs(0.55); return size * (np.sin(2 * np.pi * np.cumsum(f * 0.45 + f * np.exp(-t * 40)) / SR) * np.exp(-t * 14) + 0.7 * bandpass(rng.standard_normal(len(t)), 140, 1700) * np.exp(-t * 26))


def gold(f=1250, d=2.2, size=1.0):
    """Struck gold: a long pure ring."""
    t = secs(d); return size * sum(g * np.sin(2 * np.pi * f * m * t + m) * np.exp(-t * k) for m, g, k in ((1, 1, 2.0), (2.76, 0.55, 3.4), (5.4, 0.28, 6), (8.93, 0.12, 10))) * np.minimum(1, t / 0.002)


def heart(size=1.0):
    t = secs(0.42); one = lambda s: np.where(t > s, np.sin(2 * np.pi * np.cumsum(46 + 40 * np.exp(-np.maximum(0, t - s) * 45)) / SR) * np.exp(-np.maximum(0, t - s) * 17), 0); return size * (one(0) + 0.7 * one(0.19))


def splash(size=1.0):
    t = secs(1.3); return size * (bandpass(rng.standard_normal(len(t)), 260, 6200) * np.exp(-t * 7) * np.minimum(1, t / 0.008) + np.sin(2 * np.pi * np.cumsum(300 * np.exp(-t * 9) + 70) / SR) * np.exp(-t * 11) * 0.8 + 0.5 * bandpass(rng.standard_normal(len(t)), 900, 4200) * np.exp(-((t - 0.32) / 0.16) ** 2))


def follow(x, seconds):
    """Loudness over time."""
    n = int(seconds * SR); return np.sqrt(uniform_filter1d(x**2, n).clip(1e-12))


def make_room(voice, bed, clear=11.0):
    """The music bows to the narrator, slowly: it begins to go down a little before he speaks, stays down through his short breaths and
    comes back over more than a second, so that nobody hears it move. Only the part of the sound where words live is touched."""
    low = sosfiltfilt(butter(2, 220, "low", fs=SR, output="sos"), bed, axis=0); high = sosfiltfilt(butter(2, 5600, "high", fs=SR, output="sos"), bed, axis=0); mid = bed - low - high
    speech = follow(sosfiltfilt(butter(2, [350, 4500], "band", fs=SR, output="sos"), voice), 0.5); speech = maximum_filter1d(speech, int(1.1 * SR)); talk = np.clip((speech - 0.010) / 0.035, 0, 1)
    need = np.clip(speech / (follow(mid.mean(1), 0.45) * 10 ** (clear / 20)), 0.22, 1); gain = 1 - talk * (1 - need); gain = minimum_filter1d(gain, int(0.30 * SR)); gain = np.exp(sosfiltfilt(butter(1, 0.75, "low", fs=SR, output="sos"), np.log(np.r_[gain[::-1][: 4 * SR][::-1], gain, gain[: 4 * SR]])))[4 * SR : -4 * SR].clip(0.2, 1)
    quick = np.clip(speech / (follow(mid.mean(1), 0.08) * 10 ** ((clear - 4) / 20)), 0.35, 1); quick = sosfiltfilt(butter(1, 6, "low", fs=SR, output="sos"), 1 - talk * (1 - np.minimum(1, quick / gain))).clip(0.35, 1)          # a single loud blow may not cover a word
    return low * (1 - 0.18 * talk)[:, None] + mid * (gain * quick)[:, None] + high * np.sqrt(gain)[:, None]


def clap(dome=True):
    out = np.zeros((round(.38*SR),2))
    for i in range(3):
        place(out,burst(.115,900,3500,74,.0004),i*.009,1-.18*i)
    if dome:
        direct = out.copy()[:int(.14*SR)]
        for i in range(1,7):
            place(out,lowpass(direct,4200*.79**i),.035*i,.44*.81**i)
    return out/np.max(abs(out))


def hands(out,when,count,gain):
    """Separate pairs of hands scatter across the stereo field."""
    for i in range(count):
        x = clap(False)[:int(.135*SR)].mean(1)
        place(out,x,when+rng.normal(0,.006 if count < 10 else .025),
              gain*rng.uniform(.72,1.1)/np.sqrt(count),rng.uniform(-.86,.86))


def rhythm(a,b):
    for i in range(int(np.ceil(2*(b-a)/BEAT))):
        if i%16 in RHYTHM:
            yield a+i*BEAT/2


def theme(part,melody,at,vel):
    for event in melody.split():
        name,length = event.split(":")
        dur = float(length)*BEAT
        part.note(name,at,dur*.98,vel)
        at += dur


def music():
    out = buf()
    parts = {}
    def p(name):
        return parts.setdefault(name,Part(name))
    # The swell breaks the instant the wave reaches the ear.
    a,b = M["clap"],M["guard"]
    p("violins").note("D4",a,b-a-.08,102).swell(a,b,12,116)
    for i,t in enumerate(np.arange(a+.1,b-.19,BEAT/4)):
        place(out,frame_drum("doum" if i%4==0 else "tak"),t,.035+i*.005)
    for t in rhythm(a+.31,b):
        hands(out,t,3,.08)
    for i,t in enumerate(np.arange(M["jewel"],JUMP,BEAT/2)):
        p("santur" if i%2 else "harp").note(("D5","A5","F5","E5","C#5","D5")[i%6],t,.41,65+i%3*7)
    for t in rhythm(M["camp"],M["shot"]-.17):
        hands(out,t,200,.24)
        place(out,taiko(),t,.12)
    p("trombones").chord("D2 A2 D3",M["camp"],M["shot"]-M["camp"]-.17,86)
    for i,t in enumerate(np.arange(M["night"],BARK-.6,BEAT/2)):
        p("pizz").note(("D3","A3","D4","C#4")[i%4],t,.14,79)
    for t in rhythm(BARK,S("night",5.4)):
        hands(out,t,3,.16)
    for i,n in enumerate(("F4","G4","A4","D5")):
        p("reed").note(n,S("tunnel",-1.04)+i*BEAT/3,.19,72)
    p("cello").note("D3",M["tunnel"],BLAST-1.3-M["tunnel"],92)
    # Both complete statements extend naturally beneath the next scene.
    for name in ("strings","horns"):
        theme(p(name),FORT,M["months"],89 if name=="strings" else 79)
        p(name).swell(M["months"],M["door"],62,105).swell(M["door"],NOBODY,105,1)
        p(name).swell(M["emperor"],M["emperor"]+1.4,54,89)
        theme(p(name),FORT,M["emperor"],76)
    for t in [word("H1",4,"wake",1.2),word("H1",7,"wake",2.2),word("H1",9,"wake",2.9)]:
        place(out,frame_drum("doum"),t,.31)
        place(out,stone(.09,210),t)
    # A single rising choir follows the horse and cuts out in mid-bar.
    c = p("choir")
    c.chord("D3 A3 D4",M["ride"],M["still"]-M["ride"],95).swell(M["ride"],M["still"],27,124)
    theme(c,MAN,M["ride"],89)
    theme(p("reed"),MAN,M["dawn"],86)
    c.swell(M["emperor"],M["today"],46,80)
    theme(c,FORT,M["emperor"],70)
    for i,t in enumerate(rhythm(M["today"],DUR-BEAT)):
        hands(out,t,1+i*2,.14+.008*i)
    for name,part in parts.items():
        x = part.play(DUR+TAIL)
        if name=="choir":
            mute(x,M["still"],M["emperor"])
        if name=="reed":
            mute(x,M["emperor"],DUR)
        out += x
    return circle(out)


def mute(x,a,b):
    """True silence inside the interval with 12 ms cosine ramps outside."""
    i,j = max(0,round(a*SR)), min(len(x),round(b*SR))
    x[i:j] = 0
    for y in (x[:i][::-1], x[j:]):
        n = min(len(y),round(.012*SR))
        y[:n] *= np.sin(np.linspace(0,np.pi/2,n))[:,None]**2


def bark(f):
    t = secs(.28)
    amp = env(len(t),.012,.235)**1.5
    phase = np.cumsum(f*(.64+.53*np.exp(-((t-.06)/.05)**2)))*2*np.pi/SR
    voiced = sum(np.sin(n*phase)/np.sqrt(n) for n in range(1,10))
    throat = bandpass(rng.standard_normal(len(t)),380,2100)
    return amp*np.tanh(.9*voiced+throat)*(.8+.2*np.sin(phase*.48))


def effects():
    x = buf()
    put = lambda t,y,g=1,p=0:place(x,y,t,g,p)
    put(DUR-.48,rush(.93,190,860),.057)
    put(M["clap"],clap(),.89)
    put(M["clap"]+.02,rush(2.59,230,1900,.62,(-.75,.75)),.135)
    for i in range(15):
        put(film(1.75)+rng.uniform(0,.31),burst(.16,270,1700,27),.083)
    put(M["guard"],lowpass(clap(False),1800),.21)
    put(S("guard",.7),knock(470),.069)
    put(word("A1",15,"guard",1.1),gold(2120,1.25),.026)
    for i in range(3):
        t = JUMP+i*.45
        put(t-.12,knock(2300),.044,-.6+.6*i)
        put(t,gold([1175,1760,1397][i],1.3),.097,-.6+.6*i)
        for k in range(5):
            put(t+.16+.21*(1-.56**k),knock(890+130*i),.08*.64**k)
    a = M["shot"]
    put(a,burst(1.5,58,3600,9,.001),.72)
    put(a,taiko(),.54)
    put(a+.08,rush(.86,160,2300,.66,(-.7,.65)),.33)
    put(a+.9,stone(1.1,127),.48)
    put(a+.9,burst(1.3,80,2100,5),.49)
    for i in range(20):
        put(a+.96+rng.uniform(0,.6),stone(.13,rng.uniform(260,940)),.35,rng.uniform(-.9,.9))
    for t in np.arange(M["night"],BARK-.62,BEAT/2):
        put(t,knock(320),.084)
    for i,f in enumerate([285,310,246]):
        put(BARK+i*.38,bark(f),.255)
    for i in range(36):
        put(BARK+i*2.2/36,burst(.19,120,1400,21),.125,np.sin(i*.13))
    put(word("D1",15,"night",6),gold(),.047)
    put(word("E1",2,"tunnel",.65),stone(),.2)
    put(word("E1",11,"tunnel",3.3),splash(),.21)
    put(BLAST-1.65,burst(.65,1700,7900,4,.15),.13)
    put(BLAST,burst(1.55,49,4200,6),.64)
    put(BLAST,taiko(),.5)
    put(BLAST+.04,rush(.86,120,1600,.32),.28)
    put(S("months",1.24),rush(1.83,1250,4600,.48,(-.7,.6)),.077)
    put(word("F1",12,"months",4.35),stone(.31,245))
    for i in range(2):
        put(word("F1",15,"months",5.5)-.55+.27*i,gold(1140+i*395,.95),.056)
    put(word("F1",15,"months",5.5),gold(1740),.08)
    t = word("G1",2,"door",.85)
    put(t,burst(.51,240,1500,2,.1),.118)
    put(t+.4,knock(258),.17)
    put(word("H1",7,"wake",2.2),rush(.55,1160,5150),.144)
    put(word("H1",9,"wake",2.9),knock(240),.18)
    for i,t in enumerate(rhythm(M["ride"],M["still"])):
        put(t,stone(1,163),.24+i*.014,(-1)**i*.35)
        put(t+.055,knock(354),.15)
    put(M["still"],np.sin(2*np.pi*73.42*secs(M["dawn"]-M["still"]))*env(int((M["dawn"]-M["still"])*SR),.09,.65),.042)
    for t in np.arange(M["still"],M["dawn"]-.34,.8):
        put(t,heart(),.215)
    put(S("still",2.22), lowpass(clap(),1090),.27)
    put(M["dawn"],rush(2.3,220,890),.06)
    put(word("I1",16,"dawn",5.6),burst(.35,450,1700,9),.065)
    put(M["emperor"],knock(380),.064)
    put(word("J1",4,"emperor",1.3),rush(.74,600,2100),.06)
    put(S("today",1.6),rush(DUR-M["today"]-2,210,1310,.61,(.72,-.72)),.078)
    return circle(x)
def main():
    score = highpass(music(),30)
    fx = highpass(effects(),28)
    score *= .047/np.sqrt(np.mean(score**2))
    for a,b in [(M["shot"],M["night"]),(M["still"],M["dawn"]),(DUR-BEAT,DUR)]:
        mute(score,a,b)
    for track in (score,fx):
        mute(track,NOBODY,M["wake"] if GUIDE else SCORE["said"]["H1"][0])
        mute(track,BARK-.5,BARK)
        mute(track,BLAST-1,BLAST)
    mix_tracks(score,fx)


def mix_tracks(score,fx):
    voice = np.zeros(N) if GUIDE else sf.read(ROOT/"public/audio/voice.wav")[0]
    bed = make_room(voice,score+fx)
    if not GUIDE:
        # Balance phrases over a rolling second. Keep the narrator in front of
        # both the brass and the low drums, which fall below the speech band.
        v = follow(voice, .9)
        b = follow(bed.mean(1), .9)
        talk = np.clip((v-.024)/.04,0,1)
        under = np.clip(v / (b*10**(11/20)),.16,2.1)
        balance = uniform_filter1d(np.log(under)*talk, int(.55*SR))
        bed *= (10**(.75/20)*np.exp(balance))[:,None]
    # Wind at the pavilion and soft torch air between the three dry hits.
    wind = np.random.default_rng(1687)
    for start,stop in [(M["guard"],M["jewel"]), (M["wake"],M["ride"])]:
        n = int((stop-start)*SR)
        air = bandpass(wind.normal(size=n),130,660)*env(n,.28,.42)
        place(bed,air,start,.038,-.15)
    # Taper the breath across the sample boundary of the loop.
    fade = np.sin(np.linspace(0,np.pi/2,144))[:,None]**2
    bed[:144] *= fade
    bed[-144:] *= fade[::-1]
    # Suppress even filter tails. A single water drop punctuates the absence of the clap.
    mute(bed,NOBODY,CLAPPED+1.60)
    mute(bed,BLAST-1,BLAST)
    mute(bed,BARK-.5,BARK)
    t = secs(.17)
    drop = np.sin(2*np.pi*(680*t+3100*t*t))*np.exp(-t*36)*env(len(t),.004,.04)
    place(bed,drop,CLAPPED+.83,.065,-.22)
    mix = .95*np.tanh(bed+voice[:,None])
    out = ROOT/"out"
    out.mkdir(exist_ok=True)
    dest = out/"stage-guide.wav" if GUIDE else ROOT/"public/audio/mix.wav"
    sf.write(dest,mix,SR)
    if "--parts" in sys.argv:
        for k,v in dict(music=score,fx=fx,voice=np.stack([voice,voice],1),bed=bed).items():
            sf.write(out/f"{k}.wav",v,SR)
    print(dest,DUR,"s, drop at",CLAPPED+.83,"peak",abs(mix).max())
    for a,b in zip(STAGE,list(STAGE)[1:]):
        clip = slice(round(M[a]*SR),round(M[b]*SR))
        db = lambda x: round(10*np.log10(1e-12+np.mean(x[clip]**2)),1)
        print(a, "voice",db(voice),"bed",db(bed),"mix",db(mix))


if __name__ == "__main__":
    main()
