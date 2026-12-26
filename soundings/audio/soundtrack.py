"""Two echo pitches, a bowed bass, a glass choir and a breaking wave. All original synthesis."""
from pathlib import Path
import numpy as np
import json, soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve
root=Path(__file__).resolve().parents[1]
score=json.loads((root/'src/score.json').read_text())
m=score['marks']
voice,sr=sf.read(root/'public/audio/voice.wav')
rng=np.random.default_rng(276)
bed=np.zeros((len(voice),2))
def lay(at,signal,pan=0):
    i=round(at*sr)
    n=min(len(signal),len(bed)-i)
    if n<=0:return
    bed[i:i+n]+=signal[:n,None]*np.sqrt([1-pan,1+pan])
def clock(seconds):
    return np.arange(round(sr*seconds))/sr
def tone(at,key,seconds,level,attack=.01,pan=0,glass=False):
    t=clock(seconds)
    freq=440*2**((key-69)/12)
    u=t*freq*2*np.pi+.08*np.sin(t*29)
    wave=np.sin(u)+.31*np.sin(u*(2.007 if glass else 2))+.17*np.sin(u*(4.25 if glass else 3.003))
    lay(at,level*wave*np.minimum(1,t/attack)*np.minimum(1,(seconds-t)/.28)*np.exp(-t/seconds*(5 if glass else 1.25)),pan)
def spray(at,length,low,high,gain,pan):
    t=clock(length)
    wave=sosfilt(butter(2,[low,high],btype='bandpass',fs=sr,output='sos'),rng.normal(size=len(t)))
    lay(at,gain*wave/np.std(wave)*np.sin(np.pi*t/length)**2,pan)
def ping(at,key,level=.033):
    for i in range(4):
        tone(at+i*.23,key,1.45,level*.41**i,.009,(-1)**i*.31,True)
def thump(at,gain):
    t=clock(1.55)
    lay(at,gain*np.sin(2*np.pi*(47*t+4.8*(1-np.exp(-23*t))))*np.exp(-3.6*t))
# The upward fourth of the alarm returns in long notes as the sky opens.
for i,k in enumerate('ABCDEFGHIJKLMNOPQRST'):
    at=m[k]
    stop=m.get(chr(ord(k)+1),score['duration'])
    if k in 'ABCDEFIRST':
        ping(at+.06,[74,69,74,76,77,81,74,81,74,69]['ABCDEFIRST'.index(k)])
    if k in 'EGIKOQS':
        spray(at-.49,1.06,190,3200,.011,.2)
    if k in 'CEGHJLOQ':thump(at,.088)
    if k=='N':continue
    chord=[(38,45,53),(34,41,48),(31,38,46),(33,40,50)][i//2%4]
    if k in 'OPQRST':chord=[(34,41,50),(36,43,52),(38,45,53),(41,48,57),(38,45,53),(38,45,52)][i-14]
    for j,n in enumerate(chord):
        tone(at+j*.12,n,stop-at+.69,[.035,.018,.013][j],.43,(j-1)*.34)
    if k in 'FGHOP':
        for side in [-1,1]:
            spray(at,stop-at+.71,110,910,.012,side*.8)
            spray(at+.21,stop-at,1200,6700,.006,side*.68)
    if k in 'LMOPQR':
        for j,n in enumerate([chord[2]+12,chord[1]+24,chord[2]+19]):
            tone(at+.17*j,n,stop-at+1,.013,.62,j*.7-.7)
    if k=='J':
        for j in range(4):
            a=at+.19+j*.43
            thump(a,.061);tone(a,57-j,1.2,.028,.004,j*.4-.6,True)
            spray(a,.48,370,2100,.013,j*.48-.72)
    if k=='O':
        for j in range(11):
            spray(at+.21*j,.15,74,970,.032,rng.uniform(-.78,.78))
# A breath of silence before the promise, then the two notes answer each other.
t=clock(1.8)
for side in range(2):
    ir=rng.normal(size=len(t))*np.exp(-t*4.2);ir[:2400]=0
    ir/=np.linalg.norm(ir)
    bed[:,side]+=.18*fftconvolve(bed[:,side],ir)[:len(bed)]
i=round(m['N']*sr)
bed[i-sr//3:i]*=np.linspace(1,0,sr//3)[:,None]
bed[i:i+sr]=0
ping(m['N']+1.64,69);ping(m['N']+2,74)
bed[-sr//3:]*=np.linspace(1,0,sr//3)[:,None]
# Make space for the initial consonant of “break” over the cracking timbers.
start=m["O"]+1.52
duck=np.exp(-((np.arange(len(bed))/sr-start)/.29)**4)
bed*=(1-.94*duck[:,None])
voice*=1+.31*duck
mix=voice[:,None]+bed*.81
sf.write(root/'public/audio/mix.wav',np.tanh(mix),sr)
