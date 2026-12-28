"""Finish available groups of 2160 x 3840 plates, then join without a re-encode."""
import json,math,subprocess as sp,time,sys
from pathlib import Path
import numpy as np
import cv2
cv2.setNumThreads(1)
base=Path('out')
dest=base/'masters'
dest.mkdir(exist_ok=True)
plates=base/'plates'
score=json.load(open('src/colour-clock.json'))
marks,cues=score['marks'],score['stage']
pieces=json.load(open('out/uhd-split.json'))
assert pieces[0]['from']==0 and pieces[-1]['to']==2399 and all(p['to']+1==q['from'] for p,q in zip(pieces,pieces[1:]))
joins={}
def join(sec,length=6,incoming=False):
    cut=math.ceil(sec*30-.00001)
    start=cut if incoming else cut-length//2
    for i in range(start,start+length):
        x=(i-start+1)/(length+1)
        joins[i]=(cut,x*x*(3-2*x))
join(marks['camp'],6,True)
for key in ('night','tunnel','months','door','ride','emperor','today'):
    join(marks[key],8)
for sec in (cues['bark']-.57,cues['bark']+.62,cues['bark']+2.2,marks['months']+2.78,
            marks['door']+1.69,marks['wake']+1.34,cues['sword']-.26,cues['shield']-.21,
            cues['shield']+.48,marks['emperor']+2.02):
    join(sec,5)

groups=[]
for p in pieces:
    if not groups or not (p['from'] in joins or p['from']-1 in joins):
        groups.append([])
    groups[-1].append(p)
def finished(g):return dest/f"{g[0]['from']:05}.mp4"
def sources(g):return [plates/f"{p['from']:05}.mp4" for p in g]
def concat(name,files):
    entries=[]
    for p in files:
        entries.append(f"file '{p.resolve()}'\n")
        if p.parent==dest:
            # MP4 containers may omit the final sample's duration. Supply it
            # explicitly so a one-frame deficit cannot build up at joins.
            g=next(x for x in groups if finished(x)==p)
            entries.append(f"duration {(g[-1]['to']-g[0]['from']+1)/30:.9f}\n")
    name.write_text(''.join(entries))
    return ['-f','concat','-safe','0','-i',str(name)]
def check(path,n):
    v=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-count_packets','-show_streams','-of','json',str(path)]))['streams'][0]
    assert (v['width'],v['height'],v['r_frame_rate'],int(v['nb_read_packets']))==(2160,3840,'30/1',n),(path,v)
def make(g):
    a,b=g[0]['from'],g[-1]['to']
    t=time.time()
    target=finished(g);temp=target.with_suffix('.work.mp4')
    cmd=['ffmpeg','-loglevel','error','-xerror','-y','-threads','2','-filter_threads','1']
    inp=concat(dest/'incoming.txt',sources(g))
    enc=['-vf',f'settb=1/30,setpts=N+{a},ass=out/final.ass:fontsdir=out/uhd-fonts,setpts=N',
         '-an','-c:v','libx264','-threads','2','-preset','superfast','-crf','15','-maxrate','59M','-bufsize','74M',
         '-g','60','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv',str(temp)]
    print('Encoding',a,b,flush=True)
    if a and b<2394 and not any(i in joins for i in range(a,b+1)):
        sp.run(cmd+inp+enc,check=True)
    else:
        frame_size=2160*3840*3//2
        first=dest/'opening.yuv'
        start=None if a==0 else np.fromfile(first,np.uint8)
        with sp.Popen(cmd+inp+['-an','-f','rawvideo','-pix_fmt','yuv420p','-'],stdout=sp.PIPE) as dec, sp.Popen(
                cmd+['-f','rawvideo','-s','2160x3840','-r','30','-pix_fmt','yuv420p','-i','-']+enc,stdin=sp.PIPE) as writer:
            buf={};last=a-1
            for i in range(a,b+1):
                end=max(i,joins.get(i,(i,0))[0])
                while last<end:
                    raw=dec.stdout.read(frame_size)
                    assert len(raw)==frame_size,(i,last,len(raw))
                    last+=1
                    buf[last]=np.frombuffer(raw,np.uint8)
                f=buf[i]
                if i==0:
                    start=f;f.tofile(first)
                if i in joins:
                    cut,k=joins[i]
                    f=cv2.addWeighted(buf[min(i,cut-1)],1-k,buf[max(i,cut)],k,0)
                if i>=2394:
                    k=(i-2393)/6
                    f=cv2.addWeighted(f,1-k,start,k,0)
                writer.stdin.write(f)
                buf.pop(i-6,None)
            writer.stdin.close()
            assert not dec.stdout.read(1)
            assert dec.wait()==0 and writer.wait()==0
    check(temp,b-a+1)
    temp.replace(target)
    print('Finished',a,b,'in',round(time.time()-t,1),'s',flush=True)

if __name__=='__main__':
    for _ in range(500):
        todo=[g for g in groups if not finished(g).exists()]
        if not todo:break
        if done:=next((g for g in todo if all(x.is_file() for x in sources(g))),None):
            make(done)
        elif '--wait' in sys.argv:time.sleep(8)
        else:sys.exit('Waiting for more pieces')
    assert all(finished(g).exists() for g in groups)
    master=base/'One-Clap-4K.mp4'
    sp.run(['ffmpeg','-y','-v','error']+concat(dest/'finished.txt',[finished(g) for g in groups])+[
        '-i','out/continuous.wav','-map','0:v','-map','1:a','-c:v','copy','-bsf:v','setts=pts=PTS:dts=DTS:duration=512','-c:a','aac','-b:a','320k',
        '-ar','48000','-metadata','title=One Clap | Golconda, 1687','-movflags','+faststart',str(master)],check=True)
    check(master,2400)
    packets=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','packet=pts,dts:stream=duration,time_base','-of','json',str(master)]))
    assert packets['streams'][0]['time_base']=='1/15360'
    assert float(packets['streams'][0]['duration'])==80
    assert sorted(q['pts'] for q in packets['packets'])==list(range(0,2400*512,512))
    assert [q['dts'] for q in packets['packets']]==[(i-2)*512 for i in range(2400)]
