from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from pathlib import Path
import os
os.chdir(Path(__file__).resolve().parents[2])
class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
print('Teahouse preview: http://127.0.0.1:8126/output/decor-exploration-v9/playcanvas-static/index.html?v=decor-9',flush=True)
ThreadingHTTPServer(('127.0.0.1',8126),QuietHandler).serve_forever()
