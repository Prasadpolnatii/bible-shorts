"""Draw native vector letters at delivery resolution from the dialogue clock."""
from pathlib import Path
from functools import lru_cache
from PIL import ImageFont
import json,math

data=json.loads(Path('src/final-cards.json').read_text())
lines=['''[Script Info]
ScriptType: v4.00+
PlayResX: 2160
PlayResY: 3840
WrapStyle: 2
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Main,ClapWords,210,&HFFFFFF,&HFFFFFF,&H00160F09,&H990A0502,0,0,0,0,100,100,0,0,1,2,4,5,0,0,0,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text''']
def time(sec):
    n=round(100*sec)
    return f'0:{n//6000:02d}:{n//100%60:02d}.{n%100:02d}'
def add(level,a,b,tags,text):
    lines.append(f'Dialogue: {level},{time(a)},{time(b)},Main,,0,0,0,,{{{tags}}}{text}')
@lru_cache(maxsize=80)
def font(face,size):
    return ImageFont.truetype(f'out/uhd-fonts/Clap{face}.ttf',size)
def width(text,size,face='Title'):
    return font(face,size).getlength(text)
def tags(size,face,colour):
    return rf'\fnClap{face}\fs{round(size*1.219)}\1c&H{colour}&'
def place(a,b,x,y,size,face,text,col,fade=96,span=90,dy=18):
    x,y=round(x),round(y)
    pos=rf'\move({x},{y+dy},{x},{y},0,{span})\fad({min(68,span)},{fade})'
    base=tags(size,face,col)+pos
    add(0,a,b,base+r'\1a&HFF&\3c&H06070A&\3a&H3A&\bord22\blur36\shad9',text)
    add(1,a,b,base+r'\bord3.3\3a&H5B&\blur1.2\xshad0\yshad7\4a&H40&',text)

def caption(card):
    t=card['from']
    y=630 if 45.3<=t<50.93 or 56.9<=t<64.4 or t>72 else 2780
    w=card['words']
    def block(ws,size):
        return sum(width(q['text'],size,'Words') for q in ws)+size*.25*(len(ws)-1)
    size=184
    if block(w,size)<=1720 or len(w)<2:
        rows=[w]
    else:
        split=min(range(1,len(w)),key=lambda n:max(block(w[:n],size),block(w[n:],size)))
        rows=[w[:split],w[split:]]
    size=min(size,math.floor(size*1720/max(block(row,size) for row in rows)))
    for j,row in enumerate(rows):
        x=1024-block(row,size)/2
        for q in row:
            d=width(q['text'],size,'Words')
            place(max(t,q['at']-.026),card['to'],x+d/2,y+(j-(len(rows)-1)/2)*size*1.12,
                  size,'Words',q['text'],'36C7F5' if q['gold'] else 'FFFFFF',55,110,24)
            x+=d+size*.25
def title(h):
    a,b=h['from'],h['to']
    x=1080 if h['top']==810 else 1010
    y=h['top']*2
    short=b-a<.65
    fade=55 if short else 132
    for i,r in enumerate(h['rows']):
        txt=r['text']
        size=min(r['size']*2,int(1670*300/width(txt,300)))
        d=width(txt,size)
        center=round(y+size*.495)
        start=a+(.035*i if not short else 0)
        duration=round(min(220,(b-start)*250))
        tone='46CFF8' if r['gold'] else 'FFFFFF'
        base=tags(size,'Title',tone)+rf'\pos({x},{center})\fad(40,{fade})\fscx95\fscy95\t(0,{duration},0.6,\fscx100\fscy100)'
        add(0,start,b,base+r'\1a&HFF&\3a&H35&\3c&H050505&\bord24\blur44\shad11',txt)
        add(1,start,b,base+r'\bord3\3a&H4A&\blur1\yshad9\xshad0\4a&H22&',txt)
        if r['gold']:
            add(2,start,b,base+rf'\1c&H92E3FF&\bord0\shad0\clip(0,0,2160,{center-int(size*.115)})\1a&H46&',txt)
        y+=int(size*.98)+8
    length=round(d*.96)
    x0=x-length//2
    x1=x0+length
    y+=8
    # A gold brush stroke follows the final row.
    path=f'm {x0} {y} b {x0+length//3} {y-25} {x1-length//3} {y+11} {x1} {y} l {x1} {y+11} b {x1-length//3} {y+21} {x0+length//3} {y-9} {x0} {y+15}'
    add(1,a+.05,b,rf'\an7\pos(0,0)\p1\bord1\shad5\blur1\1c&H46CFF8&\fad(45,{fade})\clip(0,0,{x0},3840)\t(0,{120 if short else 360},.64,\clip(0,0,{x1},3840))',path)
    if h['sub']:
        size=min(98,int(1720*100/width(h['sub'],100,'Note')))
        place(a+.033,b,x,y+size*.99,size,'Note',h['sub'],'DFF3FF',fade,85,8)
for h in data['titles']:title(h)
for c in data['cards']:caption(c)
Path('out/final.ass').write_text('\n'.join(lines)+'\n')
