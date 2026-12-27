"""Film time from the selected voice. Only the silence between passages can grow."""
import json
import math
from pathlib import Path

from cast import ORDER

HERE = Path(__file__).resolve().parent
BEAT = 60/96
STAGE = dict(open=0, clap=.60, guard=3.21, jewel=6.2, camp=11.0, shot=15.5, night=18.0, tunnel=25.0, months=31.5, door=38.0, wake=43.5, ride=48.5, still=53.0, dawn=57.0, emperor=64.0, today=72.0, end=80.0)
SCENES = dict(A1="open", B1="jewel", C1="camp", D1="night", E1="tunnel", F1="months",
              G1="door", H1="wake", H2="ride", I1="dawn", J1="emperor", K1="today")
AFTER = {"C1": ("shot", .35), "H2": ("still", .40)}


def beat(t):
    return round(t*2/BEAT)*BEAT/2


def speed(a, b, marks):
    return (STAGE[b]-STAGE[a])/(marks[b]-marks[a])


def schedule(words, music_only=False):
    """Search half-beat positions. Keep the earliest legal start for each beat and
    special mark, leaving as much space as possible for the following speech.
    The shot and freeze are exact offsets from the *end* of a spoken word.
    """
    marks = dict(open=0, clap=.60, guard=3.21)
    states = [(marks, {}, .12)]
    for key, line in ORDER["passages"].items():
        found = words[key]
        if [w[0] for w in found] != line.split():
            raise ValueError(f"Wrong text in {key}")
        duration = found[-1][2]-found[0][1]
        rest = ORDER["rests"][key][-1] if key != "K2" else .2
        options = {}
        for marks, starts, ready in states:
            prev = list(marks)[-1]
            a = max(ready, found[0][1])
            if key in ("A1","K2"):
                slots = [a]
            else:
                target = SCENES[key]
                # Revised B1 needs at least 71/16.5+.45+1.60 = 6.353 s.
                # The 4.8 s stage slot allows at most 5.9375 s on the half-beat
                # grid plus 0.3125 s total word offset. Flag it in the audio sketch.
                minimum = .70 if music_only and prev == "jewel" else .80
                last = marks[prev] + (STAGE[target]-STAGE[prev])/minimum
                slots = [beat(a)+i*BEAT/2 for i in range(1+math.floor((last-beat(a)+1e-7)*2/BEAT))]
            for slot in slots:
                m = marks.copy()
                begin = a
                if key not in ("A1","K2"):
                    m[target] = slot
                    if not minimum-1e-6 <= speed(prev,target,m) <= 1.250001:
                        continue
                    begin = max(a, slot-BEAT/4+.001)
                    if key in AFTER:
                        special, lag = AFTER[key]
                        begin = max(begin, slot+(STAGE[special]-STAGE[target])/1.25-duration-lag)
                        m[special] = round(begin+duration+lag, 3)
                        if not .7999 <= speed(target,special,m) <= 1.2501:
                            continue
                    if beat(round(begin,3)) != slot:
                        continue
                follow = round(begin+duration+rest,3)
                if key == "K2":
                    # A full bar at 96 bpm gives an integral frame count at 30 fps.
                    end = max(follow, m["today"]+(STAGE["end"]-STAGE["today"])/1.25)
                    m["end"] = math.ceil((end-1e-8)/(4*BEAT))*4*BEAT
                    if speed("today","end",m) < .799999:
                        continue
                    # Finish close to the first word of the loop.
                    begin += max(0, m["end"]-follow-.25)
                tag = (slot, list(m.values())[-1])
                start = {**starts, key:round(begin-found[0][1],3)}
                if tag not in options or follow < options[tag][2]:
                    options[tag] = (m,start,follow)
        if not options:
            raise ValueError(f"{key} cannot follow the preceding takes within 0.8–1.25x. Recast, never stretch.")
        states = list(options.values())
    return min(states, key=lambda item: (abs(item[0]["end"]-STAGE["end"]),
               sum((1-speed(a,b,item[0]))**2 for a,b in zip(STAGE,list(STAGE)[1:]))))[:2]


def main():
    takes = HERE/"takes"
    words = {k:json.loads((takes/f"{k}-told.json").read_text()) for k in ORDER["passages"]}
    import sys
    marks, starts = schedule(words, music_only="--music-only" in sys.argv)
    said = {k:[round(starts[k]+w[1],3) for w in ws] for k,ws in words.items()}
    ends = {k:round(starts[k]+ws[-1][2],3) for k,ws in words.items()}
    for a,b in zip(words,list(words)[1:]):
        assert said[b][0]-ends[a] >= ORDER["rests"][a][-1]-.0001
    for a,b in zip(STAGE,list(STAGE)[1:]):
        if speed(a,b,marks)<.8:
            print(f"Audio sketch only. Review {a} timing before picture work.")
        print(f"{a:9} {marks[a]:7.3f} s  {speed(a,b,marks):.3f}x")
    print(f'{marks["end"]} s, {marks["end"]/BEAT:.0f} beats')
    data = dict(fps=30, duration=marks["end"], beat=BEAT, marks=marks, stage=STAGE,
                voice=[[k,0,None,t] for k,t in starts.items()], said=said, ends=ends)
    (takes/"words.json").write_text(json.dumps(words)+"\n")
    (HERE.parent/"src/score.json").write_text(json.dumps(data,indent=1)+"\n")


if __name__ == "__main__":
    main()
