"""Make a local interactive replay of saved, visible evidence."""
from pathlib import Path
import sys,json,base64
from lab import read
from audit import validate
def make(root,extra,out):
    validate(root,extra,True)
    data=dict(trace=read(root/'trace.json'),rows=read(extra/'inputs.json'),
              baseline={},cards={},frames={})
    for label,dir_,keys in [('baseline',root,'ABCDE'),('cards',extra,'ABCDEFG')]:
        data[label]['settings']=read(dir_/'settings.json')
        for k in keys:
            data[label][k]=read(dir_/f'{k}.answer.json')
    for k in 'AC':
        data['frames'][k]=[base64.b64encode((root/f'{k}{i}.png').read_bytes()).decode()
                           for i in (12,13,14)]
    out.mkdir(exist_ok=True)
    html=Path(__file__).with_name('view.in').read_text(encoding='utf8')
    (out/'record.json').write_text(json.dumps(data,indent=2),encoding='utf8')
    packed=json.dumps(data).replace('<',r'\u003c')
    (out/'index.html').write_text(html.replace('@@DATA@@',packed),encoding='utf8')
if __name__=='__main__': make(*map(Path,sys.argv[1:]))
