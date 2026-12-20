"""Windows cadence lab. Python 3.10+ with ffmpeg and ffprobe on PATH."""
from pathlib import Path
from fractions import Fraction
import json, math, os, statistics, subprocess, sys
from measure import sample

def save(file, data):
    with open(file, 'x', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def read(file):
    return json.loads(Path(file).read_text(encoding='utf-8'))

def tool(name, *args, data=None):
    cmd=[os.environ.get(name.upper(), name), *map(str,args)]
    return subprocess.run(cmd,input=data,stdout=subprocess.PIPE,check=True).stdout.decode()

def qualify(d):
    ts=d['offsets_ns']
    hz=d['nominal_hz']
    if len(ts)<3 or hz<2: raise ValueError('insufficient data')
    gaps=[(b-a)/1e6 for a,b in zip(ts,ts[1:])]
    period=1000/hz
    errors=sorted(abs(t/period-1) for t in gaps)
    ok=(len(ts)==361 and max(errors)<=0.5 and
        errors[math.ceil(len(errors)*0.95)-1]<=0.15 and
        abs(statistics.mean(gaps)/period-1)<=0.01)
    return dict(valid=ok,nominal_hz=hz,intervals=len(gaps),
        median_ms=round(statistics.median(gaps),5),max_ms=round(max(gaps),5),
        span_ms=round((ts[-1]-ts[0])/1e6,4))

def create(file,fps,repeat):
    # A full-height moving stripe is the only changing part of this test chart.
    raw=bytearray()
    for i in range(2*fps):
        pos=8+min(6,300//(2*fps))*(i-1 if i==12 and repeat else i)
        row=bytearray([22]*320)
        row[pos:pos+10]=bytes([230]*10)
        raw.extend(row*120)
    if len(raw)!=2*fps*320*120: raise ValueError('bad raw size')
    tool('ffmpeg','-v','error','-xerror','-n','-f','rawvideo','-pixel_format','gray',
         '-video_size','320x120','-framerate',fps,'-i','pipe:0',
         '-c:v','ffv1','-level','3',file,data=raw)

def inspect(file):
    # SkillHub github/ffmpeg 1.0.0: inspect first, then extract to new paths.
    info=json.loads(tool('ffprobe','-v','error','-select_streams','v:0',
        '-show_entries','stream=codec_name,avg_frame_rate,time_base,width,height:frame=pts',
        '-of','json',file))
    stream=info['streams'][0]
    pts=[f['pts'] for f in info['frames']]
    rate=Fraction(stream['avg_frame_rate'])
    tb=Fraction(stream['time_base'])
    if len(pts)<2 or not all((b-a)*tb*rate==1 for a,b in zip(pts,pts[1:])):
        raise ValueError('This demo needs exact CFR timestamps')
    hashes=tool('ffmpeg','-v','error','-i',file,'-map','0:v:0','-fps_mode','passthrough',
                '-f','framehash','-hash','sha256','pipe:1')
    ids=[line.split(',')[-1].strip() for line in hashes.splitlines() if line and not line.startswith('#')]
    if len(ids)!=len(pts): raise ValueError('frame count mismatch')
    repeats=[i+1 for i in range(1,len(ids)) if ids[i]==ids[i-1]]
    return dict(stream=stream,pts=pts,frame_sha256=ids,repeat_at=repeats)

def evidence(info,trace):
    report=qualify(trace)
    rate=Fraction(info['stream']['avg_frame_rate'])
    if rate.denominator!=1 or rate<=0 or rate>report['nominal_hz']:
        raise ValueError('Use an integer rate within panel range')
    # Phase zero. Integer arithmetic prevents rounding on cycle boundaries.
    r=Fraction(report['nominal_hz'],rate.numerator)
    holds=[math.ceil((i+1)*r)-math.ceil(i*r) for i in range(r.denominator)] if report['valid'] else []
    return dict(display=report,clip_fps=int(rate),adjacent_equal_frames=info['repeat_at'],
                ideal_ticks_per_frame_one_cycle=holds)

def reference(e):
    first=next(iter(e['adjacent_equal_frames']),0)
    if not e['display']['valid']:
        return dict(first_check='REMEASURE',frame=first,cadence='unknown')
    uneven=e['display']['nominal_hz']%e['clip_fps']!=0
    return dict(first_check='SOURCE' if first else ('DISPLAY' if uneven else 'PLAYER'),
                frame=first,cadence='mixed' if uneven else 'even')

def run(root):
    root.mkdir()
    trace=sample()
    save(root/'trace.json',trace)
    print(qualify(trace))
    rows={}
    for key,fps,repeat in [('A',24,False),('B',25,False),('C',24,True),('D',25,True)]:
        file=root/(key+'.avi')
        create(file,fps,repeat)
        info=inspect(file)
        save(root/(key+'.probe.json'),info)
        rows[key]=evidence(info,trace)
        print(file,len(info['pts']),fps,'fps',reference(rows[key]))
        if key in 'AC':
            for n in (12,13,14):
                tool('ffmpeg','-v','error','-n','-i',file,'-vf',f'select=eq(n\\,{n-1})',
                     '-frames:v',1,root/f'{key}{n}.png')
    missing={**trace,'offsets_ns':trace['offsets_ns'][:100]+trace['offsets_ns'][101:]}
    rows['E']=evidence(read(root/'B.probe.json'),missing)
    save(root/'inputs.json',rows)
    print('E',rows['E'])
if __name__=='__main__':
    run(Path(sys.argv[1]))


