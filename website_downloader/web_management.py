"""HTTP surface of feature 006 (planning stub). See .sdd/specs/006-gestao-web-claude/contracts/web-api.md."""
from flask import Blueprint, jsonify


def register_management(app, root_provider, enqueue):
    """Register the management routes.

    root_provider() is evaluated per request; enqueue(options, runner, metadata) is app._enqueue.
    """
    blueprint = Blueprint("management", __name__)

    @blueprint.errorhandler(NotImplementedError)
    def pending(error):
        return jsonify(error="Ainda não implementado.", code="not_implemented"), 501

    def stub(**kwargs):
        raise NotImplementedError

    for rule, methods in (
        ("/api/library/sites", ["GET"]),
        ("/api/library/sites/<item_id>", ["DELETE"]),
        ("/api/library/sites/<item_id>/origin", ["PUT"]),
        ("/api/library/sites/<item_id>/recapture", ["POST"]),
        ("/api/library/design-systems", ["GET"]),
        ("/api/library/design-systems/<ds_id>", ["DELETE"]),
        ("/api/library/design-systems/<ds_id>/claude", ["DELETE"]),
        ("/api/settings", ["GET", "PUT", "DELETE"]),
        ("/api/operations", ["GET"]),
        ("/api/claude/status", ["GET"]),
        ("/api/claude/design-systems/<ds_id>", ["POST"]),
        ("/api/claude/operations/<operation_id>", ["GET", "DELETE"]),
        ("/api/claude/operations/<operation_id>/events", ["GET"]),
        ("/library-files/<kind>/<item_id>/<path:relative>", ["GET"]),
    ):
        blueprint.add_url_rule(rule, endpoint=rule.replace("/", "_"), view_func=stub, methods=methods)
    app.register_blueprint(blueprint)
    return blueprint
