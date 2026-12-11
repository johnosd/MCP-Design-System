"""Local dependency graph and inert copies. No network clients are used."""
import base64,hashlib,mimetypes,posixpath,re
from pathlib import Path
from urllib.parse import urlsplit,urljoin,unquote,urldefrag
from bs4 import BeautifulSoup
from ..offline import rewrite_css,relative
from .source import safe_path

EMPTY="data:,"
DROP={"script","base","object","embed","applet"}
ACTIVE_EXT={".js",".mjs",".cjs",".exe",".bat",".ps1"}
class AssetBundle:
    def __init__(self,source,package,options,issues,check=lambda:None):
        self.source,self.package,self.options,self.issues,self.check=source,Path(package),options,issues,check
        self.resolved={};self.contexts={c["html_path"]:c for c in source.contexts}
        self.remote={}
        for resource in source.resources:
            path=resource.get("local_path")
            if path:
                for url in (resource.get("url"),resource.get("final_url"),*resource.get("aliases",[])):
                    if url:self.remote.setdefault(url,[]).append(resource)
    def missing(self,value):
        item={"code":"missing_dependency","message":"Dependência local indisponível: "+str(value)}
        if item not in self.issues:self.issues.append(item)
        return EMPTY
    def resolve_source(self,value,source_path,context):
        parsed=urlsplit(value)
        if parsed.scheme in ("http","https"):
            candidates=self.remote.get(urldefrag(value)[0],[])
            for resource in candidates:
                if any(all(u.get(k)==context.get(k) for k in ("page_id","mode","state_id")) for u in resource.get("used_by",[])):
                    return resource["local_path"]
            return candidates[0]["local_path"] if len(candidates)==1 else None
        if parsed.scheme or parsed.netloc:return None
        path=unquote(parsed.path)
        resolved=posixpath.normpath(path.lstrip("/") if path.startswith("/") else posixpath.join(posixpath.dirname(source_path),path))
        try:
            if safe_path(self.source.root,resolved).is_file():return resolved
        except ValueError:return None
        return None
    def url(self,value,source_path,current,context):
        if not value:return value
        if value.startswith("#"):return value
        if value.lower().startswith("data:"):
            return value if re.match(r"data:(image/|font/|application/(?:octet-stream|font-))",value,re.I) else EMPTY
        parsed=urlsplit(value)
        if parsed.scheme=="http" and parsed.netloc=="127.0.0.1:48999":
            local=unquote(parsed.path).lstrip("/")
            try:
                if safe_path(self.package,local).is_file():return relative(local,current)
            except ValueError:pass
        path=self.resolve_source(value,source_path,context)
        if path is None:return self.missing(value)
        try:target=self.asset(path,context)
        except (OSError,ValueError) as error:return self.missing(str(error))
        return (target if target.startswith("data:") else relative(target,current))+("#"+urlsplit(value).fragment if urlsplit(value).fragment else "")
    def asset(self,path,context):
        suffix=Path(path).suffix.lower()
        if suffix in ACTIVE_EXT:raise ValueError("Recurso executável recusado: "+path)
        key=(path,context["context_id"] if suffix in (".css",".html",".htm",".svg") else "")
        if key in self.resolved:return self.resolved[key]
        self.check()
        body=self.source.reader.read(path)
        digest=hashlib.sha256(body+(str(key).encode() if suffix in (".css",".html",".htm",".svg") else b"")).hexdigest()
        if not re.fullmatch(r"\.[a-z0-9]{1,8}",suffix):suffix=".bin"
        name="ds-assets/"+digest+suffix
        self.resolved[key]=name
        if suffix in (".woff",".woff2",".ttf",".otf",".eot"):
            # Fonts are embedded on reference to avoid CORS failures in sandboxed frames.
            mime={".woff":"font/woff",".woff2":"font/woff2",".ttf":"font/ttf",".otf":"font/otf",".eot":"application/vnd.ms-fontobject"}[suffix]
            name="data:"+mime+";base64,"+base64.b64encode(body).decode()
            self.resolved[key]=name
            return name
        if suffix==".css":
            body=self.css(body.decode("utf-8",errors="replace"),path,name,context).encode()
        elif suffix in (".html",".htm"):
            body=self.html(body.decode("utf-8",errors="replace"),path,name,context).encode()
        elif suffix==".svg":
            soup=BeautifulSoup(body.decode("utf-8",errors="replace"),"html.parser")
            for el in list(soup.find_all(True)):
                if el.name in ("script","foreignobject","foreignObject"):el.decompose();continue
                for attr in list(el.attrs):
                    if attr.lower().startswith("on"):del el[attr]
                    elif attr in ("href","xlink:href") and not str(el[attr]).startswith("#"):el[attr]=EMPTY
                if el.has_attr("style"):el["style"]=self.css("x{"+el["style"]+"}",path,name,context)[2:-1]
            body=str(soup).encode()
        target=safe_path(self.package,name);target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(body)
        self.enforce_size()
        return name
    def enforce_size(self):
        if sum(f.stat().st_size for f in self.package.rglob("*") if f.is_file())>self.options.max_output_bytes:
            raise ValueError("output_limit: dependências excedem limite.")
    def css(self,text,path,current,context):
        return rewrite_css(text,path,lambda value:self.url(value if urlsplit(value).scheme or value.startswith("/") else "/"+value,path,current,context),self.issues)
    def html(self,text,path,current,context,*,keep_ids=None):
        soup=BeautifulSoup(text,"html.parser")
        for el in list(soup.find_all(True)):
            if el.parent is None:continue
            name=el.name.lower()
            if name in DROP or (name=="meta" and el.get("http-equiv")):
                el.decompose();continue
            if name=="link" and "stylesheet" not in el.get("rel",[]):
                el.decompose();continue
            for attr in list(el.attrs):
                if attr.lower().startswith("on") or attr.lower() in ("action","formaction","method","target","ping","integrity","nonce","srcdoc","autofocus","autoplay"):
                    del el[attr]
            if name in ("body","form"):el["inert"]=""
            if name in ("a","area"):el.attrs.pop("href",None)
            if name=="button":el["type"]="button"
            if name=="iframe":
                src=el.get("src")
                el["sandbox"]=""
                if src:
                    mapped=self.resolve_source(src,path,context)
                    if mapped and mapped in self.contexts:
                        el["src"]=self.url(src,path,current,self.contexts[mapped])
                    else:el.attrs.pop("src",None);self.missing(src)
            elif el.has_attr("src"):
                el["src"]=self.url(str(el["src"]),path,current,context)
            if name=="link" and el.has_attr("href"):el["href"]=self.url(el["href"],path,current,context)
            if el.has_attr("poster"):el["poster"]=self.url(el["poster"],path,current,context)
            if el.has_attr("srcset"):
                # The captured currentSrc is authoritative; otherwise retain only a local src.
                selected=el.get("data-capture-current-src")
                if selected:el["src"]=self.url(selected,path,current,context)
                el.attrs.pop("srcset",None)
            if el.has_attr("style"):
                wrapped=self.css("x{"+el["style"]+"}",path,current,context)
                el["style"]=wrapped[wrapped.find("{")+1:wrapped.rfind("}")]
            if name=="style":
                css=self.css(el.get_text(),path,current,context);el.clear();el.append(css.replace("</style","<\\/style"))
        if soup.head is None:
            head=soup.new_tag("head")
            if soup.html:soup.html.insert(0,head)
            else:soup.insert(0,head)
        if not soup.head.find("meta",charset=True):
            meta=soup.new_tag("meta");meta["charset"]="utf-8";soup.head.insert(0,meta)
        return str(soup)
