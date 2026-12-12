"""Saved sites and design systems (planning stub). No Flask here.

See .sdd/specs/006-gestao-web-claude/logic/replace-and-delete.md and data-model.md.
"""


def list_sites(root):
    """SiteRow dicts for every folder in <root>/sites."""
    raise NotImplementedError


def set_origin(root, item_id, url):
    raise NotImplementedError


def delete_site(root, item_id, *, delete_design_systems=False):
    """Return the deleted ids; BusyError while an operation uses the item."""
    raise NotImplementedError


def recapture_runner(root, item_id, *, url=None):
    """Return (options, runner(log, capture_id) -> CaptureResult, metadata) for app._enqueue."""
    raise NotImplementedError


def list_design_systems(root):
    raise NotImplementedError


def delete_design_system(root, ds_id):
    raise NotImplementedError
