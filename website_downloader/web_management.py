"""Local library, settings, operations and Claude HTTP surface."""
from flask import Blueprint, Response, jsonify, request, send_file
import threading
from . import library
from . import dirswap
from .busy import BusyError, hold
from .design_system.source import safe_path
from .design_system.publication import SiteBusyError
from .operations_log import get_log
from .settings import load_settings, save_settings, reset_settings


def register_management(app, root_provider, enqueue):
    """Register the management routes.

    root_provider() is evaluated per request; enqueue(options, runner, metadata) is app._enqueue.
    """
    blueprint = Blueprint("management", __name__)
    claude_managers = {}
    manager_lock = threading.Lock()
    def claude_manager():
        from .claude_design.jobs import ClaudeJobs
        key = str(root_provider())
        with manager_lock:
            if key not in claude_managers:
                claude_managers[key] = ClaudeJobs(root_provider())
            return claude_managers[key]

    @blueprint.get("/api/claude/status")
    def claude_status():
        return jsonify(claude_manager().status())

    @blueprint.post("/api/claude/design-systems/<ds_id>")
    def claude_start(ds_id):
        from .claude_design import ClaudeBusyError
        from .claude_design.jobs import UnavailableError
        data = body({"consent"})
        row, _ = library.resolve_design_system(root_provider(), ds_id)
        if not row['source_item_id']:
            return jsonify(error="Este design system não tem captura de origem.", code="source_required"), 400
        if not load_settings(root_provider())["claude"]["consented"]:
            if data.get("consent") is not True:
                return jsonify(error="Confirme o envio de referências e o consumo do plano do Claude.", code="consent_required"), 409
            save_settings(root_provider(), {"claude": {"consented": True}})
        try:
            gid = claude_manager().submit(ds_id)
        except ClaudeBusyError as error:
            return jsonify(error=str(error), code="claude_busy"), 409
        except UnavailableError as error:
            return jsonify(error=str(error), code="claude_unavailable"), 409
        return jsonify(operation_id=gid, status_url=f"/api/claude/operations/{gid}", events_url=f"/api/claude/operations/{gid}/events"), 202

    @blueprint.route("/api/claude/operations/<operation_id>", methods=["GET", "DELETE"])
    def claude_operation(operation_id):
        manager = claude_manager()
        state = manager.get(operation_id)
        if state is None:
            raise FileNotFoundError("Geração do Claude não encontrada.")
        return jsonify(manager.cancel(operation_id) if request.method == "DELETE" else state)

    @blueprint.get("/api/claude/operations/<operation_id>/events")
    def claude_events(operation_id):
        manager = claude_manager()
        if manager.get(operation_id) is None:
            raise FileNotFoundError("Geração do Claude não encontrada.")
        try:
            last = max(0, int(request.headers.get("Last-Event-ID", "0")))
        except ValueError:
            last = 0
        return Response(manager.events(operation_id, last), mimetype="text/event-stream",
                        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})

    @blueprint.before_request
    def recover_library():
        if request.method == "GET" and request.path.startswith("/api/library/"):
            dirswap.recover(root_provider())
            dirswap.purge_trash(root_provider())

    @blueprint.errorhandler(SiteBusyError)
    @blueprint.errorhandler(BusyError)
    def busy(error):
        return jsonify(error=str(error), code="busy"), 409

    @blueprint.errorhandler(FileNotFoundError)
    def missing(error):
        return jsonify(error=str(error), code="not_found"), 404

    @blueprint.errorhandler(ValueError)
    def invalid(error):
        return jsonify(error=str(error), code="origin_required" if str(error).startswith("origin_required:") else "invalid_input"), 400

    def body(allowed):
        data = request.get_json(silent=True)
        if not isinstance(data, dict) or set(data) - set(allowed):
            raise ValueError("Objeto JSON inválido ou opção desconhecida.")
        return data

    @blueprint.get("/api/library/sites")
    def sites():
        return jsonify(sites=library.list_sites(root_provider()))

    @blueprint.get("/api/library/sites/<item_id>/archive")
    def archive(item_id):
        from .app import _archive
        return _archive(library.resolve_site(root_provider(), item_id))

    @blueprint.put("/api/library/sites/<item_id>/origin")
    def origin(item_id):
        return jsonify(library.set_origin(root_provider(), item_id, body({"url"}).get("url")))

    @blueprint.delete("/api/library/sites/<item_id>")
    def delete_site(item_id):
        data = body({"confirm", "delete_design_systems"})
        if data.get("confirm") is not True or type(data.get("delete_design_systems", False)) is not bool:
            raise ValueError("Confirme explicitamente a exclusão definitiva.")
        return jsonify(deleted=library.delete_site(root_provider(), item_id, delete_design_systems=data.get("delete_design_systems", False)))

    @blueprint.post("/api/library/sites/<item_id>/recapture")
    def recapture(item_id):
        data = body({"url"})
        library.resolve_site(root_provider(), item_id)
        token = hold(root_provider(), ["site-" + item_id], exclusive=True)
        try:
            options, runner, metadata = library.recapture_runner(root_provider(), item_id, url=data.get("url"))
            return jsonify(enqueue(options, runner, metadata, release=token.release)), 202
        except BaseException:
            token.release()
            raise

    @blueprint.get("/api/library/design-systems")
    def design_systems():
        return jsonify(design_systems=library.list_design_systems(root_provider()))

    @blueprint.delete("/api/library/design-systems/<ds_id>")
    def delete_design_system(ds_id):
        if body({"confirm"}).get("confirm") is not True:
            raise ValueError("Confirme explicitamente a exclusão definitiva.")
        return jsonify(deleted=library.delete_design_system(root_provider(), ds_id))

    @blueprint.delete("/api/library/design-systems/<ds_id>/claude")
    def delete_version(ds_id):
        if body({"confirm"}).get("confirm") is not True:
            raise ValueError("Confirme explicitamente a exclusão definitiva.")
        return jsonify(deleted=library.delete_claude_version(root_provider(), ds_id))

    @blueprint.get("/library-files/<kind>/<item_id>/<path:relative>")
    def files(kind, item_id, relative):
        if kind == "sites":
            directory = library.resolve_site(root_provider(), item_id)
            if (directory / ".publishing").exists():
                raise FileNotFoundError("Captura incompleta.")
        elif kind in {"ds", "claude"}:
            _, directory = library.resolve_design_system(root_provider(), item_id)
            if kind == "claude":
                directory = safe_path(root_provider(), "design-system/claude/" + item_id)
        else:
            raise FileNotFoundError("Tipo de arquivo desconhecido.")
        try:
            target = safe_path(directory, relative, must_exist=True)
        except ValueError:
            raise FileNotFoundError("Arquivo não encontrado.")
        response = send_file(target)
        response.headers["Content-Security-Policy"] = "sandbox; default-src 'none'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self' data:; media-src 'self' data:; frame-src 'self'; form-action 'none'; base-uri 'none'; script-src 'none'"
        response.headers["X-Content-Type-Options"] = "nosniff"
        if kind == "ds":
            response.headers["Content-Security-Policy"] = "sandbox allow-scripts allow-popups"
        elif kind == "claude" and relative == "design-system.html":
            from .claude_design import runtime
            if runtime.is_authored(target.read_bytes()):
                response.headers["Content-Security-Policy"] = runtime.csp()
        if target.suffix.lower() in {".woff", ".woff2", ".ttf", ".otf"}:
            response.headers["Access-Control-Allow-Origin"] = "null"
        return response

    @blueprint.route("/api/settings", methods=["GET", "PUT", "DELETE"])
    def settings():
        try:
            if request.method == "PUT":
                result = save_settings(root_provider(), request.get_json(silent=True))
            elif request.method == "DELETE":
                result = reset_settings(root_provider())
            else:
                result = load_settings(root_provider())
            return jsonify(result)
        except (ValueError, TypeError) as error:
            return jsonify(error=str(error), code="invalid_settings"), 400

    @blueprint.get("/api/operations")
    def operations():
        return jsonify(operations=get_log(root_provider()).list_operations())

    app.register_blueprint(blueprint)
    return blueprint
