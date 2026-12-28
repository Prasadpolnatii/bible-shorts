"""One Clap, final dialogue edit. Run after voice.py and subscribe.py.
All movements are in original, unstretched samples, at natural pauses only.
"""
from pathlib import Path
import json
import numpy as np
import soundfile as sf
from scipy import signal, ndimage
from voice import gentle_s, CARDS, HEARD, SR, ROOT, SCORE

# A number is the new onset of a phrase. The index is its first word.
# Lead the new scene into the tail of the previous shot.
edit={
 'A1':(None,[(0,.12)]),
 'B1':('B1-114',[(0,5.52)]),
 'C1':('C1-89',[(0,11.65),(9,14.94),(12,16.36)]),
 'D1':(None,[(0,19.35),(6,21.85),(10,23.91)]),
 'E1':(None,[(0,26.34)]),
 'F1':('F1-97',[(0,33.02),(7,35.73),(13,38.08)]),
 'G1':(None,[(0,39.59),(6,42.30)]),
 'H1':('H1-113',[(0,45.37),(4,46.83),(6,47.97)]),
 'H2':(None,[(0,51.39),(4,54.07)]),
 'I1':(None,[(0,57.02),(10,59.95),(13,62.23)]),
 'J1':(None,[(0,64.42),(6,67.24)]),
 'K1':(None,[(0,72.28)]),
 'K2':('K2-98',[(5,77.93)])
}
def rms(x):
    return np.sqrt(np.mean(x*x)+1e-12)
def sec(t):
    return round(SR*t)
def taper(x,n):
    ramp=np.sin(np.linspace(0,np.pi/2,n))**2
    x[:n]*=ramp
    x[-n:]*=ramp[::-1]

def read(k,alt):
    folder=ROOT/'audio'
    if alt:
        name=folder/'continuity'/alt
        words=json.loads(name.with_suffix('.json').read_text())['words']
        assert [w[0] for w in words]==[w[0] for w in HEARD[k]]
    else:
        name=folder/'takes'/k
        words=HEARD[k]
    x,s=sf.read(name.with_suffix('.wav'))
    assert x.ndim==1 and SR%s==0
    x=signal.resample_poly(x,SR//s,1)
    x=signal.sosfilt(signal.butter(2,64,fs=SR,btype='high',output='sos'),x)
    return x,words

def main():
    # Match the long-term spectral balance of the takes. Retain individual
    # formants and articulation with broad bands and a small correction.
    clips={}
    colour=[]
    for k,(alt,changes) in edit.items():
        x,w=read(k,alt)
        edges=[80,240,500,1100,2300,4650,8200,11000]
        f,y=signal.welch(x[sec(w[changes[0][0]][1]):],fs=SR,nperseg=2048)
        bands=np.array([np.sum(y[(f>=a)&(f<b)]) for a,b in zip(edges,edges[1:])])
        colour.append(10*np.log10(bands/bands.sum()))
        clips[k]=x,w
    target=np.median(colour,axis=0)
    v=np.zeros(sec(80.))
    old=0
    words={}
    ranges=[]
    for (k,(alt,changes)),profile in zip(edit.items(),colour):
        x,w=clips[k]
        correction=np.clip((target-profile)*.55,-2.4,2.4)
        eq=signal.firwin2(513,[0,145,360,780,1640,3320,6200,9400,24000],
            10**(np.r_[1.7,correction+[2.9,1,.0,.3,.86,0,-.3],0]/20),fs=SR)
        x=signal.fftconvolve(x,eq,mode='same')
        words[k]=[None]*len(w)
        for part,(i,t) in enumerate(changes):
            j=changes[part+1][0] if part+1<len(changes) else len(w)
            a=max(0,sec(w[i][1]-.085))
            b=min(len(x),sec(w[j-1][2]+.11))
            if i: a=max(a,sec((w[i-1][2]+w[i][1])/2))
            if j<len(w): b=min(b,sec((w[j-1][2]+w[j][1])/2))
            z=x[a:b].copy()
            shift=sec(t)-sec(w[i][1])
            for n in range(i,j):
                words[k][n]=[w[n][0],round(w[n][1]+shift/SR,4),round(w[n][2]+shift/SR,4)]
            # Compress only louder syllables, then ride complete sentence levels.
            energy=ndimage.uniform_filter1d(z*z,sec(.16)).clip(1e-10)**.5
            z*=np.maximum(1,energy/.096)**(-.44)
            gains=[];positions=[];start=i
            for u in range(i,j):
                if u==j-1 or w[u][0].endswith('.'):
                    l,r=sec(w[start][1])-a,sec(w[u][2])-a
                    gain=.144/rms(z[l:r])
                    gains.extend([gain]*2);positions.extend([l,r])
                    ranges.append((l+a+shift,r+a+shift))
                    start=u+1
            z*=np.interp(np.arange(len(z)),positions,gains)
            taper(z,sec(.003 if a==0 else .016))
            assert a+shift>=old,(k,t,(old-a-shift)/SR)
            v[a+shift:b+shift]=z
            old=b+shift
        print(k,alt,words[k][changes[0][0]],words[k][-1])
    v=gentle_s(np.tanh(v*1.06))
    levels=[20*np.log10(rms(v[a:b])) for a,b in ranges]
    print('Sentence level range',np.ptp(levels),'dB')
    assert np.ptp(levels)<1.5
    # A single very short room around the whole read, including across edits.
    rng=np.random.default_rng(1687)
    tt=np.arange(sec(.46))/SR
    h=rng.normal(size=tt.size)*np.exp(-tt*19)*np.clip((tt-.014)*78,0,1)
    h=signal.sosfilt(signal.butter(2,[160,4700],fs=SR,btype='band',output='sos'),h)
    h*=.047/np.linalg.norm(h)
    h[sec(.023)]+=.027
    h[sec(.038)]+=.018
    room=signal.fftconvolve(v,h)[:len(v)]
    room*=.006/rms(room)
    v+=room
    # Recover the original stereo music and effects, including the original
    # pauses and accents, without ever reconstructing the underlying score.
    master,s=sf.read(ROOT/'public/audio/mix.wav')
    dry,s0=sf.read(ROOT/'public/audio/voice.wav')
    bell,s1=sf.read(ROOT/'out/colour.wav')
    reference,s2=sf.read(ROOT/'out/ONE-CLAP-G2.wav')
    assert s==s0==s1==s2==SR
    bed=np.arctanh(master/.95)-dry[:,None]
    a,b=sec(75.22),sec(77.8)
    scale=np.sum(reference[a:b]*master[a:b])/np.sum(master[a:b]**2)
    bed[a:b]=np.arctanh(bell[a:b]/(scale*.95))
    assert np.max(abs(v[a:b]))<.0001
    # Keep the cannon and blast clear. Gently soften only the music that
    # masks words at their new times, with a long release across breaths.
    env=ndimage.uniform_filter1d(v*v,sec(.24)).clip(0)**.5
    speak=ndimage.maximum_filter1d(np.clip((env-.014)/.075,0,1),sec(.45))
    speak=ndimage.uniform_filter1d(speak,sec(.39))
    bed*=1-.09*speak[:,None]
    final=.95*np.tanh(bed+v[:,None])
    sf.write(ROOT/'out/continuous-voice.wav',v,SR,subtype='PCM_24')
    sf.write(ROOT/'out/dialogue-mix.wav',final,SR,subtype='PCM_24')
    (ROOT/'out/final-words.json').write_text(json.dumps(words,indent=1))
    write_cards(words)

def write_cards(words):
    original=json.loads((ROOT/'src/g3.json').read_text())
    titles=original['titles'][:18]
    times={0:(.75,1.385),1:(3.56,5.30),5:(12.245,12.93),6:(14.95,16.32),7:(16.36,17.94),
           8:(21.85,23.86),9:(24.92,26.27),10:(31.49,32.96),11:(33.07,33.99),
           12:(38.47,39.54),13:(39.56,40.32),14:(55.78,56.96),15:(59.92,62.13),
           16:(62.91,64.34),17:(72.59,75.11)}
    for i,(a,b) in times.items():
        titles[i].update({'from':a,'to':b})
    titles.append({'from':75.36,'to':77.77,'top':810,'sub':'','rows':[dict(text='SUBSCRIBE',gold=True,size=153)]})
    cards=[]
    for k,line in CARDS.items():
        n=0
        for piece in line.split('|'):
            row=piece.split()
            tokens=words[k][n:n+len(row)]
            n+=len(row)
            if row[0].startswith('~'):continue
            assert all(w and w[0]==word.strip('*') for word,w in zip(row,tokens)),row
            content=[dict(text=w[0],gold='*' in word,at=w[1]) for word,w in zip(row,tokens)]
            cards.append({'from':tokens[0][1],'to':round(tokens[-1][2]+.26,4),'words':content})
    events=sorted(cards+titles,key=lambda r:r['from'])
    for item,nxt in zip(events,events[1:]):
        if 'words' in item and 'words' in nxt:
            nxt['from']=max(nxt['from'],round(item['words'][-1]['at']+.18,4))
        item['to']=min(item['to'],nxt['from'])
        assert item['from']<item['to'],item
        if 'words' in item:assert item['to']-item['words'][-1]['at']>.155,item
    content=dict(titles=titles,cards=cards)
    (ROOT/'src/final-cards.json').write_text(json.dumps(content,indent=1)+'\n')
if __name__=='__main__':main()
