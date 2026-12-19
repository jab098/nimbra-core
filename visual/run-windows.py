import argparse, ctypes, ctypes.wintypes as wt, os, subprocess, sys, tempfile, time
from pathlib import Path
from PIL import ImageGrab, ImageStat

root=Path(__file__).resolve().parent
p=argparse.ArgumentParser();p.add_argument('variant',choices=['before','after']);p.add_argument('exe',type=Path);a=p.parse_args()
out=root/'evidence';out.mkdir(exist_ok=True);frames=out/'frames';frames.mkdir(exist_ok=True)
server_log=out/'protocol.log';app_log=out/'app.log';control=root/'control.txt';control.write_text('idle\n')
home=Path(tempfile.mkdtemp(prefix=f'home-{a.variant}.',dir=root))
appdata=home/'appdata';localdata=home/'localdata';appdata.mkdir();localdata.mkdir()
user32=ctypes.windll.user32;user32.SetProcessDPIAware();user32.GetForegroundWindow.restype=wt.HWND
user32.IsWindowVisible.argtypes=[wt.HWND];user32.GetWindowThreadProcessId.argtypes=[wt.HWND,ctypes.POINTER(wt.DWORD)]
user32.GetWindowRect.argtypes=[wt.HWND,ctypes.POINTER(wt.RECT)]
user32.SetWindowPos.argtypes=[wt.HWND,wt.HWND,ctypes.c_int,ctypes.c_int,ctypes.c_int,ctypes.c_int,ctypes.c_uint]
user32.ShowWindow.argtypes=[wt.HWND,ctypes.c_int];user32.SetForegroundWindow.argtypes=[wt.HWND]
user32.EnumWindows.argtypes=[ctypes.WINFUNCTYPE(wt.BOOL,wt.HWND,wt.LPARAM),wt.LPARAM]

def wait_for(test,label,timeout=60):
    until=time.monotonic()+timeout
    while time.monotonic()<until:
        v=test()
        if v:return v
        time.sleep(.1)
    raise RuntimeError('Timed out: '+label)

def owner(hwnd):
    pid=wt.DWORD();user32.GetWindowThreadProcessId(hwnd,ctypes.byref(pid));return pid.value

def bounds(hwnd):
    rect=wt.RECT();user32.GetWindowRect(hwnd,ctypes.byref(rect));return (rect.left,rect.top,rect.right,rect.bottom)

def window_of(pid):
    chosen=[]
    @ctypes.WINFUNCTYPE(wt.BOOL,wt.HWND,wt.LPARAM)
    def callback(hwnd,_):
        if owner(hwnd)==pid and user32.IsWindowVisible(hwnd):
            x,y,r,b=bounds(hwnd)
            if r-x>440 and b-y>330:chosen.append((hwnd,(r-x)*(b-y)))
        return True
    user32.EnumWindows(callback,0)
    return max(chosen,key=lambda v:v[1])[0] if chosen else None

def shot(hwnd,path):
    # PrintWindow returns a black surface for hardware-accelerated GPUI windows on Windows.
    # Capture the foreground window's real desktop pixels instead.
    if owner(user32.GetForegroundWindow()) != proc.pid:
        user32.SetForegroundWindow(hwnd)
        time.sleep(.2)
    assert owner(user32.GetForegroundWindow()) == proc.pid, 'Fixture is not foreground for screen capture'
    x,y,r,b = bounds(hwnd)
    screen = ImageGrab.grab().convert('RGB')
    im = screen.crop((max(0,x),max(0,y),min(r,screen.width),min(b,screen.height)))
    margin_x,margin_y = im.width//12,im.height//12
    content = im.crop((margin_x,margin_y,im.width-margin_x,im.height-margin_y))
    if min(im.size)<300 or max(ImageStat.Stat(content).stddev)<5:
        screen.save(out/'capture-diagnostic.png')
        raise RuntimeError('The native window content is blank')
    im.save(path)

def remote(command):
    result=subprocess.check_output([sys.executable,str(root/'mock_imap.py'),command],text=True)
    with (out/'scenario.log').open('a') as f:f.write(f'{command}: {result}\n')
    print(result,flush=True);return result

def log_text():
    return app_log.read_text(errors='replace') if app_log.exists() else ''

def trigger(command):
    control.write_text(command+'\n');print('Desktop '+command,flush=True)

def snapshot(name,expected):
    old=log_text().count('issue260: view=');trigger('snapshot-'+name)
    wait_for(lambda:log_text().count('issue260: view=')>old,name)
    actual=[l for l in log_text().splitlines() if 'issue260: view=' in l][-1]
    print(actual,flush=True)
    assert expected in actual,actual
    with (out/'scenario.log').open('a') as f:f.write(actual+'\n')
    return actual

with server_log.open('w') as server_stream, app_log.open('w') as app_stream:
    server=subprocess.Popen([sys.executable,str(root/'mock_imap.py'),'serve','--body-delay','20'],stdout=server_stream,stderr=subprocess.STDOUT)
    try:
        wait_for(lambda:server_log.read_text().find('"event": "ready"')>=0,'fixture listener')
        env=dict(os.environ,HOME=home.as_posix(),APPDATA=str(appdata),LOCALAPPDATA=str(localdata),NIMBRA_TEST_CA=str(root/'certs'/'ca.pem'),NIMBRA_260_HARNESS='1',NIMBRA_260_CONTROL=str(control))
        proc=subprocess.Popen([str(a.exe.resolve())],env=env,stdout=app_stream,stderr=subprocess.STDOUT)
        try:
            hwnd=wait_for(lambda:window_of(proc.pid),'Nimbra window')
            user32.ShowWindow(hwnd,9)
            width=min(1280,user32.GetSystemMetrics(0)-24);height=min(900,user32.GetSystemMetrics(1)-80)
            user32.SetWindowPos(hwnd,wt.HWND(-1),8,24,width,height,0);user32.SetForegroundWindow(hwnd)
            wait_for(lambda:'indexed All' in log_text() and 'Inbox listed (3 threads' in log_text(),'Inbox and All Mail indexed')
            snapshot('initial','rows=["Project checkpoint", "Design review", "Meeting notes"]')
            time.sleep(.4);shot(hwnd,out/'initial.png');assert 'target UID: 3' in remote('status')
            start=time.monotonic();n=0;archived=False;refreshed=False;checked=False
            while time.monotonic()-start<11:
                t=time.monotonic()-start
                if t>=2 and not archived:
                    assert 'target UID: absent' in remote('archive');archived=True
                if t>=3.5 and not refreshed:trigger('refresh-remote-archive');refreshed=True
                if t>=8 and not checked:
                    expected='rows=["Project checkpoint", "Design review", "Meeting notes"]' if a.variant=='before' else 'rows=["Design review", "Meeting notes"]'
                    snapshot('after-refresh',expected);shot(hwnd,out/'after-refresh.png');checked=True
                shot(hwnd,frames/f'{n:04d}.png');n+=1;time.sleep(max(0,start+n/3-time.monotonic()))
            assert checked,'Missing after-refresh screenshot'
            if a.variant=='after':
                trigger('done');wait_for(lambda:'Done listed' in log_text(),'Done view loaded'); assert 'Project checkpoint' in snapshot('done-check','view=Done');shot(hwnd,out/'done.png')
                trigger('inbox');time.sleep(1);assert 'target UID: 4' in remote('restore');trigger('refresh-restore');time.sleep(2);snapshot('restored','rows=["Project checkpoint", "Design review", "Meeting notes"]');shot(hwnd,out/'restored.png')
                assert 'target UID: absent' in remote('archive');trigger('refresh-repeat');time.sleep(2);snapshot('repeat-archive','rows=["Design review", "Meeting notes"]');shot(hwnd,out/'repeat-archive.png')
            print(f'{a.variant}: visual scenario passed; {n} window frames',flush=True)
        finally:
            proc.terminate();proc.wait(timeout=15)
    finally:
        server.terminate();server.wait(timeout=15)
