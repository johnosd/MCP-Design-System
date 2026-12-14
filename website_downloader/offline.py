"""Token-aware transformations of copies only. No network IO."""
import os
from pathlib import Path
from urllib.parse import urljoin, urlsplit
import tinycss2
from copy import deepcopy
from functools import lru_cache
from tinycss2.serializer import serialize_string_value, serialize_url
from bs4 import BeautifulSoup


def rewrite_html_worker(job):
    """Spawn-safe CPU worker: no filesystem writes or shared diagnostics."""
    html, base_url, current_path, resources, frames, pages, css_bases = job
    issues, transformations = [], []
    result = rewrite_html(html, base_url, current_path, resources, frames=frames, pages=pages,
                          issues=issues, transformations=transformations, css_bases=css_bases)
    return result, issues, transformations

def relative(target, current):
    return os.path.relpath(target, Path(current).parent).replace("\\", "/")

@lru_cache(maxsize=16)
def _css_syntax(css):
    return tinycss2.parse_stylesheet(css,skip_comments=False,skip_whitespace=False)


def rewrite_css(css, base_url, resolve, issues=None):
    # Only syntax is shared. URL substitutions always use an independent tree/context.
    tokens = deepcopy(_css_syntax(css)) if len(css)<=1024*1024 else tinycss2.parse_stylesheet(css,skip_comments=False,skip_whitespace=False)
    def resolve_value(value):
        if value.startswith(("#","data:")):return value
        return resolve(urljoin(base_url,value))
    def walk(items, imports=False):
        for token in items:
            kind=token.type
            if kind=="error":
                if issues is not None:
                    issues.append({"code":"css_parse", "message":token.message,"source_css_url":base_url})
                continue
            if kind=="url":
                value=resolve_value(token.value)
                token.value=value
                token.representation="url("+serialize_url(value)+")"
            elif kind=="function" and token.lower_name=="url":
                args=[t for t in token.arguments if t.type not in ("whitespace","comment")]
                if len(args)==1 and args[0].type=="string":
                    t=args[0]; t.value=resolve_value(t.value)
                    t.representation='"'+serialize_string_value(t.value)+'"'
            elif kind=="string" and imports:
                token.value=resolve_value(token.value)
                token.representation='"'+serialize_string_value(token.value)+'"'
                imports=False
            if hasattr(token,"prelude"):
                walk(token.prelude, getattr(token,"lower_at_keyword","")=="import")
            if getattr(token,"content",None) is not None: walk(token.content)
            if kind=="function" and token.lower_name!="url": walk(token.arguments)
    walk(tokens)
    return tinycss2.serialize(tokens)

def rewrite_html(html, base_url, current_path, resources, *, frames=None, pages=None, issues=None, transformations=None, css_bases=None):
    soup=BeautifulSoup(html,"html.parser")
    base=soup.find("base",href=True)
    if base:
        base_url=urljoin(base_url,base["href"])
    changes=[]
    head=soup.find("head")
    if head is None:
        head=soup.new_tag("head")
        if soup.html:soup.html.insert(0,head)
        else:soup.insert(0,head)
    charset=head.find("meta",charset=True)
    if charset:charset["charset"]="utf-8"
    else:
        charset=soup.new_tag("meta");charset["charset"]="utf-8";head.insert(0,charset)
    changes.append("declare_utf8_copy")
    def resource(value):
        if value.startswith(("#","data:")): return value
        absolute=urljoin(base_url,value)
        from urllib.parse import urldefrag
        key,fragment=urldefrag(absolute)
        target=resources.get(key)
        if target:
            return relative(target,current_path)+("#"+fragment if fragment else "")
        if urlsplit(absolute).scheme in ("http","https","blob"):
            if issues is not None and not any(i.get("resource_url")==absolute for i in issues):
                issues.append({"code":"resource_missing","resource_url":absolute,"message":"Recurso visual não obtido."})
        return absolute
    for el in list(soup.find_all(True)):
        if el.name=='link' and (any(x in el.get('rel',[]) for x in ('modulepreload','prefetch','preconnect','dns-prefetch')) or (el.get('as')=='script' and 'preload' in el.get('rel',[]))):
            changes.append('remove_executable_preload');el.decompose();continue
        if el.name in ("script","base") or (el.name=="meta" and str(el.get("http-equiv","")).lower() in ("refresh","content-security-policy")):
            changes.append("remove_"+el.name); el.decompose(); continue
        for attr in list(el.attrs):
            if attr.lower().startswith("on") or attr in ("integrity","nonce"):
                del el[attr]; changes.append("remove_"+attr)
        if el.name in ('object','embed'):
            el.attrs.pop('data',None);el.attrs.pop('src',None);el['type']='text/plain'
            changes.append('disable_embedded_document')
            if issues is not None:issues.append({'code':'embedded_document_unsupported','message':'Documento incorporado sem cópia sanitizada; consultar screenshot de referência.'})
        if el.name=="form":
            el["action"]="#"; el["onsubmit"]="return false"
            changes.append("disable_form")
        if el.name=="iframe":
            target=(frames or {}).get(el.get("data-capture-frame")) or (frames or {}).get(el.get("id"))
            if target:
                el.attrs.pop("srcdoc",None); el["src"]=relative(target,current_path)
                # Only sanitized local documents run the authored replay runtime.
                # An opaque sandbox prevents local controls and even SW blocking.
                el['sandbox']='allow-scripts allow-same-origin'
                changes.append("local_rendered_frame")
            else:
                if issues is not None: issues.append({"code":"frame_missing","message":str(el.get("src","srcdoc"))})
                el.attrs.pop('srcdoc',None);el['src']='about:blank';el['sandbox']=''
                changes.append('disable_uncaptured_frame')
        elif el.has_attr("src"):
            el["src"]=resource(el["src"])
        if el.has_attr("poster"): el["poster"]=resource(el["poster"])
        if el.name=="link" and el.has_attr("href"):
            rel=el.get("rel",[])
            if any(x in rel for x in ("stylesheet","icon","preload")):
                el["href"]=resource(el["href"])
            else:
                el["href"]=urljoin(base_url,el["href"])
        if el.name in ("a","area") and el.has_attr("href"):
            value=el["href"]; absolute=urljoin(base_url,value)
            if value.startswith("#"):
                from urllib.parse import unquote
                if soup.find(id=unquote(value[1:])) is None:el["href"]=absolute
                continue
            if urlsplit(absolute).scheme in ("javascript",):
                el["href"]="#"; changes.append("disable_script_link")
            elif pages and absolute.split("#")[0] in pages:
                frag=urlsplit(absolute).fragment
                el["href"]=relative(pages[absolute.split("#")[0]],current_path)+("#"+frag if frag else "")
            else:
                el["href"]=absolute
        if el.has_attr("srcset"):
            # currentSrc is the browser-selected candidate and avoids fetching unused alternatives.
            selected=el.get("data-capture-current-src")
            if selected:
                el["srcset"]=resource(selected)
                if el.name=="img": el["src"]=resource(selected)
            else:
                import re
                el["srcset"]=re.sub(r"(^|,\s*)([^,\s]+)",lambda m:m[1]+resource(m[2]),el["srcset"])
        if el.has_attr("style"):
            # Wrap declarations so the stylesheet token walker handles nested url().
            wrapped=rewrite_css("x{"+el["style"]+"}",base_url,lambda u:resource(u),issues)
            el["style"]=wrapped[wrapped.find("{")+1:wrapped.rfind("}")]
        if el.name=="style":
            style_base=el.get("data-capture-css-base",base_url)
            style_base=(css_bases or {}).get(style_base,style_base)
            css=rewrite_css(el.get_text(),style_base,lambda u:resource(u),issues)
            el.clear(); el.append(css)
    if transformations is not None:
        transformations.append({"artifact":str(current_path),"action":"offline_copy","reason":"Resolver recursos/bases, congelar DOM e impedir reexecução de scripts; preservar aparência observada.","changes":sorted(set(changes)), "source":base_url})
    return str(soup)
