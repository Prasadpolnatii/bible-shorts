"""An alternate E1 from two complete performances. Preserve every spoken mel column."""
import json
import pathlib
import sys
import numpy as np
import soundfile as sf
from cast import ORDER,pace
from narrate import FPS

def combine(folder, dest):
    first,last = "E1-91","E1-90"
    meta = [json.loads((folder/f"{name}.json").read_text()) for name in (first,last)]
    for t in meta:
        assert t["ok"] and [w[0] for w in t["words"]] == ORDER["passages"]["E1"].split()
        assert min(t["metrics"]["gaps"])>=8
    a,b = [t["words"] for t in meta]
    assert a[11][0] == "water." and b[12][0] == "It"
    cuts = [round((w[11][2]+w[12][1])*FPS/2) for w in (a,b)]
    i,j = cuts
    for w,c in zip([a,b],cuts):
        assert w[11][2]+.025<=c/FPS<=w[12][1]-.025
    # Cross only at the centres of the two original pauses. The same join in
    # the raw wave is for screening. The film uses the vocoded mel below.
    m1,m2 = [np.load(folder/f"{name}.npy") for name in (first,last)]
    mel = np.concatenate([m1[:,:i],m2[:,j:]],axis=1)
    words = a[:12]+[[w,round(x+(i-j)/FPS,3),round(y+(i-j)/FPS,3)] for w,x,y in b[12:]]
    (x,sr),(y,sy) = [sf.read(folder/f"{name}.wav") for name in (first,last)]
    assert sr==sy
    x,y = x[:i*sr//FPS],y[j*sr//FPS:]
    x[-120:]*=np.linspace(1,0,120)
    y[:120]*=np.linspace(0,1,120)
    dest.mkdir(exist_ok=True,parents=True)
    name = "E1-91+90"
    np.save(dest/f"{name}.npy",mel)
    sf.write(dest/f"{name}.wav",np.concatenate([x,y]),sr)
    data = dict(key="E1",name=name,ok=True,sources=[first,last],cuts=cuts,words=words,pace=pace(words))
    (dest/f"{name}.json").write_text(json.dumps(data)+"\n")
    print(name,cuts,pace(words))

if __name__ == "__main__":
    combine(*map(pathlib.Path,sys.argv[1:]))
