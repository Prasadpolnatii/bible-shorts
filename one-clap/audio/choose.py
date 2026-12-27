"""Choose a consistent narrator from the takes screened with checks/natural.py --cast."""
import json
from pathlib import Path
import shutil
import sys

from cast import ORDER
from narrate import TAKES


def choose(folders):
    options = {k:[] for k in ORDER["passages"]}
    for folder in folders:
        for path in sorted(Path(folder).glob("*-*.json")):
            t = json.loads(path.read_text())
            if t.get("ok") and t.get("failures") == [] and [w[0] for w in t["words"]] == ORDER["passages"][t["key"]].split():
                options[t["key"]].append((path,t))
    states = [(0,0,[])]
    for key, choices in options.items():
        print(key,len(choices),"eligible")
        if not choices:
            states = []
            continue
        next_states = []
        for path,t in choices:
            d = t["metrics"]
            # Favour a calm reading. On the map and the siege introduction
            # prefer the readings that keep the picture closest to its cue.
            if key == "C1":
                # The gun must fire .35 s after 'men' in the directed 4.5 s scene.
                duration = t["words"][-1][2]-t["words"][0][1]
                duration += sum(max(0,w-r) for w,r in zip(ORDER["rests"][key],d["rests"]))
                if duration+.35 > 4.5/.8:
                    continue
            target = 16.5 if key in ("B1","C1") else 14.45
            cost = .12*(d["pace"]-target)**2 - 6*(d["mos"]-4.35)
            prior = [(c+cost+(.001*(p-d["pitch"])**2 if p else 0),d["pitch"],seq+[(path,t)])
                     for c,p,seq in states if not p or abs(p-d["pitch"]) <= 25]
            if prior:
                next_states.append(min(prior,key=lambda v:v[0]))
        states = next_states
    if not states:
        raise SystemExit("No complete sequence meets the voice limits")
    return min(states,key=lambda v:v[0])[2]


if __name__ == "__main__":
    selected = choose(sys.argv[1:])
    (TAKES/"parts").mkdir(exist_ok=True,parents=True)
    for path,t in selected:
        for suffix in (".npy",".json"):
            shutil.copy(path.with_suffix(suffix),TAKES/"parts")
        print(t["name"],t["metrics"]["mos"])
    (TAKES/"selected.json").write_text(json.dumps({t["key"]:t["name"] for _,t in selected},indent=2)+"\n")
