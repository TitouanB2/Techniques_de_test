"""Algorithme de triangulation Delaunay pour des points 2D."""

import math
from collections import Counter
from collections.abc import Sequence

from triangulator.binary import Point, Triangle


def _orientation(a: Point, b: Point, c: Point) -> float:
    """Retourne le double de l'aire orientée du triangle ABC."""
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def _in_circumcircle(point: Point, triangle: Triangle, points: list[Point]) -> bool:
    """Indique si un point est dans le cercle circonscrit à un triangle CCW."""
    a, b, c = (points[index] for index in triangle)
    ax, ay = a[0] - point[0], a[1] - point[1]
    bx, by = b[0] - point[0], b[1] - point[1]
    cx, cy = c[0] - point[0], c[1] - point[1]
    terms = (
        (ax * ax + ay * ay) * (bx * cy - cx * by),
        -(bx * bx + by * by) * (ax * cy - cx * ay),
        (cx * cx + cy * cy) * (ax * by - bx * ay),
    )
    determinant = sum(terms)
    # La tolérance est relative à la taille des termes pour absorber les erreurs
    # d'arrondi, sans appliquer un seuil absolu aux coordonnées normalisées.
    tolerance = 1e-14 * sum(abs(term) for term in terms)
    return determinant >= -tolerance


def _normalise_points(points: Sequence[Point]) -> list[Point]:
    """Validez les coordonnées et mettez-les à l'échelle pour stabiliser les calculs."""
    normalized = []
    for point in points:
        if len(point) != 2:
            raise ValueError("Each point must contain exactly two coordinates.")
        x, y = point
        if not math.isfinite(x) or not math.isfinite(y):
            raise ValueError("Point coordinates must be finite.")
        normalized.append((float(x), float(y)))
    if len(set(normalized)) != len(normalized):
        raise ValueError("Duplicate points cannot be triangulated.")
    if not normalized:
        return []
    # Le centrage et l'échelle ramènent l'étendue des coordonnées à environ 1,
    # ce qui limite les erreurs numériques dans les produits géométriques.
    center_x = (min(x for x, _ in normalized) + max(x for x, _ in normalized)) / 2
    center_y = (min(y for _, y in normalized) + max(y for _, y in normalized)) / 2
    scale = max(
        max(x for x, _ in normalized) - min(x for x, _ in normalized),
        max(y for _, y in normalized) - min(y for _, y in normalized),
    )
    if scale == 0:
        return [(0.0, 0.0) for _ in normalized]
    return [((x - center_x) / scale, (y - center_y) / scale) for x, y in normalized]


def triangulate(points: Sequence[Point]) -> list[Triangle]:
    """Calculez une triangulation de Delaunay et retournez les indices des sommets.

    L'algorithme de Bowyer-Watson insère les points un à un et reconstruit la
    cavité formée par les triangles dont le cercle circonscrit contient le point.
    Les ensembles de moins de trois points ne forment aucun triangle. Les points
    dupliqués et les ensembles d'au moins trois points colinéaires sont rejetés.
    """
    normalized = _normalise_points(points)
    point_count = len(normalized)
    if point_count < 3:
        return []

    first, second = normalized[:2]
    if all(
        abs(_orientation(first, second, point))
        <= 1e-14
        * (
            abs((second[0] - first[0]) * (point[1] - first[1]))
            + abs((second[1] - first[1]) * (point[0] - first[0]))
        )
        for point in normalized[2:]
    ):
        raise ValueError("Collinear points cannot form a triangulation.")

    x_span = max(x for x, _ in normalized) - min(x for x, _ in normalized)
    y_span = max(y for _, y in normalized) - min(y for _, y in normalized)
    # Ce super-triangle contient l'ensemble normalisé. Ses sommets artificiels
    # permettent de traiter uniformément les triangles proches de l'enveloppe.
    super_scale = max(1e20, 2.0 / min(x_span, y_span))
    working_points = normalized + [
        (-super_scale, -super_scale),
        (super_scale, -super_scale),
        (0.0, super_scale),
    ]
    super_indices = (point_count, point_count + 1, point_count + 2)
    triangles: list[Triangle] = [super_indices]

    insertion_order = sorted(
        range(point_count),
        key=lambda index: (normalized[index][0], normalized[index][1]),
    )
    for point_index in insertion_order:
        point = working_points[point_index]
        bad_triangles = [
            triangle
            for triangle in triangles
            if _in_circumcircle(point, triangle, working_points)
        ]
        # Une arête partagée par deux triangles supprimés est à l'intérieur de
        # la cavité; celles apparaissant une seule fois en forment le contour.
        edge_counts: Counter[tuple[int, int]] = Counter()
        for triangle in bad_triangles:
            for edge in (
                (triangle[0], triangle[1]),
                (triangle[1], triangle[2]),
                (triangle[2], triangle[0]),
            ):
                edge_counts[tuple(sorted(edge))] += 1
        triangles = [
            triangle for triangle in triangles if triangle not in bad_triangles
        ]

        # Relie le point inséré à chaque arête du contour, en gardant les
        # sommets dans le sens antihoraire attendu par le test du cercle.
        for edge, count in edge_counts.items():
            if count != 1:
                continue
            candidate = (edge[0], edge[1], point_index)
            area = _orientation(*(working_points[index] for index in candidate))
            if area != 0.0:
                oriented = (
                    candidate if area > 0 else (edge[1], edge[0], point_index)
                )
                triangles.append(oriented)

    # Les triangles contenant un sommet du super-triangle ne font pas partie
    # de la triangulation des points fournis.
    return [
        triangle
        for triangle in triangles
        if all(index < point_count for index in triangle)
    ]
