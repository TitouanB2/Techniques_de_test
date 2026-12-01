"""Tests du format binaire des PointSet et Triangles."""

import pytest


def test_point_set_round_trip():
    """Encode puis décode un ensemble de points."""
    from triangulator.binary import decode_point_set, encode_point_set

    points = [(1.25, -2.5), (0.0, 3.75)]
    encoded = encode_point_set(points)
    # Vérifie la taille : 4 octets pour le nombre de points, puis 8 par point.
    assert len(encoded) == 4 + 8 * len(points)
    # Vérifie que le décodage restitue exactement les points d'origine.
    assert decode_point_set(encoded) == points


def test_encode_point_set_matches_reference_bytes():
    """Compare l'encodage d'un PointSet à des octets de référence."""
    from triangulator.binary import encode_point_set

    points = [(1.0, -2.5)]
    # Structure attendue :
    # - 1 triangle (unsigned long, 4 octets) : \x01\x00\x00\x00 -> 01000000
    # - X = 1.0 (float, 4 octets)            : \x00\x00\x80\x3f -> 0000803f
    # - Y = -2.5 (float, 4 octets)           : \x00\x00\x20\xc0 -> 000020c0
    expected_bytes = bytes.fromhex("010000000000803f000020c0")

    assert encode_point_set(points) == expected_bytes


def test_decode_point_set_matches_reference_bytes():
    """Vérifie le décodage d'un PointSet à partir d'octets de référence."""
    from triangulator.binary import decode_point_set

    reference_bytes = bytes.fromhex("010000000000803f000020c0")
    expected_points = [(1.0, -2.5)]

    assert decode_point_set(reference_bytes) == expected_points


def test_empty_point_set_round_trip():
    """Accepte la représentation d'un ensemble vide."""
    from triangulator.binary import decode_point_set, encode_point_set

    assert decode_point_set(encode_point_set([])) == []


def test_point_set_rejects_truncated_payload():
    """Rejette les données dont la taille contredit le nombre de points."""
    from triangulator.binary import decode_point_set

    # Le nombre de points annoncé ne correspond pas à la taille du contenu.
    with pytest.raises(ValueError):
        decode_point_set(b"\x01\x00\x00\x00" + b"\x00" * 7)


def test_triangles_round_trip():
    """Encode puis décode les sommets et les indices des triangles."""
    from triangulator.binary import decode_triangles, encode_triangles

    points = [(0.0, 0.0), (1.0, 0.0), (0.0, 1.0)]
    triangles = [(0, 1, 2)]

    encoded = encode_triangles(points, triangles)

    # Vérifie que la taille de l'encodage correspond à la structure attendue :
    #   4 octets pour le nombre de points
    #   8 octets par point
    #   4 octets pour le nombre de triangles
    #   12 octets par triangle
    assert len(encoded) == 4 + 8 * len(points) + 4 + 12 * len(triangles)
    # Vérifie que le décodage restitue exactement les points et triangles d'origine.
    assert decode_triangles(encoded) == (points, triangles)


def test_encode_triangles_matches_reference_bytes():
    """Compare l'encodage des triangles à des octets de référence."""
    from triangulator.binary import encode_triangles

    points = [(0.0, 0.0), (1.0, 0.0), (0.0, 1.0)]
    triangles = [(0, 1, 2)]

    # Construction méthodique de la référence (Little-Endian) :
    expected_bytes = bytes.fromhex(
        "03000000"  # Part 1: nombre de points
        "0000000000000000"  # Point 0 : X=0.0 (00000000), Y=0.0 (00000000)
        "0000803f00000000"  # Point 1 : X=1.0 (0000803f), Y=0.0 (00000000)
        "000000000000803f"  # Point 2 : X=0.0 (00000000), Y=1.0 (0000803f)
        "01000000"  # Part 2: nombre de triangles
        "000000000100000002000000"  # Triangle 0 : indices (0, 1, 2)
    )

    assert encode_triangles(points, triangles) == expected_bytes


def test_decode_triangles_matches_reference_bytes():
    """Vérifie le décodage d'octets sans utiliser l'encodeur testé."""
    from triangulator.binary import decode_triangles

    reference_bytes = bytes.fromhex(
        "03000000"
        "0000000000000000"
        "0000803f00000000"
        "000000000000803f"
        "01000000"
        "000000000100000002000000"
    )

    assert decode_triangles(reference_bytes) == (
        [(0.0, 0.0), (1.0, 0.0), (0.0, 1.0)],
        [(0, 1, 2)],
    )


def test_triangles_reject_invalid_vertex_index():
    """Refuse un triangle qui référence un sommet inexistant."""
    from triangulator.binary import validate_triangles

    with pytest.raises(ValueError):
        validate_triangles([(0.0, 0.0), (1.0, 0.0)], [(0, 1, 2)])

"""Parametrage de tests pour les fonctions d'encodage et de décodage du format binaire des PointSet et Triangles.
    Avec les jeux de données suivants, on vérifie que les fonctions lèvent bien une exception ValueError pour des entrées invalides."""
@pytest.mark.parametrize(
    "points",
    [
        [(1.0,)],
        [(float("nan"), 0.0)],
    ],
)
def test_encode_point_set_rejects_invalid_coordinates(points):
    """Vérifie que l'encodage refuse les coordonnées invalides."""
    from triangulator.binary import encode_point_set

    with pytest.raises(ValueError):
        encode_point_set(points)


@pytest.mark.parametrize("triangles", [[(0, 1)], [(0, 0, 1)], [(0, 1, 3)]])
def test_encode_triangles_rejects_invalid_indices(triangles):
    """Vérifie que l'encodage refuse les indices de triangle invalides. les indices valides sont des entiers positifs."""
    from triangulator.binary import encode_triangles

    points = [(0.0, 0.0), (1.0, 0.0), (0.0, 1.0)]

    with pytest.raises(ValueError):
        encode_triangles(points, triangles)


def test_decode_triangles_rejects_truncated_payload():
    """Vérifie que le décodage refuse les données tronquées. Les données tronquées sont celles dont la taille ne correspond pas au nombre de points ou de triangles annoncés."""
    from triangulator.binary import decode_triangles, encode_triangles

    payload = encode_triangles(
        [(0.0, 0.0), (1.0, 0.0), (0.0, 1.0)],
        [(0, 1, 2)],
    )

    with pytest.raises(ValueError):
        decode_triangles(payload[:-1])


@pytest.mark.parametrize("data", [b"", b"\x00\x00\x00\x00"])
def test_decode_triangles_rejects_missing_headers(data):
    """Vérifie que le décodage refuse les données sans en-têtes. Les en-têtes sont les 4 premiers octets qui indiquent le nombre de points et de triangles."""
    from triangulator.binary import decode_triangles

    with pytest.raises(ValueError):
        decode_triangles(data)


def test_encode_point_set_rejects_coordinates_outside_float32_range():
    """Refuse une coordonnée qui ne tient pas dans un float32."""
    from triangulator.binary import encode_point_set

    with pytest.raises(ValueError):
        encode_point_set([(1e100, 0.0)])


def test_encode_triangles_rejects_boolean_indices():
    """Vérifie que l'encodage refuse les indices de triangle qui ne sont pas des entiers. Les indices doivent être des entiers positifs."""
    from triangulator.binary import encode_triangles

    points = [(0.0, 0.0), (1.0, 0.0), (0.0, 1.0)]

    with pytest.raises(ValueError):
        encode_triangles(points, [(True, 1, 2)])


