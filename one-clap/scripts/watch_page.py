"""Stage the private One Clap watch page beside both encodes."""
import json
from pathlib import Path
out=Path('out')
script=['ONE CLAP','Golconda Fort, India · 1687','','Narration and on-screen cues','']
words=json.loads((out/'final-words.json').read_text())
for key,seq in words.items():
    if key=='K2':
        script+=['01:15.36   [Bell. SUBSCRIBE appears on screen.]','']
    said=[w for w in seq if w]
    t=said[0][1]
    script.append(f'{int(t//60):02d}:{t%60:05.2f}   '+ ' '.join(w[0] for w in said))
    script.append('')
(out/'One-Clap-Script.txt').write_text('\n'.join(script))
html=Path('review/uhd/index.html').read_text()
for name in ('4K','Mobile'):
    mb=(out/f'One-Clap-{name}.mp4').stat().st_size/1000000
    html=html.replace('SIZE'+name.upper(),str(round(mb)))
(out/'film.html').write_text(html)
