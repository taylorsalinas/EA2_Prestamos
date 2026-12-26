"""Frontend con proxy fijo; API_BASE_URL debe apuntar al stage de API Gateway."""
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.error import HTTPError,URLError
from urllib.parse import urlsplit
import os
ROOT=Path(__file__).parent
API=os.getenv("API_BASE_URL","").rstrip("/")
class Handler(SimpleHTTPRequestHandler):
    def __init__(self,*a,**kw):super().__init__(*a,directory=str(ROOT),**kw)
    def proxy(self):
        if not API or urlsplit(API).scheme not in {"http","https"}:
            self.send_error(503,"API_BASE_URL no configurada");return
        path=urlsplit(self.path).path
        if not path.startswith("/api/") or ".." in path:
            self.send_error(400);return
        try:
            length=int(self.headers.get("Content-Length","0"))
            if not 0<=length<=8192:raise ValueError()
        except ValueError:self.send_error(413);return
        body=self.rfile.read(length) if self.command=="POST" else None
        req=Request(API+path[4:],data=body,method=self.command,headers={"Content-Type":"application/json"})
        try:
            result=urlopen(req,timeout=20);code=result.status;data=result.read()
        except HTTPError as exc:code=exc.code;data=exc.read()
        except (URLError,TimeoutError):code=502;data=b'{"error":"API no disponible"}'
        self.send_response(code);self.send_header("Content-Type","application/json")
        self.send_header("Content-Length",str(len(data)));self.end_headers();self.wfile.write(data)
    def do_GET(self):
        if self.path=="/healthz":
            self.send_response(200);self.end_headers();self.wfile.write(b"ok");return
        if self.path.startswith("/api/"):self.proxy()
        elif urlsplit(self.path).path in {"/","/index.html"}:super().do_GET()
        else:self.send_error(404)
    def do_POST(self):self.proxy()
if __name__=="__main__":ThreadingHTTPServer(("0.0.0.0",int(os.getenv("PORT","8080"))),Handler).serve_forever()
