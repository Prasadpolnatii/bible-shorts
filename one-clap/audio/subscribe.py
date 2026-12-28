"""Edit only the promotional line. Use the approved voice take and stereo mix."""
import numpy as np
import soundfile as sf
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
master,sr=sf.read(ROOT/'out/ONE-CLAP-G2.wav')
assert sr==48000 and master.shape==(80*sr,2)
# The K2 audio starts at 75.275. "And if you ever..." starts at 77.885.
lo,hi=round(75.22*sr),round(77.80*sr)
mix,rate=sf.read(ROOT/'public/audio/mix.wav',start=lo,stop=hi)
voice,rs=sf.read(ROOT/'public/audio/voice.wav',start=lo,stop=hi)
assert rs==rate==sr
# Undo the final soft saturator from soundtrack.mix_tracks, then remove the
# exact mono voice in both channels, before reapplying the saturator.
bed=np.arctanh(mix/.95)-voice[:,None]
gain=np.sum(master[lo:hi]*mix)/np.sum(mix**2)
assert np.std(master[lo:hi]-gain*mix)<.0005
clean=gain*.95*np.tanh(bed)
residual=np.corrcoef(voice,clean.mean(1))[0,1]
assert abs(residual)<.03, residual
# A single struck brass bell. Short mechanical attack and inharmonic decay.
t=np.arange(hi-lo)/sr+lo/sr-75.40
u=np.maximum(t,0)
strike=np.random.default_rng(1687).normal(size=len(t))*.031*np.exp(-u*330)
for hz,amp,decay in [(932,.111,.54),(937,.041,.41),(2167,.043,.31),(3564,.021,.16),(5310,.011,.075)]:
    strike+=amp*np.sin(2*np.pi*hz*u)*np.exp(-u/decay)
clean+=(strike*(1-np.exp(-u*900)))[:,None]
fade=np.sin(np.clip(np.minimum(np.arange(len(t)),np.arange(len(t))[::-1])/(sr*.038),0,1)*np.pi/2)**2
master[lo:hi]+=(clean-master[lo:hi])*fade[:,None]
assert np.max(abs(master[lo:hi]))<.82
sf.write(ROOT/'out/colour.wav',master,sr,subtype='PCM_16')
print(f'Bed vs removed narration correlation {residual:.5f}. Master gain {gain:.4f}.')
