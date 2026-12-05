"""A stand-in for a Firebase Realtime Database (REST: GET/PUT/DELETE on <path>.json), in memory, for tests.
Also serves a copy of index.html whose SHARED_DB points at itself, so the open (no-Claude) mode can be tested over http.
Usage: python tests/fakedb.py [port]   ->  http://localhost:<port>/index.html  (db at http://localhost:<port>/db)"""
import json, os, re, sys, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
DATA = {}; LOCK = threading.Lock()
def page():
    s = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    return re.sub(r"const SHARED_DB='[^']*';", lambda m: f"const SHARED_DB='http://localhost:{PORT}/db';", s, count=1).encode('utf-8')
def walk(parts, make=False):
    node = DATA
    for p in parts[:-1]:
        if p not in node or not isinstance(node[p], dict):
            if not make: return None, None
            node[p] = {}
        node = node[p]
    return node, parts[-1] if parts else None
class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def cors(self):
        self.send_header('Access-Control-Allow-Origin', '*'); self.send_header('Access-Control-Allow-Methods', 'GET,PUT,DELETE,OPTIONS'); self.send_header('Access-Control-Allow-Headers', '*')
    def out(self, code, body, ctype='application/json'):
        self.send_response(code); self.cors(); self.send_header('Content-Type', ctype); self.send_header('Content-Length', str(len(body))); self.end_headers(); self.wfile.write(body)
    def parts(self):
        p = self.path.split('?')[0]
        if not p.startswith('/db'): return None
        p = p[3:].strip('/')
        if p.endswith('.json'): p = p[:-5]
        return [x for x in p.split('/') if x]
    def do_OPTIONS(self): self.out(204, b'')
    def do_GET(self):
        if self.path.split('?')[0] in ('/', '/index.html'): return self.out(200, page(), 'text/html; charset=utf-8')
        if self.path.startswith('/__dump'):
            with LOCK: return self.out(200, json.dumps(DATA).encode())
        ps = self.parts()
        if ps is None: return self.out(404, b'null')
        with LOCK:
            if not ps: v = DATA
            else:
                node, k = walk(ps); v = node.get(k) if node is not None else None
            self.out(200, json.dumps(v).encode())
    def do_PUT(self):
        ps = self.parts(); n = int(self.headers.get('Content-Length') or 0); v = json.loads(self.rfile.read(n) or b'null')
        with LOCK:
            node, k = walk(ps, True); node[k] = v
        self.out(200, json.dumps(v).encode())
    def do_DELETE(self):
        ps = self.parts()
        with LOCK:
            node, k = walk(ps)
            if node is not None: node.pop(k, None)
        self.out(200, b'null')
if __name__ == '__main__':
    print(f'http://localhost:{PORT}/index.html', flush=True)
    ThreadingHTTPServer(('localhost', PORT), H).serve_forever()
