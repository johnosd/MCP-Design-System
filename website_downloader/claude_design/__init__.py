"""Claude version of a design system (planning stub).

Command, bundle, validation and publication rules:
.sdd/specs/006-gestao-web-claude/logic/claude-design.md
"""


def generate_claude_version(root, ds_id, *, cli=None, live=None, log=None, cancel=None,
                            model=None, timeout_seconds=1200):
    """Return {"status": "complete"|"error"|"cancelled", "reason": str|None, "generation_id": str}.

    cli: .executable, .status(), .run(command, *, cwd, prompt, env, timeout, cancel, on_event) -> result event.
    live: callable(url, out_dir, timeout) -> {"status": "collected"|"unavailable", "reason": str|None}.
    """
    raise NotImplementedError
