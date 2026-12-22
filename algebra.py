"""Vector formulas and calculation steps, independent of the user interface."""

import math
from dataclasses import dataclass
import numpy as np

OPS = (
    "Vector addition",
    "Vector subtraction",
    "Scalar multiplication",
    "Dot product",
    "Cross product",
    "Vector magnitude",
    "Angle between vectors",
    "Projection of A onto B",
)
SIGNS = ("A + B", "A − B", "k × A", "A · B", "A × B", "‖A‖", "∠(A, B)", "proj B (A)")


def num(x):
    if x == 0:
        return "0"
    return f"{x:.5g}"


def vec(v):
    return "(" + ", ".join(map(num, v)) + ")"


def norm(v):
    return float(np.linalg.norm(v))


def squared(v):
    return " + ".join(f"({num(x)})²" for x in v)


def products(a, b):
    return " + ".join(f"({num(x)} × {num(y)})" for x, y in zip(a, b))


@dataclass
class Result:
    value: object
    steps: list
    note: str

    @property
    def is_vector(self):
        return isinstance(self.value, np.ndarray)


def solve(i, a, b, k=2.0):
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    ab = float(a @ b)
    la, lb = norm(a), norm(b)
    if i in (0, 1):
        s = "+" if i == 0 else "−"
        r = a + b if i == 0 else a - b
        work = ", ".join(f"{num(x)} {s} ({num(y)})" for x, y in zip(a, b))
        return Result(
            r,
            [f"{vec(a)} {s} {vec(b)}", f"({work})", vec(r)],
            "Add the corresponding components of A and B. The dashed lines complete the parallelogram. Its diagonal from the origin is the sum."
            if i == 0
            else "Subtract each component of B from the corresponding component of A. The result points from the tip of B to the tip of A.",
        )
    if i == 2:
        r = k * a
        return Result(
            r,
            [
                f"{num(k)} × {vec(a)}",
                "(" + ", ".join(f"{num(k)} × ({num(v)})" for v in a) + ")",
                vec(r),
            ],
            "Multiply each component of A by k. A negative scalar reverses the direction. A scalar of zero gives the zero vector.",
        )
    if i == 3:
        return Result(
            ab,
            [products(a, b), num(ab)],
            "Multiply the corresponding components and add the products to get a scalar. Two nonzero vectors are perpendicular if their dot product is zero.",
        )
    if i == 4:
        if len(a) != 3:
            raise ValueError("The cross product requires three components per vector.")
        r = np.cross(a, b)
        lines = [
            f"{'xyz'[j]} = ({num(a[u])} × {num(b[v])}) − ({num(a[v])} × {num(b[u])}) = {num(r[j])}"
            for j, (u, v) in enumerate(((1, 2), (2, 0), (0, 1)))
        ]
        return Result(
            r,
            lines + [vec(r)],
            "Use the right-hand rule to find the direction. A nonzero cross product is perpendicular to both A and B. Its magnitude equals the area of the parallelogram they span.",
        )
    if i == 5:
        return Result(
            la,
            [f"√({squared(a)})", f"√({num(a @ a)})", num(la)],
            "The magnitude is the distance from the origin to the tip of the arrow. Square each component, add the squares, and take the square root.",
        )
    if i == 6:
        if not la or not lb:
            return Result(
                None,
                [],
                "The angle is undefined when either vector is zero. Enter at least one nonzero component for each vector.",
            )
        # atan2(sin, cos) remains accurate for nearly parallel vectors.
        sina = norm(np.cross(a, b)) if len(a) == 3 else abs(a[0] * b[1] - a[1] * b[0])
        angle = math.degrees(math.atan2(sina, ab))
        return Result(
            angle,
            [
                f"A · B = {products(a, b)} = {num(ab)}",
                f"‖A‖ = {num(la)}   and   ‖B‖ = {num(lb)}",
                f"θ = arccos({num(ab)} / ({num(la)} × {num(lb)}))",
                num(angle) + "°",
            ],
            "The smaller angle between A and B ranges from 0° to 180°.",
        )
    if i == 7:
        if not lb:
            return Result(
                None,
                [],
                "Projection onto the zero vector is undefined. Enter a nonzero value for at least one component of B.",
            )
        r = (ab / (b @ b)) * b
        return Result(
            r,
            [
                f"A · B = {products(a, b)} = {num(ab)}",
                f"B · B = {squared(b)} = {num(b @ b)}",
                f"({num(ab)} / {num(b @ b)}) × {vec(b)}",
                vec(r),
            ],
            "The projection is the component of A parallel to B. Subtracting it from A leaves a vector perpendicular to B.",
        )
    raise ValueError("Unknown vector operation.")
