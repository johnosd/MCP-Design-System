"""Reject browser requests from outside the local management origin."""
from urllib.parse import urlsplit

from flask import jsonify, request


def install_guard(app):
    @app.before_request
    def local_origin_only():
        try:
            host = urlsplit("//" + request.host)
            allowed = host.hostname in {"localhost", "127.0.0.1", "::1"}
            allowed = allowed and host.username is None and host.password is None
            host.port
        except ValueError:
            allowed = False
        if not allowed:
            return jsonify(error="A aplicação aceita somente endereços locais.", code="local_host_required"), 403
        if request.method not in {"GET", "HEAD", "OPTIONS"}:
            origin = request.headers.get("Origin")
            site = request.headers.get("Sec-Fetch-Site")
            if (origin is not None and origin != request.scheme + "://" + request.host) or (
                site is not None and site not in {"same-origin", "none"}
            ):
                return jsonify(error="A ação deve partir da própria aplicação local.", code="local_origin_required"), 403
