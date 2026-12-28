"""Extract the scored pictures and the one-second contact sheet from the encoded review."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import cv2
import json
import sys

colour='--colour' in sys.argv
base=Path('review/colour' if colour else 'review/G3')
edition='Colour' if colour else 'G3'
suffix='-colour' if colour else ''
# One scored frame for each of the sixteen directed shots, in chapter 12 order.
shots=[
    (0.13,'Open palms','2222111112','The nearest fingers touch the edges of the picture.'),
    (1.77,'The sound flight','2221210111','The bare hillside and block houses make the climb feel empty.'),
    (4.03,'The guard','2222110112','The turban is stacked bands. The clasp needs a stronger edge.'),
    (9.57,'Deccan jewel','2211110111','The coastline reads more clearly than the tiny mine settings.'),
    (15.93,'The battery','2221210111','The gun has little detail at the muzzle and the ranks recede too quickly.'),
    (18.60,'Cannonball','2212110111','The unbroken wall surface flattens the impact.'),
    (22.80,'The alarm','2222110112','The dog silhouette reads. Its ear, coat and collar need more definition.'),
    (30.33,'Flooded mine','1211110111','The lamp and kegs read before the two defenders. The water is still a spray.'),
    (37.73,'Iron and gold','2222110111','The shallow pans and the coins have similar grey values.'),
    (40.63,'The bolt','2222110111','The bolt reads more clearly than the ring at this scale.'),
    (48.37,'The sword','2212110111','There is a small gap at the grip. The fingers need a closer fit.'),
    (53.70,'Twelve follow','2221210112','The followers are simple silhouettes. Their strides are hard to see.'),
    (55.23,'Time stands still','2222210112','The guard poses repeat. The arcs of the arrows need more separation.'),
    (63.90,'Alive','2112210112','The hand moves, but the sand does not yet gather under the fingers.'),
    (68.00,'The emperor','2221210111','The gate looks like a block from outside. The arch needs a deeper reveal.'),
    (73.97,'Abdur Razzaq','2211210111','The return flight reads. The invitation is still type over the landscape.'),
]
if colour:
    grades=[
      ('2222121112','The palms read against the gate. The fingertips still need sharper contours.'),
      ('2221211112','The path leads to the summit. The houses still have very plain roofs.'),
      ('2222221112','The sash and beard read clearly. The wrapped turban still looks rigid.'),
      ('2222121112','The blue facets stand out from the terrain. The settings look large on the map.'),
      ('2221221111','The iron muzzle stands out. The wooden carriage needs fittings.'),
      ('2212111111','The ball separates from the ground. Dust obscures the wall at impact.'),
      ('2222121112','The warm coat stands out against the night sky. The muzzle could use more texture.'),
      ('1222121111','The warm lamp separates the figures from the kegs. The water surface is too flat.'),
      ('2222221111','The weights are easy to distinguish. The background needs more detail.'),
      ('2222121111','The metal bolt reads against the wood. The hand could sit tighter on the handle.'),
      ('2222121111','The blade catches the light. The grip still looks stiff.'),
      ('2221211112','The rider stands out in torchlight. The followers share one pose.'),
      ('2222221112','The orbit separates rider and torches. The arrows need more separation.'),
      ('2122121112','The sand has grain but does not move with the fingers.'),
      ('2221221111','The palms and stone trim frame the arch. The emperor becomes small quickly.'),
      ('2221221111','The return to the gate reads. Distant buildings still look simplified.')]
    shots=[(t,name,*grade) for (t,name,*_),grade in zip(shots,grades)]
gold='#f3ca68';white='#f8f6ed';muted='#b9bbc1'
def font(size,bold=False):
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if bold else '')+'.ttf',size)
def contact(n,title,subtitle,h):
    sheet=Image.new('RGB',(1200,h),'#111317')
    d=ImageDraw.Draw(sheet)
    d.text((36,24),'ONE CLAP',font=font(36,True),fill=white)
    d.text((1164,32),'G3    /    '+title,font=font(22,True),anchor='ra',fill=gold)
    d.text((36,80),subtitle,font=font(20),fill=muted)
    d.line((36,119,1164,119),fill='#595650',width=1)
    return sheet,d
sheet,d=contact(16,'PICTURE REVIEW','Golconda Fort, 1687     /     16 shots     /     '+('Colour' if colour else 'Grey blocking')+'     /     Scores out of 20',2392)
strip,sd=contact(80,'TIMELINE','One frame each second, read left to right. Times are seconds from the start.',2430)
md=['# ONE CLAP · G3 picture review','','[Watch the film](ONE-CLAP-G3.mp4) · [Scored frames](pictures.jpg) · [One frame per second](timeline.jpg)','',
    'These are first-pass judgements of the 270 × 480 grey film. Each row scores one representative picture. Motion is judged from the neighbouring frames. The scores are for review and do not grant approval to continue.','',
    'Each criterion earns 0, 1 or 2 points. The order is recognition, depth, directional light, emphasis, scale, materials, surface detail, contact, movement and stopping power.','',
    '| Shot | Time | Frame | Criteria 1–10 | Total | Main weakness |','|---|---|---|---|---|---|']
if colour:
    md[0] += ' in colour'
    md[2] = '[Watch the film](ONE-CLAP-Colour.mp4) · [Scored frames](pictures-colour.jpg) · [One frame per second](timeline-colour.jpg)'
    md[4] = 'The 80-second colour review retains the G3 camera path and 0.45-second jewel hold. A bell and a single SUBSCRIBE title replace the spoken request. There is no channel watermark. The scores below are subjective and intended for picture review.'
cap=cv2.VideoCapture(str(base/f'ONE-CLAP-{edition}.mp4'))
picks={round(t*30):i for i,(t,*_) in enumerate(shots)}
marks=list(json.loads(Path('src/score.json').read_text())['marks'].values())
for n in range(2400):
    ok,bgr=cap.read()
    assert ok
    im=Image.fromarray(cv2.cvtColor(bgr,cv2.COLOR_BGR2RGB))
    if colour and n==34:
        im.save(base/'poster.jpg',quality=95)
    if n%30==12:
        sec=n//30
        x,y=36+(sec%10)*113,140+(sec//10)*285
        strip.paste(im.resize((108,192),Image.Resampling.LANCZOS),(x,y))
        sd.text((x,y+201),f'{sec:02d}.4 s',font=font(15,True),fill=muted)
    if n in picks:
        i=picks[n]; t,name,points,note=shots[i]
        assert marks[i]<=n/30<marks[i+1] and len(points)==10
        total=sum(map(int,points))
        x,y=36+(i%4)*286,144+(i//4)*558
        sheet.paste(im,(x,y))
        d.text((x,y+492),f'{i+1:02d}   {name}',font=font(17,True),fill=white)
        d.text((x,y+520),f'{n/30:05.2f} s',font=font(16),fill=muted)
        d.text((x+270,y+518),f'{total} / 20',font=font(17,True),fill=gold,anchor='ra')
        md.append(f'| S{i+1} | {n/30:.2f} s | {name} | {" ".join(points)} | **{total}/20** | {note} |')
sheet.save(base/f'pictures{suffix}.jpg',quality=95,subsampling=0)
strip.crop((0,0,1200,2380)).save(base/f'timeline{suffix}.jpg',quality=94,subsampling=0)
(base/'README.md').write_text('\n'.join(md)+'\n')
