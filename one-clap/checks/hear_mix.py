"""Independent full-mix recognition, with the same numeral and spelling rules as casting."""
import difflib
import json
import pathlib
import re
import sys
from faster_whisper import WhisperModel

R = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R/"audio"))
from narrate import SAME,plain
from cast import ORDER


def normalize(line):
    # Whisper may return a date or number as one token, or split the comma.
    line = re.sub(r"(?<=\d)\s*,\s*(?=\d)",",",line.lower().replace("’","'").replace("abdur-","abdur "))
    return plain(" ".join(SAME.get(w.strip(".,?! "),w) for w in line.split()))


def transcribe(path):
    segments,_ = model.transcribe(path,language="en",word_timestamps=True,beam_size=5,
                                  condition_on_previous_text=False)
    return " ".join(s.text.strip() for s in segments)


model = WhisperModel("small.en", device="cpu", compute_type="int8", cpu_threads=2)
heard = transcribe(sys.argv[1])
print(heard)
want = plain(" ".join(ORDER["passages"].values()))
got = normalize(heard)
match = difflib.SequenceMatcher(None,want,got,autojunk=False)
print("Normalized word match",sum(m.size for m in match.get_matching_blocks()),"/",len(want))
for op,a,b,c,d in match.get_opcodes():
    if op != "equal":
        print(op,want[a:b],"->",got[c:d])
if want != got:
    # Chatterbox ends on an unfinished sentence. Check the exported mix through the
    # actual loop boundary too, without supplying Whisper any of the script.
    import io
    import soundfile as sf
    import numpy as np
    x,sr = sf.read(sys.argv[1])
    score = json.loads((R/"src/score.json").read_text())
    loop = io.BytesIO()
    sf.write(loop,np.concatenate([x,x[:round((score["ends"]["A1"]+.35)*sr)]]),sr,format="WAV")
    loop.seek(0)
    repeated = transcribe(loop)
    expected = want+plain(ORDER["passages"]["A1"])
    print("Through loop boundary:",repeated[-240:])
    print("Full loop matches including repeated opening:", normalize(repeated)==expected)
sys.exit(0 if want==got else 1)
