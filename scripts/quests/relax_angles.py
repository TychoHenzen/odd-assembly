"""Quest edge angle measurements."""
from math import atan2, degrees
from statistics import median

from geometry import EPSILON


def angle_type(first, second):
    dx = abs(first["x"] - second["x"])
    dy = abs(first["y"] - second["y"])
    if min(dx, dy) < EPSILON:
        return "axis_aligned"
    if abs(dx - dy) < EPSILON:
        return "diagonal_45_degree"
    return "arbitrary"


def edge_angle_counts(edges):
    counts = {"axis_aligned": 0, "diagonal_45_degree": 0, "arbitrary": 0}
    for first, second, _ in edges:
        counts[angle_type(first, second)] += 1
    return counts


def angular_deviation(first, second):
    angle = degrees(atan2(abs(second["y"] - first["y"]), abs(second["x"] - first["x"])))
    nearest = round(angle / 45) * 45
    return abs(angle - nearest)


def angle_metrics(edges):
    counts = edge_angle_counts(edges)
    deviations = [angular_deviation(first, second) for first, second, _ in edges]
    return {
        "edge_angle_counts": counts,
        "edge_angle_shares": {angle: count / max(1, len(edges)) for angle, count in counts.items()},
        "within_10_degree_share": sum(deviation <= 10 for deviation in deviations) / max(1, len(edges)),
        "median_angular_deviation_degrees": median(deviations or [0]),
    }
