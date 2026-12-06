"""Start the local preview without a visible helper window; never replace an occupied port."""
from pathlib import Path
import socket,subprocess,sys,json,time,urllib.request
O=Path(__file__).resolve().parent;ROOT=O.parents[1];PORT=8126
with socket.socket() as sock:
 if sock.connect_ex(('127.0.0.1',PORT))==0:
  print('Port 8126 is already in use. Existing process was left running.');sys.exit(1)
flags=(subprocess.CREATE_NO_WINDOW|subprocess.CREATE_NEW_PROCESS_GROUP) if sys.platform=='win32' else 0
with (O/'server.out.log').open('ab') as out,(O/'server.err.log').open('ab') as err:
 p=subprocess.Popen([sys.executable,'-u',str(O/'community_server.py')],cwd=ROOT,stdin=subprocess.DEVNULL,stdout=out,stderr=err,creationflags=flags,close_fds=True)
(O/'server-process.json').write_text(json.dumps({'pid':p.pid,'port':PORT,'script':str(O/'community_server.py')},indent=2),encoding='utf-8')
for _ in range(40):
 try:
  with urllib.request.urlopen(f'http://127.0.0.1:{PORT}/api/teahouse-stories?scope=house',timeout=1) as r:
   if r.status==200:print(f'Preview running: http://127.0.0.1:{PORT}/output/experience-community-v20/playcanvas-static/index.html');break
 except Exception:
  if p.poll() is not None:raise SystemExit('Preview failed; see server.err.log')
  time.sleep(.1)
else:raise SystemExit('Preview not ready; see server.err.log')
