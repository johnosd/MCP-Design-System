"""Persisted app settings (planning stub). Format in .sdd/specs/006-gestao-web-claude/data-model.md."""


def load_settings(root):
    """Defaults merged with <root>/app-settings.json, plus a 'warnings' list."""
    raise NotImplementedError


def save_settings(root, changes):
    """Validate partial sections with CaptureOptions/GenerationOptions and persist atomically."""
    raise NotImplementedError


def reset_settings(root):
    raise NotImplementedError
