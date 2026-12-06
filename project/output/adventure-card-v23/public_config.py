"""Explicit same-origin settings for a future HTTPS reverse proxy."""
import os
from urllib.parse import urlsplit
PUBLIC_ORIGIN=os.environ.get('TEAHOUSE_PUBLIC_ORIGIN','').rstrip('/')
if PUBLIC_ORIGIN:
 u=urlsplit(PUBLIC_ORIGIN)
 if u.scheme!='https' or not u.hostname or u.username or u.password or u.path or u.query or u.fragment:raise RuntimeError('TEAHOUSE_PUBLIC_ORIGIN must be an HTTPS origin without path or credentials')
def hosts(port):
 return {f'127.0.0.1:{port}',f'localhost:{port}'}|({urlsplit(PUBLIC_ORIGIN).netloc} if PUBLIC_ORIGIN else set())
def origins(port):
 return {f'http://127.0.0.1:{port}',f'http://localhost:{port}'}|({PUBLIC_ORIGIN} if PUBLIC_ORIGIN else set())
