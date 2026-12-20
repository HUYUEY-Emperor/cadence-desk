"""Read the primary Windows display's blanking events. No screen capture."""
import ctypes as c, time, json, statistics, sys
from ctypes import wintypes as w
class Adapter(c.Structure):
    _fields_ = [('dc', w.HDC),('handle', w.UINT),('luid',w.DWORD*2),('source',w.UINT)]
class Wait(c.Structure):
    _fields_ = [('handle',w.UINT),('device',w.UINT),('source',w.UINT)]
class Close(c.Structure):
    _fields_ = [('handle',w.UINT)]
def sample(n=361):
    u,g=c.WinDLL('user32'),c.WinDLL('gdi32')
    u.GetDC.restype=w.HDC
    u.ReleaseDC.argtypes=[w.HWND,w.HDC]
    g.GetDeviceCaps.argtypes=[w.HDC,c.c_int]
    dc=u.GetDC(None)
    if not dc: raise OSError('No interactive display')
    a=Adapter(dc)
    try:
        hz=g.GetDeviceCaps(dc,116)
        if g.D3DKMTOpenAdapterFromHdc(c.byref(a))!=0: raise OSError('Display adapter unavailable')
        def tick():
            req=Wait(a.handle,0,a.source)
            if g.D3DKMTWaitForVerticalBlankEvent(c.byref(req))!=0: raise OSError('VBlank not available')
            return time.perf_counter_ns()
        try:
            for _ in range(8): tick()
            stamps=[tick() for _ in range(n)]
        finally:
            g.D3DKMTCloseAdapter(c.byref(Close(a.handle)))
    finally:
        u.ReleaseDC(None,dc)
    return dict(nominal_hz=hz, offsets_ns=[t-stamps[0] for t in stamps])
if __name__=='__main__':
    d=sample()
    t=d['offsets_ns']
    print('nominal',d['nominal_hz'],'duration',t[-1]/1e9,'median_ms',statistics.median([b-a for a,b in zip(t,t[1:])])/1e6)
    if len(sys.argv)>1:
        with open(sys.argv[1],'w') as f: json.dump(d,f,indent=2)
