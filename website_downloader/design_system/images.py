"""Small image checks shared by the catalog builders."""


def blank_image(path, cache):
    """A uniform screenshot is not a usable visual reference."""
    if path in cache:
        return cache[path]
    result = True
    try:
        from PIL import Image, ImageStat
        with Image.open(path) as image:
            small = image.convert("RGB")
            small.thumbnail((96, 96))
            stat = ImageStat.Stat(small)
            colors = small.quantize(colors=16).getcolors() or []
            dominant = max((n for n, _ in colors), default=0) / max(1, small.width * small.height)
            result = max(stat.stddev) < 4 or dominant > .97 or small.width < 4 or small.height < 4
    except Exception:
        result = True
    cache[path] = result
    return result


def usable_image(package, path, cache):
    """Package-relative path of a non-uniform image, or None."""
    if not path:
        return None
    from .source import safe_path
    try:
        target = safe_path(package, path, must_exist=True)
    except (ValueError, OSError):
        return None
    return None if blank_image(target, cache) else path
