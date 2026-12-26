"""Balance the slower ray-traced scenes against the faster chart frames."""
import sys,json,pathlib
s=json.loads((pathlib.Path(__file__).resolve().parents[1]/'src/score.json').read_text())
m=s['marks']
weights=[(3 if m['G']-.4<t/30<m['Q']+.4 else 1) for t in range(round(s['duration']*30))]
n=int(sys.argv[1])
a=0
parts=[]
for i in range(n):
    target=sum(weights[a:])/(n-i)
    b=a
    while b<len(weights) and target>0:
        target-=weights[b]
        b+=1
    parts.append(dict(n=f'{i:02}',**{'from':a,'to':b-1}))
    a=b
print(json.dumps(parts))
