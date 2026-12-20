from lab import read, save, inspect, create, evidence
import infer
from pathlib import Path
import sys

PROMPT="""Select the first useful check for a video editor reviewing a moving calibration stripe. Return exactly one JSON object. No explanation. Copy the first repeated frame number, or 0 if absent. Set cadence to unknown when the trace is invalid, even when min_ticks equals max_ticks, mixed otherwise. The first_check is REMEASURE for an invalid trace. On a valid trace select SOURCE only with an observed repeat, otherwise DISPLAY for mixed or PLAYER for even.
Examples on another screen:
valid=yes repeat=absent frame=0 min_ticks=2 max_ticks=2
{"first_check":"PLAYER","frame":0,"cadence":"even"}
valid=yes repeat=absent frame=0 min_ticks=2 max_ticks=3
{"first_check":"DISPLAY","frame":0,"cadence":"mixed"}
valid=yes repeat=present frame=8 min_ticks=2 max_ticks=3
{"first_check":"SOURCE","frame":8,"cadence":"mixed"}
valid=no repeat=absent frame=0 min_ticks=? max_ticks=?
{"first_check":"REMEASURE","frame":0,"cadence":"unknown"}"""

def card(e):
    times=e['ideal_ticks_per_frame_one_cycle']
    repeat=e['adjacent_equal_frames']
    return 'valid={} repeat={} frame={} min_ticks={} max_ticks={}'.format(
        'yes' if e['display']['valid'] else 'no','present' if repeat else 'absent',
        next(iter(repeat),0),min(times,default='?'),max(times,default='?'))

def second(src,dest):
    dest.mkdir()
    rows=read(src/'inputs.json')
    trace=read(src/'trace.json')
    for key,fps in [('F',30),('G',50)]:
        file=dest/(key+'.avi')
        create(file,fps,False)
        info=inspect(file)
        save(dest/(key+'.probe.json'),info)
        rows[key]=evidence(info,trace)
    save(dest/'inputs.json',rows)
    infer.run(dest,PROMPT,card)
if __name__=='__main__':
    second(Path(sys.argv[1]),Path(sys.argv[2]))
