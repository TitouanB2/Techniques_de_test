"""Client HTTP minimal pour récupérer un PointSet auprès du gestionnaire."""

import urllib.request
from urllib.error import HTTPError, URLError
from urllib.request import Request

from triangulator.binary import decode_point_set


class PointSetNotFound(Exception):
    """Le gestionnaire ne connaît pas l'identifiant de PointSet demandé."""


class PointSetManagerUnavailable(Exception):
    """Le gestionnaire est inaccessible ou renvoie des données invalides."""


def fetch_point_set(
    point_set_id: str,
    base_url: str = "http://localhost:5000",
) -> list[tuple[float, float]]:
    """Récupère puis décode le PointSet associé à un UUID."""
    url = f"{base_url.rstrip('/')}/pointset/{point_set_id}"
    try:
        with urllib.request.urlopen(Request(url), timeout=5) as response:
            return decode_point_set(response.read())
    except HTTPError as error:
        if error.code == 404:
            raise PointSetNotFound(point_set_id) from error
        raise PointSetManagerUnavailable(
            f"PointSetManager returned HTTP {error.code}."
        ) from error
    except (OSError, TimeoutError, URLError, ValueError) as error:
        raise PointSetManagerUnavailable(
            "Could not retrieve a valid PointSet."
        ) from error
