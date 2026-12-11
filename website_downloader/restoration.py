"""Safe restoration: known read replay and unique contextual target resolution."""
import asyncio
import hashlib
import math
from time import monotonic
from typing import Protocol, Callable


class RestorationPort(Protocol):
    async def restore(self, request_policy: Callable[[dict], dict], remaining_seconds: float) -> dict:
        """Restore with replay-only bootstrap responses; return observable frames/nodes."""
        ...

    async def apply(self, frame_ref: str, node_ref: str, action: dict, remaining_seconds: float) -> dict:
        """Apply a safe action to the uniquely resolved target and return its observation."""
        ...


async def restore_state(reference: dict, action: dict, *, port: RestorationPort,
                        remaining_seconds: float) -> dict:
    """Resolve context by evidence, replay known reads, and never permit live business calls."""
    from .component_evidence import match_instances
    if type(remaining_seconds) not in (int,float) or not math.isfinite(remaining_seconds) or remaining_seconds<=0:
        return {'status':'pending','reason':'time_limit'}
    if action.get('type') not in ('click','hover','focus','select'):
        return {'status':'pending','reason':'unsafe_action'}
    deadline=monotonic()+remaining_seconds
    left=lambda:max(0,deadline-monotonic())
    policy=replay_policy(reference.get('responses',[]))
    async with asyncio.timeout(remaining_seconds):
        current=await port.restore(policy,left())
        frames=reference.get('frames',[])
        source=[f for f in frames if f.get('ref')==action.get('frame_ref')]
        if len(source)!=1:return {'status':'pending','reason':'frame_reference_ambiguous'}
        def frame_nodes(rows):return [dict(f,frame_key=f.get('parent_key','document-tree')) for f in rows]
        matches=match_instances(frame_nodes(frames),frame_nodes(current.get('frames',[])))
        found=next((m for m in matches if m['reference_ref']==source[0]['ref']),{})
        if found.get('status')!='verified':return {'status':'pending','reason':'frame_'+found.get('status','missing')}
        target=next(f for f in current['frames'] if f['ref']==found['current_ref'])
        nodes=match_instances(source[0].get('nodes',[]),target.get('nodes',[]))
        node=next((m for m in nodes if m['reference_ref']==action.get('element_ref')), {})
        if node.get('status')!='verified':return {'status':'pending','reason':'target_'+node.get('status','missing')}
        return await port.apply(target['ref'],node['current_ref'],action,left())


def replay_policy(responses):
    """No network fallback: unknown or version-ambiguous reads are refused."""
    def key(request):return tuple(request.get(k,'') for k in ('url','method','resource_type','partition','variant_key'))
    index={}
    for entry in responses:
        request=entry.get('request',{});response=entry.get('response',{})
        if request.get('method') not in ('GET','HEAD') or not 200<=response.get('status',0)<300:continue
        body=response.get('body')
        path=response.get('body_path')
        if body is None and isinstance(path,str):
            digest=response.get('body_sha256')
            if not isinstance(digest,str) or len(digest)!=64:continue
            group=index.setdefault(key(request),{})
            group[digest]={'decision':'fulfill','body_path':path,'status':response['status'],
                          'content_type':response.get('content_type','application/octet-stream')}
            continue
        if not isinstance(body,(str,bytes)):continue
        digest=hashlib.sha256(body.encode() if isinstance(body,str) else body).hexdigest()
        group=index.setdefault(key(request),{})
        group[digest]={'decision':'fulfill','body':body,'status':response['status'],
                      'content_type':response.get('content_type','application/octet-stream')}
    def policy(request):
        group=index.get(key(request),{}) if request.get('method') in ('GET','HEAD') else {}
        if len(group)!=1:return {'decision':'abort'}
        result=dict(next(iter(group.values())))
        if 'body_path' in result:
            from pathlib import Path
            try:result['body']=Path(result.pop('body_path')).read_bytes()
            except OSError:return {'decision':'abort'}
            if hashlib.sha256(result['body']).hexdigest()!=next(iter(group)):return {'decision':'abort'}
        return result
    return policy


class RestorationFailures:
    """Circuit per frame and repeated cause; independent frames are unaffected."""
    def __init__(self,limit=2):self.limit=limit;self.failures={}
    def record(self,frame,cause):
        previous,count=self.failures.get(frame,(None,0))
        self.failures[frame]=(cause,count+1 if previous==cause else 1)
    def reset(self,frame):self.failures.pop(frame,None)
    def blocked(self,frame):return self.failures.get(frame,(None,0))[1]>=self.limit
