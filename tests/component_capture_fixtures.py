"""Local behavior corpus for feature004; no public domains or remote providers."""
from local_site import LocalFixture

STYLE='''body{font:16px Arial;margin:20px}button{padding:10px}.cards{display:grid;grid-template-columns:repeat(2,1fr);gap:16px}.card{padding:20px;transition:transform .2s}.card:hover{transform:translateY(-5px)}@media(min-width:500px){button:hover{background:#acdef0}}@media(max-width:500px){.cards{grid-template-columns:1fr}}#panel{opacity:0;transition:opacity .25s}#panel.open{opacity:1}#pseudo::before{content:'+';display:inline-block;animation:pulse 1s infinite alternate}@keyframes pulse{from{opacity:.2;transform:translateX(0)}to{opacity:1;transform:translateX(10px)}}.scroll{height:180px;overflow:auto}.long{height:1200px}'''
INNER='''<!doctype html><html><head><style>'''+STYLE+'''</style></head><body><h1>Reference hero</h1><main><section class="cards"><article class="card">Card</article><article class="card">Other card</article></section></main><button type="button" aria-controls="panel" aria-expanded="false" onclick="const p=document.querySelector('#panel');p.classList.toggle('open');this.setAttribute('aria-expanded',p.classList.contains('open'))">Open panel</button><div id="panel">Panel contents</div><div id="pseudo">Pseudo</div><svg width="100" height="80"><circle id="stroke" cx="35" cy="35" r="20" fill="none" stroke="red" stroke-dasharray="120"/></svg><div class="scroll"><div class="long">Start<p style="padding-top:600px">Middle</p><p>End</p></div></div><script>document.querySelector('#stroke').animate([{strokeDashoffset:'120px'},{strokeDashoffset:'0px'}],{duration:1000,iterations:Infinity});</script></body></html>'''


class ComponentFixture(LocalFixture):
    mutations=0
    payload_requests=0
    def do_POST(self):
        type(self).mutations+=1;self.send_response(409);self.end_headers()
    def do_GET(self):
        if self.path=='/payload':
            type(self).payload_requests+=1;body=INNER
        elif self.path=='/shell':
            body='''<!doctype html><h1>Useful shell</h1><script>fetch('/payload').then(r=>r.text()).then(t=>{let f=document.createElement('iframe');f.setAttribute('title','Reference preview');f.srcdoc=t;document.body.append(f)})</script>'''
        elif self.path=='/components':body=INNER
        elif self.path=='/business-get':
            type(self).mutations+=1;body='Business endpoint'
        elif self.path=='/reordered':
            body='''<!doctype html><h1>Dynamic frames</h1><script>
            let n=Number(localStorage.getItem('visits')||0)+1;localStorage.setItem('visits',n);
            const auxiliary=()=>{const f=document.createElement('iframe');f.title='Auxiliary';f.srcdoc='<p>Auxiliary</p>';document.body.append(f)};
            if(n%2)auxiliary();
            fetch('/payload').then(r=>r.text()).then(t=>{const f=document.createElement('iframe');f.title='Reference preview';f.srcdoc=t;document.body.append(f);if(!(n%2))auxiliary()});
            </script>'''
        elif self.path=='/safety':
            body=INNER.replace("p.classList.toggle('open');", "p.classList.toggle('open');fetch('/business-get').catch(()=>{});fetch('/change',{method:'POST'}).catch(()=>{});")
        else:return super().do_GET()
        encoded=body.encode();self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.send_header('Content-Length',str(len(encoded)));self.end_headers();self.wfile.write(encoded)
