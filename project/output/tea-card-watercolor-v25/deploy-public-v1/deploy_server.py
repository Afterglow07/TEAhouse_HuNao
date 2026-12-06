"""Public single-port deployment wrapper for the v25 teahouse build.

Keeps the original request handlers, but binds 0.0.0.0 / $PORT, accepts the
reverse-proxy host, and serves only the copied playcanvas-static files.
"""
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
import importlib.util
import os
import sys

ROOT = Path(__file__).resolve().parent
PORT = int(os.environ.get('PORT', '3000'))
DB = ROOT / 'data' / 'community.sqlite3'
DB.parent.mkdir(parents=True, exist_ok=True)

original = str(ROOT / 'community_server.py')
sys.argv = [original, '--db', str(DB), '--port', str(PORT), '--min-interval', '8']
spec = importlib.util.spec_from_file_location('teahouse_community_server', original)
server = importlib.util.module_from_spec(spec)
spec.loader.exec_module(server)
server.ROOT = ROOT


class PublicHandler(server.Handler):
    def host_ok(self):
        return bool(self.headers.get('Host', '').strip())

    def origin_ok(self):
        return self.headers.get('Origin', '').rstrip('/') in server.public_config.origins(PORT)

    def _static_ok(self, path):
        decoded = Path(self.translate_path(path)).resolve()
        root = ROOT.resolve()
        try:
            relative = decoded.relative_to(root)
        except ValueError:
            return False
        if any(part.startswith('.') or part in {'src', 'data', '__pycache__'} for part in relative.parts):
            return False
        if decoded.suffix.lower() in {'.py', '.pyc', '.db', '.sqlite', '.sqlite3', '.log', '.md', '.ps1', '.sh'}:
            return False
        return True

    def do_GET(self):
        path = urlsplit(self.path).path
        if path.startswith('/api/') or self._static_ok(path):
            return super().do_GET()
        self.send_error(404)

    def do_HEAD(self):
        path = urlsplit(self.path).path
        if path.startswith('/api/') or self._static_ok(path):
            return super().do_HEAD()
        self.send_error(404)


class PublicServer(ThreadingHTTPServer):
    """Reverse-proxy friendly server.

    Python's default listen backlog is 5. A cold visitor asks for ~70 assets at
    once, so the accept queue can overflow and the proxy then fails to connect
    upstream and answers 502. A large backlog plus daemon threads avoids that.
    """
    request_queue_size = 256
    daemon_threads = True
    allow_reuse_address = True


if __name__ == '__main__':
    print(f'Teahouse on port {PORT}; local database initialized', flush=True)
    PublicServer((os.environ.get('TEAHOUSE_BIND_HOST', '127.0.0.1'), PORT), PublicHandler).serve_forever()
