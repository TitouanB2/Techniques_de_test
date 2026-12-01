"""Tests unitaires de l'algorithme de triangulation."""

import pytest


def _convex_hull_size(points):
    """Return the number of vertices in a strict convex hull."""
    ordered = sorted(points)

    def cross(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    lower = []
    for point in ordered:
        while len(lower) > 1 and cross(lower[-2], lower[-1], point) <= 0:
            lower.pop()
        lower.append(point)

    upper = []
    for point in reversed(ordered):
        while len(upper) > 1 and cross(upper[-2], upper[-1], point) <= 0:
            upper.pop()
        upper.append(point)

    return len(lower[:-1] + upper[:-1])


def test_triangulates_three_non_collinear_points():
    """Le cas doit produire un triangle."""
    from triangulator.triangulation import triangulate

    result = triangulate([(0.0, 0.0), (1.0, 0.0), (0.0, 1.0)])

    # Vérifie que le résultat contient exactement un triangle.
    assert len(result) == 1

    # Les trois sommets du triangle doivent référencer les trois points fournis.
    assert set(result[0]) == {0, 1, 2}


def test_rejects_three_collinear_points():
    """Rejette trois points alignés, qui ne peuvent pas former un triangle."""
    from triangulator.triangulation import triangulate

    points = [(0.0, 0.0), (1.0, 1.0), (2.0, 2.0)]

    with pytest.raises(ValueError):
        triangulate(points)


def test_triangulates_square_without_gaps_or_overlaps():
    """Découpe le carré en deux triangles partageant une diagonale."""
    from triangulator.triangulation import triangulate

    points = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
    triangles = triangulate(points)
    normalized_triangles = tuple(
        sorted(tuple(sorted(triangle)) for triangle in triangles)
    )

    # Les deux diagonales sont valides ; l'ordre des triangles et de leurs
    # sommets ne doit donc pas influencer la comparaison.
    assert normalized_triangles in {
        ((0, 1, 2), (0, 2, 3)),
        ((0, 1, 3), (1, 2, 3)),
    }


def test_triangulation_indices_are_valid_and_distinct():
    """Chaque triangle référence trois sommets distincts de l'entrée."""
    from triangulator.triangulation import triangulate

    points = [(0.0, 0.0), (2.0, 0.0), (2.0, 2.0), (0.0, 2.0), (1.0, 1.0)]
    triangles = triangulate(points)

    # la liste des triangles triangulés n'est pas vide
    assert triangles

    for triangle in triangles:
        # Chaque triangle a trois indices (sommets)
        assert len(triangle) == 3
        # chaques indices sont distincts
        assert len(set(triangle)) == 3
        # Les indices existent dans la liste des points fournis
        assert all(0 <= index < len(points) for index in triangle)


# Aucun triangle ne peut être formé avec zéro, un ou deux points.
@pytest.mark.parametrize("points", [[], [(0.0, 0.0)], [(0.0, 0.0), (1.0, 1.0)]])
def test_insufficient_points_produce_no_triangles(points):
    """Zéro, un ou deux points ne suffisent pas à former un triangle."""
    from triangulator.triangulation import triangulate

    assert triangulate(points) == []


@pytest.mark.parametrize(
    "points",
    [
        [(0.0,)],
        [(0.0, 0.0), (0.0, 0.0), (1.0, 1.0)],
        [(0.0, 0.0), (1.0, 0.0), (float("inf"), 1.0)],
    ],
)
def test_rejects_duplicate_or_non_finite_points(points):
    """Vérifire que l'algorithme rejette les points dupliqués ou non finis (NaN, infini)."""
    from triangulator.triangulation import triangulate

    with pytest.raises(ValueError):
        triangulate(points)


def test_random_point_sets_have_planar_triangle_count_and_use_every_point():
    """Vérifie que l'algorithme produit le bon nombre de triangles et utilise tous les points pour des ensembles aléatoires."""
    import random

    from triangulator.triangulation import triangulate

    generator = random.Random(2026)
    for point_count in range(3, 20):
        for _ in range(5):
            points = [
                (generator.random(), generator.random())
                for _ in range(point_count)
            ]
            triangles = triangulate(points)

            assert len(triangles) == 2 * point_count - 2 - _convex_hull_size(points)
            assert {index for triangle in triangles for index in triangle} == set(
                range(point_count)
            )


def test_triangulates_a_very_thin_point_set():
    """Vérifie que l'algorithme peut trianguler un ensemble de points, où les coordonnées y sont très proches les unes des autres."""
    from triangulator.triangulation import triangulate

    points = [(0.0, 0.0), (1.0, 0.0), (2.0, 1e-40), (0.0, 1e-40)]

    triangles = triangulate(points)

    assert len(triangles) == 2
    assert {index for triangle in triangles for index in triangle} == set(range(4))
