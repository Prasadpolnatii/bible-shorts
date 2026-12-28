"""Local G3 assembly. Keep picture and title layers separate until the last pass."""
import json
import sys
from pathlib import Path
import cv2
import numpy as np

cv2.setNumThreads(1)
score=json.loads(Path("out/g3-clock.json").read_text())
marks, cues=score["marks"], score["stage"]
colour='--colour' in sys.argv
pics,words=('colour','colourWords') if colour else ('pics','words')
fps=30
frames=round(fps*marks["end"])
def picture(i):
    p=Path(f"out/{pics}/{i:05}.jpg")
    rgb=cv2.imread(str(p))
    if rgb is None or rgb.shape!=(480,270,3) or not p.read_bytes().endswith(b'\xff\xd9'):
        raise ValueError(f"Incomplete picture {i}")
    return rgb
def overlay(i):
    rgba=cv2.imread(f"out/{words}/element-{i:04}.png",cv2.IMREAD_UNCHANGED)
    if rgba is None or rgba.shape!=(480,270,4):
        raise ValueError(f"Incomplete title frame {i}")
    return rgba

# Short overlaps on picture changes only. The soundtrack and word layer are continuous.
# The hold ends on the camp mark, so only the incoming tent frames dissolve there.
joins={}
def join(sec, length=6, incoming=False):
    cut=int(np.ceil(sec*fps-.00001))
    start=cut if incoming else cut-length//2
    for i in range(start,start+length):
        x=(i-start+1)/(length+1)
        joins[i]=(cut,x*x*(3-2*x))
join(marks['camp'],6,True)
for key in ('night','tunnel','months','door','ride','emperor','today'):
    join(marks[key],8)
for sec in (cues['bark']-.57,cues['bark']+.62,cues['bark']+2.2,marks['months']+2.78,
            marks['door']+1.69,marks['wake']+1.34,cues['sword']-.26,cues['shield']-.21,
            cues['shield']+.48,marks['emperor']+2.02):
    join(sec,5)

for i in range(frames):
    p=picture(i)
    if i in joins:
        cut,k=joins[i]
        prev,after=(p,picture(cut)) if i<cut else (picture(cut-1),p)
        p=cv2.addWeighted(prev,1-k,after,k,0)
    # The last six frames settle onto the opening exposure and dust pattern.
    if i>=frames-6:
        k=(i-frames+7)/6
        p=cv2.addWeighted(p,1-k,picture(0),k,0)
    text=overlay(i)
    alpha=text[:,:,3:4].astype(np.float32)/255
    # Fade the overlay into the loop. Frame zero has no text.
    alpha*=min(1,(frames-1-i)/5)
    p=np.rint(p*(1-alpha)+text[:,:,:3]*alpha).astype(np.uint8)
    sys.stdout.buffer.write(p.tobytes())
