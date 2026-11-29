import math
from typing import Mapping, Optional


def _coord(point: Mapping[str, float], key: str, default: float = 0.0) -> float:
    return float(point.get(key, default))


def is_visible(point: Optional[Mapping[str, float]], min_visibility: float = 0.5) -> bool:
    """Return True if landmark exists and meets the visibility threshold."""
    if not point:
        return False
    return _coord(point, "visibility", 1.0) >= min_visibility


def calculate_angle_2d(
    a: Mapping[str, float],
    b: Mapping[str, float],
    c: Mapping[str, float],
) -> int:
    """Calculate the interior 2D angle (0-180 degrees) at vertex b.

    Inputs:
        a, b, c: Landmark dicts containing normalized x and y coordinates (b is the joint vertex).
    Output:
        Rounded integer interior angle in [0, 180].
    """
    radians = math.atan2(_coord(c, "y") - _coord(b, "y"), _coord(c, "x") - _coord(b, "x")) - math.atan2(
        _coord(a, "y") - _coord(b, "y"), _coord(a, "x") - _coord(b, "x")
    )
    angle = abs(math.degrees(radians))
    if angle > 180.0:
        angle = 360.0 - angle
    return round(angle)


def calculate_angle_3d(
    a: Mapping[str, float],
    b: Mapping[str, float],
    c: Mapping[str, float],
) -> int:
    """Calculate the interior 3D angle (0-180 degrees) at vertex b using vector dot product.

    Inputs:
        a, b, c: 3D landmark dicts containing x, y, and z coordinates.
    Logic:
        Computes vectors BA and BC, clamps cosine similarity to [-1, 1], and returns acos in degrees.
    Output:
        Rounded integer interior angle in [0, 180] (returns 0 if a vector is degenerate).
    """
    bax = _coord(a, "x") - _coord(b, "x")
    bay = _coord(a, "y") - _coord(b, "y")
    baz = _coord(a, "z") - _coord(b, "z")

    bcx = _coord(c, "x") - _coord(b, "x")
    bcy = _coord(c, "y") - _coord(b, "y")
    bcz = _coord(c, "z") - _coord(b, "z")

    mag_ba = math.sqrt(bax * bax + bay * bay + baz * baz)
    mag_bc = math.sqrt(bcx * bcx + bcy * bcy + bcz * bcz)
    if mag_ba < 1e-6 or mag_bc < 1e-6:
        return 0

    cosine = (bax * bcx + bay * bcy + baz * bcz) / (mag_ba * mag_bc)
    cosine = max(-1.0, min(1.0, cosine))
    return round(math.degrees(math.acos(cosine)))
