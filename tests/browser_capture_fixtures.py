"""Nested frame/scroll fixture shared by the critical download E2E."""
from local_site import LocalFixture


class RichFixture(LocalFixture):
    def do_GET(self):
        bodies={
          "/rich":"""<!doctype html><html><body><h1>Wrapper preserved</h1><div id="scroll" style="height:100px;overflow:auto"><div style="height:500px">Start</div><p id="late">Before</p></div><iframe id="preview" src="/embed/"></iframe><script>setTimeout(()=>document.querySelector('#late').textContent='Late after execution',200);document.querySelector('#scroll').onscroll=()=>document.querySelector('#late').dataset.scrolled='yes'</script></body></html>""",
          "/embed/":"""<html><head><base href="/embed/"></head><body><h2 id="frame">Before frame</h2><img src="image.svg"><iframe id="nested" srcdoc="&lt;p id='n'&gt;Before nested&lt;/p&gt;&lt;script&gt;setTimeout(()=&gt;document.querySelector('p').textContent='Nested rendered late',180)&lt;/script&gt;"></iframe><script>setTimeout(()=>document.querySelector('#frame').textContent='Frame rendered late',180)</script></body></html>"""
        }
        if self.path not in bodies:return super().do_GET()
        body=bodies[self.path].encode()
        self.send_response(200);self.send_header("Content-Type","text/html");self.end_headers();self.wfile.write(body)
