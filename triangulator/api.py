"""Application Flask exposant l'API du service Triangulator."""

import os
from uuid import UUID

from flask import Flask, Response, current_app, jsonify

from triangulator.binary import encode_triangles
from triangulator.point_set_client import (
    PointSetManagerUnavailable,
    PointSetNotFound,
    fetch_point_set,
)
from triangulator.triangulation import triangulate


def create_app(point_set_manager_url: str | None = None) -> Flask:
    """Construit l'application Flask du service Triangulator."""
    app = Flask(__name__)
    app.config["POINT_SET_MANAGER_URL"] = point_set_manager_url or os.environ.get(
        "POINT_SET_MANAGER_URL", "http://localhost:5000"
    )

    @app.get("/triangulation/<point_set_id>")
    def get_triangulation(point_set_id: str) -> Response | tuple[Response, int]:
        """Récupère un PointSet puis retourne sa triangulation binaire."""
        try:
            UUID(point_set_id)
        except ValueError:
            return _error(
                "INVALID_POINT_SET_ID", "pointSetId must be a valid UUID.", 400
            )

        try:
            points = fetch_point_set(
                point_set_id, current_app.config["POINT_SET_MANAGER_URL"]
            )
        except PointSetNotFound:
            return _error("NOT_FOUND", "The requested PointSet was not found.", 404)
        except PointSetManagerUnavailable:
            return _error(
                "POINT_SET_MANAGER_UNAVAILABLE",
                "The PointSetManager is unavailable.",
                503,
            )

        try:
            triangles = triangulate(points)
            return Response(
                encode_triangles(points, triangles),
                mimetype="application/octet-stream",
            )
        except (ValueError, RuntimeError):
            current_app.logger.exception("Triangulation failed.")
            return _error(
                "TRIANGULATION_FAILED",
                "Triangulation could not be computed.",
                500,
            )

    return app


def _error(code: str, message: str, status: int) -> tuple[Response, int]:
    """Construit une réponse d'erreur conforme au schéma OpenAPI."""
    return jsonify({"code": code, "message": message}), status
