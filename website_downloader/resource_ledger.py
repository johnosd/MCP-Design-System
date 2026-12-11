"""Context-private replay ledger. Never persisted with request credentials."""
import hashlib,json,re
from pathlib import Path
from time import monotonic
from .restoration import replay_policy


class ResourceLedger:
    def __init__(self,partition):
        self.partition=partition;self.entries=[];self.vary={};self.bootstrap_bytes=0
        self.counters={'cache_hits':0,'replay_bytes':0,'ledger_refused':0}

    def identity(self,request):return (request.url,request.method,request.resource_type)

    def request(self,request):
        headers=request.headers
        private={k:headers.get(k,'') for k in sorted({'accept','accept-language','authorization','cookie','origin','range'}|self.vary.get(self.identity(request),set()))}
        variant=hashlib.sha256(json.dumps(private,sort_keys=True).encode()).hexdigest()
        return {'url':request.url,'method':request.method,'resource_type':request.resource_type,
                'partition':self.partition,'variant_key':variant}

    def record(self,request,body,content_type,status,*,headers=None,body_path=None):
        if request.method not in ('GET','HEAD') or not 200<=status<300:return
        headers=headers or {};vary={v.strip().lower() for v in headers.get('vary','').split(',') if v.strip()}
        key=self.identity(request);self.vary.setdefault(key,set()).update(vary)
        bootstrap=request.resource_type in ('document','xhr','fetch')
        if bootstrap and self.bootstrap_bytes+len(body)>64*1024*1024:
            self.counters['ledger_refused']+=1;return
        control=headers.get('cache-control','').lower();age=re.search(r'\bmax-age\s*=\s*"?(\d+)',control)
        cacheable=not bootstrap and 'no-store' not in control and '*' not in vary and bool(age and int(age[1])>0)
        if not bootstrap and not cacheable:return
        record={'url':request.url,'method':request.method,'resource_type':request.resource_type,'headers':dict(request.headers),
                'status':status,'content_type':content_type,'expires':monotonic()+int(age[1]) if cacheable else None,'bootstrap':bootstrap}
        if body_path is not None and not bootstrap:
            record.update(body_path=str(body_path),body_sha256=hashlib.sha256(body).hexdigest())
        else:record['body']=body;self.bootstrap_bytes+=len(body) if bootstrap else 0
        self.entries.append(record)

    @property
    def responses(self):
        rows=[]
        for e in self.entries:
            key=(e['url'],e['method'],e['resource_type']);vary=self.vary.get(key,set())
            if '*' in vary or (e['expires'] is not None and monotonic()>=e['expires']):continue
            names={'accept','accept-language','authorization','cookie','origin','range'}|vary
            variant=hashlib.sha256(json.dumps({k:e['headers'].get(k,'') for k in sorted(names)},sort_keys=True).encode()).hexdigest()
            rows.append({'request':{k:e[k] for k in ('url','method','resource_type')}|{'partition':self.partition,'variant_key':variant},
                'response':{k:e[k] for k in ('status','content_type','body','body_path','body_sha256') if k in e}})
        return rows

    def policy(self):return replay_policy(self.responses)

    def cached(self,request):
        if request.resource_type not in ('stylesheet','image','font','script','media'):return {'decision':'abort'}
        result=self.policy()(self.request(request))
        if result['decision']=='fulfill':
            self.counters['cache_hits']+=1;self.counters['replay_bytes']+=len(result['body'])
        return result
