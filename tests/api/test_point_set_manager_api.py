"""Tests API du PointSetManager prévus par le plan de tests."""

from uuid import UUID


def test_create_point_set_returns_valid_point_set_id():
    """Vérifie qu'un PointSet valide reçoit un identifiant UUID."""
    from point_set_manager.api import create_app

    response = (
        create_app()
        .test_client()
        .post(
            "/pointset",
            data=bytes.fromhex(
                "0300000000000000000000000000803f00000000000000000000803f"
            ),
            content_type="application/octet-stream",
        )
    )

    assert response.status_code == 201
    UUID(response.json["pointSetId"])


def test_create_point_set_rejects_malformed_binary_data():
    """Vérifie que l'API refuse les données binaires mal formées."""
    from point_set_manager.api import create_app

    response = create_app().test_client().post(
        "/pointset",
        data=b"\x01\x00",
        content_type="application/octet-stream",
    )

    assert response.status_code == 400
    assert response.json["code"] == "INVALID_POINT_SET"


def test_created_point_set_can_be_retrieved():
    """Vérifie qu'un PointSet créé peut être récupéré sans modification."""
    from point_set_manager.api import create_app

    app = create_app()
    client = app.test_client()
    payload = bytes.fromhex("010000000000803f000020c0")

    created = client.post(
        "/pointset",
        data=payload,
        content_type="application/octet-stream",
    )
    retrieved = client.get(f"/pointset/{created.json['pointSetId']}")

    assert retrieved.status_code == 200
    assert retrieved.mimetype == "application/octet-stream"
    assert retrieved.data == payload


def test_get_point_set_rejects_invalid_id_and_reports_missing_id():
    """Vérifie la réponse api pour les uuid invalides et les uuid valides mais non trouvés."""
    from point_set_manager.api import create_app

    client = create_app().test_client()

    invalid_id = client.get("/pointset/not-a-uuid")
    missing_id = client.get("/pointset/123e4567-e89b-12d3-a456-426614174000")

    assert invalid_id.status_code == 400
    assert invalid_id.json["code"] == "INVALID_POINT_SET_ID"
    assert missing_id.status_code == 404
    assert missing_id.json["code"] == "NOT_FOUND"
