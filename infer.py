"""One local Spark call per case. Never run commands returned by a model."""
import os, time, urllib.request, subprocess, sys, socket, json, hashlib
from pathlib import Path
from lab import reference, save, read

PROMPT="""You are a motion editor's assistant. A constant-speed moving stripe looks jerky. Pick the FIRST check using the evidence. Return only a single JSON object with exactly three fields: first_check, frame, cadence.
frame: the first one-based number in adjacent_equal_frames, or integer 0 if empty.
cadence: if display.valid is false use "unknown". Otherwise, if the ideal tick counts are all the same use "even", else use "mixed".
first_check, in priority order:
1. If display.valid is false, use "REMEASURE".
2. If the clip has adjacent equal frames, use "SOURCE" even on a mixed cadence.
3. For mixed cadence with no duplicates use "DISPLAY".
4. Otherwise use "PLAYER".
Use the exact case-sensitive values. No extra text."""
SHA='8d96279c95ae2be111576f3f599880598be0922efee15069b4d7e4dd96ef6ed4'
def parse(text):
    def unique(pairs):
        d=dict(pairs)
        if len(d)!=len(pairs): raise ValueError('duplicate keys')
        return d
    try:
        d=json.loads(text,object_pairs_hook=unique)
        if type(d) is dict and type(d.get('frame')) is int: return d
    except (ValueError,TypeError):
        pass
    return None

def check(e, text, stop):
    wanted=reference(e)
    return dict(accepted=stop=='stop' and parse(text)==wanted,checked=wanted)

def run(root,prompt=PROMPT,encode=json.dumps):
    model=Path(os.environ['MODEL'])
    with model.open('rb') as f:
        h=hashlib.sha256()
        for chunk in iter(lambda:f.read(4<<20),b''): h.update(chunk)
    if h.hexdigest()!=SHA: raise ValueError('unexpected model weights')
    with socket.socket() as sock:
        sock.bind(('127.0.0.1',0))
        port=sock.getsockname()[1]
    url=f'http://127.0.0.1:{port}'
    http=urllib.request.build_opener(urllib.request.ProxyHandler({}))
    flags=['-ngl','0','-t','6','-c','4096','-np','1','--offline','--no-webui','--jinja','--alias','spark']
    exe=os.environ['LLAMA']
    settings=dict(model='spark',temperature=0,seed=42,max_tokens=128,chat_template_kwargs={'enable_thinking':False})
    rows=read(root/'inputs.json')
    with open(root/'server.local.log','x',encoding='utf-8') as log:
        start=time.perf_counter()
        proc=subprocess.Popen([exe,'-m',str(model),'--host','127.0.0.1','--port',str(port),*flags],
                              stdout=log,stderr=log,creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            for _ in range(300):
                if proc.poll() is not None: raise RuntimeError('llama-server failed, see local log')
                try:
                    if http.open(url+'/health',timeout=2).status==200: break
                except OSError: time.sleep(.25)
            else: raise TimeoutError('model loading')
            meta=dict(flags=flags,settings=settings,system=prompt,weight_sha256=SHA,
                      load_ms=round((time.perf_counter()-start)*1000))
            save(root/'settings.json',meta)
            for key,e in rows.items():
                content=encode(e)
                msgs=[dict(role='system',content=prompt),dict(role='user',content=content)]
                req=urllib.request.Request(url+'/v1/chat/completions',json.dumps(dict(**settings,messages=msgs)).encode(),
                                           headers={'Content-Type':'application/json'})
                start=time.perf_counter()
                with http.open(req,timeout=120) as f: reply=json.load(f)
                ms=round((time.perf_counter()-start)*1000)
                ans=reply['choices'][0]
                text=ans['message']['content']
                stop=ans['finish_reason']
                record=dict(input=content,visible=text,finish_reason=stop,elapsed_ms=ms,
                            usage=reply['usage'],**check(e,text,stop))
                save(root/f'{key}.answer.json',record)
                print(key,ms,repr(text),record['accepted'],flush=True)
        finally:
            proc.terminate()
            proc.wait(timeout=15)
if __name__=='__main__':
    run(Path(sys.argv[1]))

