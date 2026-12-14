"""Shared entry points for CLI, web, and the compatibility facade."""
from pathlib import Path
from .capture import CaptureOptions, capture_site
from .browser_capture import BrowserCaptureAdapter
PROJECT_ROOT=Path(__file__).resolve().parent.parent
SITES_DIR=PROJECT_ROOT/"sites"
CACHE_DIR=PROJECT_ROOT/".cache"/"website-downloader"

def validate_options(url,mode="desktop",device_name=None):
    return CaptureOptions(url,mode=mode,device_name=device_name).url

def capture_with_options(options,*,sites_dir=None,log_callback=None,adapter=None,validator=None,capture_id=None,contexts=None,provenance=None,cache_dir=None):
    root=Path(sites_dir).resolve() if sites_dir is not None else SITES_DIR
    production=adapter is None
    adapter=adapter if adapter is not None else BrowserCaptureAdapter(options,log_callback)
    if validator is None and production:
        from .validation import OfflineValidator
        validator=OfflineValidator(log_callback)
    from contextlib import nullcontext
    with (adapter if hasattr(adapter,"__enter__") else nullcontext(adapter)):
        return capture_site(options,sites_dir=root,adapter=adapter,validator=validator,log_callback=log_callback,capture_id=capture_id,contexts=contexts,provenance=provenance,cache_dir=cache_dir)

def download_site(url,mode="desktop",device_name=None,log_callback=None,*,sites_dir=None,**kwargs):
    options=CaptureOptions(url,mode=mode,device_name=device_name,**kwargs)
    result=capture_with_options(options,sites_dir=sites_dir,log_callback=log_callback)
    if result.output_dir is None:
        import json
        report=json.loads(result.report_path.read_text(encoding="utf-8"))
        reasons="; ".join(i.get("message","") for i in report["issues"])
        message=f"{reasons} Relatório: {result.report_path}"
        if any(i.get("code")=="publication_failed" for i in report["issues"]):
            raise OSError(message)
        raise RuntimeError(message)
    return result.output_dir
