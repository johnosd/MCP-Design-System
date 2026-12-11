"""Compatibility facade. All capture work uses the shared pipeline."""
import shutil
import tempfile
from pathlib import Path
from urllib.parse import urlsplit

def get_site_name(url):
    p=urlsplit(url)
    return (p.netloc+p.path.rstrip("/")).replace("/","_")

class WebsiteDownloader:
    DEFAULT_MOBILE_DEVICE="iPhone 13"
    def __init__(self,url,output_dir,log_callback=None,mode="desktop",device_name=None,device_overrides=None):
        from .capture import CaptureOptions
        self.options=CaptureOptions(url,mode=mode,device_name=device_name)
        self.output_dir=Path(output_dir)
        self.device_name=device_name or (self.DEFAULT_MOBILE_DEVICE if mode=="mobile" else None)
        self.log_callback=log_callback
        self.session=None
        if device_overrides:
            raise ValueError("device_overrides não é suportado; selecione um perfil nomeado.")
    def process(self):
        from .service import capture_with_options
        # Never delete caller data, including when the old facade is called directly.
        if self.output_dir.exists():
            raise FileExistsError(str(self.output_dir))
        self.output_dir.parent.mkdir(parents=True,exist_ok=True)
        with tempfile.TemporaryDirectory(prefix="capture-compat-",dir=self.output_dir.parent) as temporary:
            result=capture_with_options(self.options,sites_dir=Path(temporary)/"sites",log_callback=self.log_callback)
            if result.output_dir is None: return False
            self.output_dir.mkdir()
            for child in result.output_dir.iterdir():
                shutil.move(str(child),str(self.output_dir/child.name))
        return True
