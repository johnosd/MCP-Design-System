"""Feature004 locked collaborators and data. Synthetic evidence, not browser fidelity proof."""
import hashlib
import json
from copy import deepcopy
from pathlib import Path
from capture_complete_fixtures import PNG
from design_system_fixtures import make_modern

PAYLOAD='<!doctype html><button type="button">Menu</button><div>Panel</div>'


def node(ref, fingerprint='toolbar/menu', frame_key='preview', dom_id=None):
    return {'ref':ref,'fingerprint':fingerprint,'frame_key':frame_key,
            'tag':'button','role':'button','name':'Menu','dom_id':dom_id}


def restoration_reference():
    return {'responses':[{'request':{'url':'https://source.test/payload','method':'GET',
                'resource_type':'fetch','partition':'session-a'},
                'response':{'status':200,'body':PAYLOAD,'content_type':'text/html'}}],
        'frames':[{'ref':'old-shell','fingerprint':'shell','nodes':[]},
                  {'ref':'old-preview','fingerprint':'preview','nodes':[node('menu-before')]}]}


class RestorationFixturePort:
    def __init__(self):
        self.decisions=[];self.applied=[]

    async def restore(self,request_policy,remaining_seconds):
        request={'url':'https://source.test/payload','method':'GET','resource_type':'fetch','partition':'session-a'}
        response=request_policy(request);self.decisions.append((request,response))
        for other in ({**request,'url':'https://source.test/change','method':'POST'},
                      {**request,'url':'https://source.test/unknown-business-get'}):
            self.decisions.append((other,request_policy(other)))
        if response.get('decision')!='fulfill' or response.get('body')!=PAYLOAD:
            return {'frames':[{'ref':'new-shell','fingerprint':'shell','nodes':[]}]}
        # Frame order, references and node references changed, identities did not.
        return {'frames':[{'ref':'new-preview','fingerprint':'preview','nodes':[node('menu-after')]},
                          {'ref':'new-shell','fingerprint':'shell','nodes':[]}]}

    async def apply(self,frame_ref,node_ref,action,remaining_seconds):
        self.applied.append({'frame_ref':frame_ref,'node_ref':node_ref,'type':action['type']})
        if frame_ref!='new-preview' or node_ref!='menu-after':
            raise ValueError('Action addressed the wrong component')
        return {'status':'captured','frame_ref':frame_ref,'node_ref':node_ref,'html':'<div>Panel open</div>'}


def action():
    return {'id':'open-panel','type':'click','frame_ref':'old-preview','element_ref':'menu-before',
            'state_id':'s0001','context_id':'p0001/desktop/s0001/preview'}


def motion():
    return {'id':'cta-fade','kind':'web-animation','frame_id':'main','state_id':'initial',
            'target':'[data-capture-motion="cta"]','target_ref':'cta',
            'trigger':{'type':'load'},'status':'replay_candidate',
            'keyframes':[{'offset':0,'opacity':'0'},{'offset':1,'opacity':'1'}],
            'timing':{'duration':250,'delay':0,'endDelay':20,'iterationStart':0,
                      'iterations':1,'easing':'linear','direction':'normal','fill':'both'}}


def write_evidence(root,data):
    path=Path(root)/'analysis/components.v1.json';path.parent.mkdir(parents=True,exist_ok=True)
    body=json.dumps(data,sort_keys=True,ensure_ascii=False,allow_nan=False).encode()
    path.write_bytes(body)
    return {'schema_version':1,'path':'analysis/components.v1.json','sha256':hashlib.sha256(body).hexdigest()}


def evidence_source(base):
    source=make_modern(base)
    report_path=source/'capture-report.json'
    report=json.loads(report_path.read_text(encoding='utf-8'))
    data={'schema_version':1,'capture_id':report['capture_id'],
          'contexts':[{'context_id':'p0001/desktop/initial/main','page_id':'p0001','mode':'desktop',
                       'state_id':'initial','frame_id':'main','document_id':'main'}],
          'instances':[{'id':'cta','family_id':'button-family','kind':'button',
                        'observations':[{'context_id':'p0001/desktop/initial/main','node_ref':'cta',
                                         'selector':'#cta','association':'verified'}]}],
          'actions':[],'motion':{'observations':[motion()],'frames':[]},'gaps':[]}
    report.setdefault('extensions',{})['component_evidence']=write_evidence(source,data)
    report_path.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    return source,data


def duplicate_nodes():
    return ([node('before'),node('clone-a','clone',dom_id='duplicate'),node('clone-b','clone',dom_id='duplicate')],
            [node('after'),node('clone-c','clone',dom_id='duplicate'),node('clone-d','clone',dom_id='duplicate')])
