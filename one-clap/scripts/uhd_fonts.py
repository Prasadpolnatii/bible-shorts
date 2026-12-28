"""Pin the original variable font weights for the 4K subtitle compositor."""
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from pathlib import Path

out=Path('out/uhd-fonts')
out.mkdir(exist_ok=True)
for alias,face,weight in [('ClapTitle','Montserrat',900),('ClapWords','Montserrat',850),('ClapNote','Inter',750)]:
    f=TTFont(f'public/fonts/{face}-latin.woff2')
    f=instantiateVariableFont(f,{'wght':weight})
    f.flavor=None
    for i in f['name'].names:
        if i.nameID in (1,2,4,6,16,17):
            i.string=('Regular' if i.nameID in (2,17) else alias).encode(i.getEncoding())
    f.save(out/(alias+'.ttf'))
    print(alias, (f['hhea'].ascent-f['hhea'].descent)/f['head'].unitsPerEm)
