"""Count repeated diagnostics without hiding their contexts or changing JSON list surfaces."""
import json


class IssueLog(list):
    def __init__(self,rows=()):
        super().__init__();self.index={};self.extend(rows)

    def append(self,source):
        if not isinstance(source,dict):return super().append(source)
        key=json.dumps({k:v for k,v in source.items() if k not in ('count','occurrences','occurrences_truncated')},sort_keys=True,default=str)
        if key in self.index:
            row=self.index[key];row['count']=row.get('count',1)+source.get('count',1)
            if len(row['occurrences'])<64:row['occurrences'].append({k:source[k] for k in ('page_id','mode','frame_id','state_id','source_css_url','source_path') if k in source})
            else:row['occurrences_truncated']=True
            return
        row=dict(source);row.setdefault('count',1)
        row.setdefault('occurrences',[{k:source[k] for k in ('page_id','mode','frame_id','state_id','source_css_url','source_path') if k in source}])
        self.index[key]=row;super().append(row)

    def extend(self,rows):
        for row in rows:self.append(row)
