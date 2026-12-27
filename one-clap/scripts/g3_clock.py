"""Make the picture clock and titles from the approved G2 score. Never regenerate audio."""
import json
import math
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / 'audio'))
from clock import SCORE, film

M, S, W = SCORE['marks'], SCORE['stage'], SCORE['said']
hold = .45
stage = {k: round(v + (hold if v >= S['camp'] else 0), 5) for k, v in S.items()}
for a, b in zip(M, list(M)[1:]):
    speed = (stage[b]-stage[a])/(M[b]-M[a])
    assert .79999 <= speed <= 1.25001, (a, speed)
assert M['guard'] - M['clap'] == 2.61
assert SCORE['fps'] * SCORE['duration'] == 2400
beat = SCORE['beat']
jump = math.ceil((SCORE['ends']['B1']+.03)*2/beat)*beat/2
# Effect times refer to the baked mix, whose interpolation uses the original knots.
cues = dict(jump=jump, hold=hold, bark=film(S['night']+3), blast=film(S['months']-.74),
            water=W['E1'][11], gold=W['F1'][15], bolt=W['G1'][2], hush=SCORE['ends']['G1'],
            sword=W['H1'][7], shield=W['H1'][9], alive=W['I1'][16], flash=W['A1'][15])
# kit.h stores extra keys without corresponding marks outside the interpolation.
(root/'out').mkdir(exist_ok=True)
(root/'out/g3-clock.json').write_text(json.dumps(dict(marks=M, stage=stage|cues),indent=1))
titles = []
def title(a,b,text,sub='',top=190,size=190):
    rows = text.split('/')
    titles.append(dict(from_=round(a,4),to=round(b,4),top=top,sub=sub,rows=[
        dict(text=r, gold=i==len(rows)-1, size=(150 if len(rows)>1 else size) if i==0 else size)
        for i,r in enumerate(rows)]))

title(M['clap']+.15, W['A1'][5], 'ONE/CLAP','Golconda Fort, Hyderabad, India',size=230)
title(W['A1'][15]-.04, SCORE['ends']['A1']+.27, 'ALMOST/1 KM',top=1120)
for i,(name,city) in enumerate([('KOH-I-NOOR','London'),('HOPE','Washington'),('REGENT','Paris')]):
    title(jump+i*.45-.045, jump+i*.45+.405, name,'now in '+city,size=125)
title(W['C1'][1]-.04,W['C1'][3]-.04,'1687','the Mughal army',size=248)
title(W['C1'][10]-.06,W['C1'][12]-.06,'100/GUNS')
title(W['C1'][13]-.07,M['shot']-.08,'100,000/MEN')
title(W['D1'][6]-.06,W['D1'][10]-.06,'ONE/DOG',size=230)
title(W['D1'][15]-.015,M['tunnel']-.13,'A COLLAR/OF GOLD','from the king',size=157)
title(W['E1'][16]-.05,M['months']-.18,'THE WRONG/WAY',size=215)
title(W['F1'][1]-.11,W['F1'][3],'8/MONTHS','28 January to 22 September 1687')
title(cues['gold']-.045,W['G1'][0]-.06,'GOLD')
title(W['G1'][0]-.05,W['G1'][2]+.18,'ONE/TRAITOR',size=230)
title(M['still']+.04,M['dawn']-.27,'ONE/MAN',size=230)
title(W['I1'][10]-.03,W['I1'][13]-.05,'70/WOUNDS','counted by two surgeons')
title(cues['alive']-.05,W['J1'][0]-.1,'ALIVE',size=215)
title(W['K1'][3]-.14,SCORE['ends']['K1']+1.42,'ABDUR/RAZZAQ','Golconda, 1687')
for i,name in [(1,'LIKE'),(2,'SHARE'),(4,'SUBSCRIBE')]:
    title(W['K2'][i]-.05,W['K2'][{1:2,2:4,4:5}[i]]-.06,name,size=153)
for h in titles:
    h['from']=h.pop('from_')
cards = json.loads((root/'src/captions.json').read_text())
previous = 0
for c in cards:
    c['from'] = max(c['from'],previous)
    c['to'] = round(max(c['to'], c['words'][-1]['at']+.18),4)
    for h in titles:
        if c['from'] < h['from']:
            c['to'] = min(c['to'],h['from'])
        elif c['from'] < h['to']:
            c['from'] = h['to']
    previous=c['to']
    assert c['to']-c['words'][-1]['at'] >= .165 and c['from']-c['words'][0]['at'] < .30,c
(root/'src/g3.json').write_text(json.dumps(dict(titles=titles,cards=cards),indent=1)+'\n')
