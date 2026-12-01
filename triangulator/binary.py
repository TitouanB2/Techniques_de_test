"""Encodage et décodage des formats binaires PointSet et Triangles."""

import math
import struct
from collections.abc import Sequence

Point = tuple[float, float]
Triangle = tuple[int, int, int]
_UINT32_MAX = (1 << 32) - 1


def _validated_points(points: Sequence[Point]) -> list[Point]:
    """Validez les points 2D et normalisez leurs coordonnées en nombres flottants."""
    normalized = []
    for point in points:
        if len(point) != 2:
            raise ValueError("Each point must contain exactly two coordinates.")
        x, y = point
        if not math.isfinite(x) or not math.isfinite(y):
            raise ValueError("Point coordinates must be finite.")
        normalized.append((float(x), float(y)))
    if len(normalized) > _UINT32_MAX:
        raise ValueError("Too many points for the binary format.")
    return normalized


def validate_triangles(points: Sequence[Point], triangles: Sequence[Triangle]) -> None:
    """Vérifie que chaque triangle référence trois sommets distincts existants."""
    point_count = len(points)
    if len(triangles) > _UINT32_MAX:
        raise ValueError("Too many triangles for the binary format.")
    for triangle in triangles:
        if len(triangle) != 3:
            raise ValueError("Each triangle must contain exactly three indices.")
        if any(
            isinstance(index, bool)
            or not isinstance(index, int)
            or index < 0
            or index >= point_count
            for index in triangle
        ):
            raise ValueError("Triangle indices must reference existing vertices.")
        if len(set(triangle)) != 3:
            raise ValueError("Triangle vertices must be distinct.")


def encode_point_set(points: Sequence[Point]) -> bytes:
    """Encode un PointSet : compteur uint32 puis coordonnées float32 little-endian."""
    normalized = _validated_points(points)
    result = bytearray(struct.pack("<I", len(normalized)))
    for x, y in normalized:
        try:
            result.extend(struct.pack("<ff", x, y))
        except (OverflowError, struct.error) as error:
            raise ValueError("Point coordinates must fit in a 32-bit float.") from error
    return bytes(result)


def decode_point_set(data: bytes | bytearray | memoryview) -> list[Point]:
    """Décode un PointSet après vérification de son header et de sa taille exacte."""
    view = memoryview(data)
    if len(view) < 4:
        raise ValueError("PointSet data is shorter than its header.")
    point_count = struct.unpack_from("<I", view)[0]
    expected_size = 4 + point_count * 8
    if len(view) != expected_size:
        raise ValueError("PointSet data length does not match its point count.")
    points = [
        struct.unpack_from("<ff", view, 4 + index * 8)
        for index in range(point_count)
    ]
    return _validated_points(points)


def encode_triangles(
    points: Sequence[Point], triangles: Sequence[Triangle]
) -> bytes:
    """Encode les points, puis le compteur uint32 et les indices des triangles."""
    normalized_points = _validated_points(points)
    validate_triangles(normalized_points, triangles)
    result = bytearray(encode_point_set(normalized_points))
    result.extend(struct.pack("<I", len(triangles)))
    for triangle in triangles:
        result.extend(struct.pack("<III", *triangle))
    return bytes(result)


def decode_triangles(
    data: bytes | bytearray | memoryview,
) -> tuple[list[Point], list[Triangle]]:
    """Permet de décoder un ensemble de points et de triangles après vérification de la taille et des indices."""
    view = memoryview(data)
    if len(view) < 4:
        raise ValueError("Triangles data is shorter than its vertex count.")
    point_count = struct.unpack_from("<I", view)[0]
    triangle_count_offset = 4 + point_count * 8
    if len(view) < triangle_count_offset + 4:
        raise ValueError("Triangles data is missing its triangle count.")
    points = decode_point_set(view[:triangle_count_offset])
    triangle_count = struct.unpack_from("<I", view, triangle_count_offset)[0]
    expected_size = triangle_count_offset + 4 + triangle_count * 12
    if len(view) != expected_size:
        raise ValueError("Triangles data length does not match its triangle count.")
    triangles = [
        struct.unpack_from("<III", view, triangle_count_offset + 4 + index * 12)
        for index in range(triangle_count)
    ]
    validate_triangles(points, triangles)
    return points, triangles
