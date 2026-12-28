"""Independent full-mix word and timing check. Pass a film and the small.en model directory."""
import difflib
import json
from pathlib import Path
import re
import statistics as stats
import subprocess
import sys
from faster_whisper import WhisperModel
root=Path(__file__).resolve().parents[1]
movie=Path(sys.argv[1])
decoded=root/'out/decoded-voice.wav'
subprocess.run(['ffmpeg','-v','error','-y','-xerror','-i',str(movie),'-vn','-ac','1','-ar','16000',str(decoded)],check=True)
recognizer=WhisperModel(sys.argv[2],device='cpu',compute_type='int8',cpu_threads=2)
segments,_=recognizer.transcribe(str(decoded),language='en',condition_on_previous_text=False,word_timestamps=True,beam_size=5)
def normal(s):
    s=s.lower().strip('.,?! ').replace('’',"'")
    s={'1687':'sixteen eighty-seven','100':'a hundred','100,000':'a hundred thousand',
       'golkonda':'golconda','-razak':'razzaq','12':'twelve','8':'eight','70':'seventy','armor':'armour','kilometer':'kilometre',
       'abdur-razak':'abdur razzaq','abdur-razaq':'abdur razzaq','razak':'razzaq','razaq':'razzaq'}.get(s,s)
    return s.split()
actual=[]
for seg in segments:
    print(seg.text.strip(),flush=True)
    for w in seg.words:
        actual.extend((s,w.start) for s in normal(w.word))
words=json.load(open(root/'out/final-words.json'))
expected=[(s,w[1]) for take in words.values() for w in take if w for s in normal(w[0])]
a,b=[w[0] for w in expected],[w[0] for w in actual]
matcher=difflib.SequenceMatcher(None,a,b,autojunk=False)
delta=[actual[j+n][1]-expected[i+n][1] for i,j,count in matcher.get_matching_blocks() for n in range(count)]
print('Script matches',len(delta),'of',len(a),'words, median offset',round(stats.median(delta),3))
for op,i,k,j,l in matcher.get_opcodes():
    if op!='equal':print(op,a[i:k],'heard',b[j:l])
cards=json.load(open(root/'src/final-cards.json'))
items=sorted(cards['titles']+cards['cards'],key=lambda h:h['from'])
assert all(h['from']<h['to']<=n['from'] for h,n in zip(items,items[1:]))
assert [h['rows'][0]['text'] for h in cards['titles'] if h['from']>75]==['SUBSCRIBE']
assert not set(b).intersection(('please','share','subscribe'))
assert abs(stats.median(delta))<.10
if a!=b:
    # Check a flagged passage with its full sentence context, with no
    # prompt or transcript supplied to the recognizer. Keep both results.
    import soundfile as sf
    x,rate=sf.read(decoded,dtype='float32')
    flagged=[]
    for op,i,k,j,l in matcher.get_opcodes():
        if op=='equal':continue
        t=expected[min(i,len(expected)-1)][1]
        phrase=next(([w for w in seq if w] for seq in words.values()
                     if any(w and w[1]==t for w in seq)),None)
        assert phrase and op=='replace'
        start=max(0,round((phrase[0][1]-.25)*rate))
        stop=round((phrase[-1][2]+.42)*rate)
        sub,_=recognizer.transcribe(x[start:stop],beam_size=5,language='en')
        heard=[r for h in sub for word in h.text.split() for r in normal(word)]
        want=[r for w in phrase for r in normal(w[0])]
        print('Passage check:', ' '.join(heard))
        if heard!=want:flagged.append((want,heard))
    assert not flagged,flagged
