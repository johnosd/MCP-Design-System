"""Local controlled acquisition fixtures. Never contacts public sites."""
import threading
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer

class LocalFixture(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path=="/missing":
            self.send_error(404); return
        if self.path.endswith(".css"):
            kind,body="text/css",b'h1{color:#d00000} p{color:#0000d0}'
        elif self.path.endswith(".svg"):
            kind,body="image/svg+xml",b'<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20"><rect width="20" height="20" fill="red"/></svg>'
        else:
            kind="text/html; charset=utf-8"
            body=b'<!doctype html><html><head><link rel="stylesheet" href="/style.css"></head><body><h1 id="title">Before</h1><img src="/image.svg"><script>document.querySelector("h1").textContent="Rendered by JavaScript"</script></body></html>'
        self.send_response(200);self.send_header("Content-Type",kind);self.send_header("Content-Length",str(len(body)));self.end_headers();self.wfile.write(body)
    def log_message(self,*_):pass

@contextmanager
def local_site(handler=LocalFixture):
    server=ThreadingHTTPServer(("127.0.0.1",0),handler)
    thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    try:yield f"http://127.0.0.1:{server.server_port}"
    finally:server.shutdown();server.server_close();thread.join()
