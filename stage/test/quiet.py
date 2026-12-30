"""quiet.py SCENE [seconds] [godot arguments] : runs a scene with real pictures but no window, so that nobody at the Mac is disturbed. Godot runs embedded, as in its own editor, and this script is the editor it wants to talk to."""
import os,re,signal,socket,subprocess,sys,threading
s=socket.socket(); s.bind(('127.0.0.1',0)); s.listen(4)
def eat(c):
    seen=b''
    try:
        while (x:=c.recv(65536)):
            seen=(seen+x)[-200000:]
            if b'debug_enter' in seen: print('quiet.py: halted by a script error:',' | '.join(dict.fromkeys(re.findall(r'[ -~]{8,}',seen.decode('latin1')))),flush=True); p.kill(); return
    except OSError: pass
def serve():
    while True:
        try: c,_=s.accept()
        except OSError: return
        threading.Thread(target=eat,args=(c,),daemon=True).start()
threading.Thread(target=serve,daemon=True).start()
rest=sys.argv[2:]; wait=float(rest.pop(0)) if rest and rest[0].isdigit() else 300; here=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p=subprocess.Popen(['godot','--embedded','--remote-debug',f'tcp://127.0.0.1:{s.getsockname()[1]}','--path',here,'--audio-driver','Dummy',*([] if '--resolution' in rest else ['--resolution','390x844']),*rest,sys.argv[1]])
signal.signal(signal.SIGTERM,lambda *_:(p.kill(),sys.exit(143)))
try: sys.exit(p.wait(wait))
except subprocess.TimeoutExpired: p.kill(); print('quiet.py: stopped after',wait,'s'); sys.exit(142)
