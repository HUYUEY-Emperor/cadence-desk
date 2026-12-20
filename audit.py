"""Audit every clip, both sets of model replies, and the negative controls."""
from pathlib import Path
import json,hashlib,os,subprocess,sys,statistics,base64
from lab import read,inspect,evidence,reference,qualify,save
from infer import check,parse
from refine import card

def require(test,msg):
    if not test: raise ValueError(msg)

def validate(root,extra,decode=False):
    trace=read(root/'trace.json')
    require(qualify(trace)['valid'],'failed measurement protocol')
    missing={**trace,'offsets_ns':trace['offsets_ns'][:100]+trace['offsets_ns'][101:]}
    require(not qualify(missing)['valid'],'removed event accepted')
    records={}
    rates={'A':24,'B':25,'C':24,'D':25,'F':30,'G':50}
    for k,fps in rates.items():
        base=extra if k in 'FG' else root
        info=read(base/(k+'.probe.json'))
        file=base/(k+'.avi')
        if decode:
            require(inspect(file)==info,'probe mismatch '+k)
            pixels=subprocess.check_output([os.environ.get('FFMPEG','ffmpeg'),'-v','error',
                '-xerror','-i',str(file),'-pix_fmt','gray','-fps_mode','passthrough','-f','rawvideo','pipe:1'])
            require(len(pixels)==320*120*fps*2,'decoded size')
            for i in range(fps*2):
                pos=8+min(6,150//fps)*(11 if i==12 and k in 'CD' else i)
                row=bytes([22])*pos+bytes([230])*10+bytes([22])*(310-pos)
                require(pixels[i*38400:(i+1)*38400]==row*120,f'{k} position {i+1}')
        require(info['pts']==list(range(fps*2)),k+' timestamps')
        records[k]=evidence(info,trace)
        require(records[k]['adjacent_equal_frames']==([13] if k in 'CD' else []),k+' hash mismatch')
        require(records[k]['clip_fps']==fps,'clip rate')
        ticks=records[k]['ideal_ticks_per_frame_one_cycle']
        require(sum(ticks)*fps==len(ticks)*trace['nominal_hz'],'cycle conservation')
    records['E']=evidence(read(root/'B.probe.json'),missing)
    for folder,keys,encoder in [(root,'ABCDE',json.dumps),(extra,'ABCDEFG',card)]:
        answers=[]
        for k in keys:
            e=records[k]
            require(e==read(folder/'inputs.json')[k],'evidence '+k)
            reply=read(folder/(k+'.answer.json'))
            require(reply['input']==encoder(e),'model input '+k)
            verdict=check(e,reply['visible'],reply['finish_reason'])
            require(all(reply[key]==v for key,v in verdict.items()),'check '+k)
            answers.append(reply)
        print(folder, sum(a['accepted'] for a in answers),'/',len(keys),
            'matched. Median request (ms)',statistics.median(a['elapsed_ms'] for a in answers))
    e=records['A']
    valid=json.dumps(reference(e))
    for invalid in ('',valid+'!',valid.replace('"frame": 0','"frame": false'),
                    valid.replace('"frame": 0','"frame": 0, "frame": 0')):
        require(not check(e,invalid,'stop')['accepted'],'malformed accepted')
    require(not check(e,valid,'length')['accepted'],'truncation')
    require(check(e,valid,'stop')['accepted'],'valid rejected')
    print('PASS: positions, timestamps, labels, decisions and malformed-output controls')
if __name__=='__main__':
    validate(Path(sys.argv[1]),Path(sys.argv[2]),True)
