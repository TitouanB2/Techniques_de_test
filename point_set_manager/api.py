"""API Flask du PointSetManager avec stockage en mémoire."""

from uuid import UUID, uuid4

from flask import Flask, Response, jsonify, request

from triangulator.binary import decode_point_set


def create_app() -> Flask:
    """Construit l'application Flask du PointSetManager."""
    app = Flask(__name__)
    point_sets: dict[str, bytes] = {}

    @app.post("/pointset")
    def create_point_set() -> tuple[Response, int]:
        """Validate and store a binary PointSet."""
        try:
            decode_point_set(request.get_data())
        except ValueError:
            return _error(
                "INVALID_POINT_SET",
                "The PointSet binary data is invalid.",
                400,
            )
        point_set_id = str(uuid4())
        point_sets[point_set_id] = request.get_data()
        return jsonify({"pointSetId": point_set_id}), 201

    @app.get("/pointset/<point_set_id>")
    def get_point_set(point_set_id: str) -> Response | tuple[Response, int]:
        """Retourne les octets d'un PointSet existant."""
        try:
            point_set_id = str(UUID(point_set_id))
        except ValueError:
            return _error(
                "INVALID_POINT_SET_ID",
                "pointSetId must be a valid UUID.",
                400,
            )
        payload = point_sets.get(point_set_id)
        if payload is None:
            return _error("NOT_FOUND", "The requested PointSet was not found.", 404)
        return Response(payload, mimetype="application/octet-stream")

    return app


def _error(code: str, message: str, status: int) -> tuple[Response, int]:
    """Construit une réponse d'erreur conforme au schéma OpenAPI."""
    return jsonify({"code": code, "message": message}), status
