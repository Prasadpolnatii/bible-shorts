"""Check chapter 4, workflow inputs, caption script, silence insertion and protected files."""
import ast
import json
from pathlib import Path
import re
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"audio"))
from cast import ORDER,pace
from narrate import rest,words_of

order = (ROOT.parent/"ONE-CLAP-prompt-for-Codex.md").read_text()
cards = next(ast.literal_eval(a.value) for a in ast.parse((ROOT/"audio/voice.py").read_text()).body
             if isinstance(a,ast.Assign) and getattr(a.targets[0],"id","")=="CARDS")
assert len(set(ORDER["seeds"])) == 30
assert list(cards)==list(ORDER["passages"])
for k,line in ORDER["passages"].items():
    raw = re.search("^"+k+r"  (.*)$",order,re.M)[1].split("            (")[0]
    assert line == re.sub(r" *\[[^\]]+\]","",raw).strip()
    assert line.split()==cards[k].translate(str.maketrans("","","*~|")).split()
    assert ORDER["rests"][k] == list(map(float,re.findall(r"\[([.\d]+)",raw)))
    # Synthetic columns, no audio. Every original column must survive unchanged.
    w = [[word,i*.2,i*.2+.1] for i,word in enumerate(line.split())]
    assert words_of(line,w)==[[a,round(b,3),round(c,3)] for a,b,c in w]
    x = np.arange(2*len(w)*10,dtype="f").reshape(2,-1)
    y,after = rest(x,w,ORDER["rests"][k])
    gaps = [b[1]-a[2] for a,b in zip(after,after[1:]) if a[0].endswith(".")]
    assert all(a>=b-.0001 for a,b in zip(gaps,ORDER["rests"][k]))
    assert abs(pace(after)-pace(w))<1e-5
    assert all((y==col[:,None]).all(0).any() for col in x.T)
print("Chapter 4, caption words, pause minima and unmodified speech columns OK")
for name in ("fort","jewel","beasts"):
    actual = (ROOT/f"lens/{name}.h").read_text()
    assert actual in order, name
print("Three chapter 18 headers unchanged")
