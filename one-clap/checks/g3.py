"""Verify the actual review export, including G2 reference, audio sync and the loop."""
import hashlib
import json
from pathlib import Path
import subprocess as sp
import sys
import cv2
import numpy as np
import soundfile as sf

movie=sys.argv[1]
wav=Path('public/audio/mix.wav')
assert hashlib.sha256(wav.read_bytes()).hexdigest()=='29d827d346139397e1496ae0d97d6b275f3bb87099a1371f0d4fbd2435c7edc0'
data=json.loads(Path('src/score.json').read_text())
clock=json.loads(Path('out/g3-clock.json').read_text())
assert clock['marks']==data['marks'] and clock['stage']['hold']==.45
assert abs(clock['stage']['camp']-clock['stage']['jewel']-5.25)<1e-6
master=Path('out/ONE-CLAP-G2.wav')
assert hashlib.sha256(master.read_bytes()).hexdigest()=='928be7ef27915e8d663acc4195378b5718704d44c881a8d99c39ffdee7927cd8'
ref,sr=sf.read(master,dtype='float32')
assert sr==48000 and ref.shape==(3840000,2)
colour='--colour' in sys.argv
if colour:
    alt,rate=sf.read('out/colour.wav',dtype='float32')
    assert rate==sr and alt.shape==ref.shape
    lo,hi=round(75.22*sr),round(77.8*sr)
    assert np.array_equal(ref[:lo],alt[:lo]) and np.array_equal(ref[hi:],alt[hi:])
    voice,_=sf.read('public/audio/voice.wav',start=lo,stop=hi)
    assert abs(np.corrcoef(voice,alt[lo:hi].mean(1))[0,1])<.03
    ref=alt
i=round(sr*data['ends']['G1'])
assert not ref[i:i+round(.83*sr)].any() and ref[i+round(.83*sr):i+sr].any()
assert not ref[i+sr:i+round(1.6*sr)].any()
streams=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',movie]))['streams']
v,a=streams
assert (v['width'],v['height'],v['r_frame_rate'],v['nb_frames'])==(270,480,'30/1','2400')
assert float(v['duration'])==float(a['duration'])==80 and a['sample_rate']=='48000' and a['channels']==2
audio=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-xerror','-i',movie,'-vn','-f','f32le','-']),np.float32).reshape(-1,2)
assert audio.shape==ref.shape,audio.shape
corr=np.corrcoef(ref.ravel()[::10],audio.ravel()[::10])[0,1]
assert corr>.995,corr
cap=cv2.VideoCapture(movie)
for n in range(2400):
    ok,f=cap.read()
    assert ok,n
    if not n:first=f
    if colour:
        if n in (90,294,420,687,1170,1670,1790,2110,2280):
            assert cv2.cvtColor(f,cv2.COLOR_BGR2HSV)[:,:,1].mean()>20,n
        # In the watermark region only the full-width caption gradient can
        # remain. Its alpha must be constant across the row.
        png=cv2.imread(f'out/colourWords/element-{n:04}.png',-1)
        assert np.ptp(png[453:467,200:259,3].astype(int),axis=1).max()<=2,n
assert not cap.read()[0]
diff=cv2.absdiff(first,f).mean()
print(f'{n+1} frames, 270x480, 30 fps, 80 s. Loop mean absolute difference {diff:.3f}/255.')
print(f'G2 master SHA-256 verified. Export correlation at zero offset {corr:.6f}.')
assert diff<2.5,diff
