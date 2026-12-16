"""Conversation map drawn as SVG from measured signals."""
import base64
import math


def _uri(svg):
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode("utf-8")).decode()


def signal_map_uri(signals):
    """Wave through the measured signal values (0 to 1). Nothing is invented."""
    width, height = 640, 170
    margin = 30
    step = (width - 2 * margin) / len(signals)
    points = [(margin + step * i + step / 2, 138 - 92 * s["value"]) for i, s in enumerate(signals)]
    line = f"M0 {points[0][1]:.0f}"
    previous = (0, points[0][1])
    for x, y in points + [(width, points[-1][1])]:
        mid = (previous[0] + x) / 2
        line += f" C{mid:.0f} {previous[1]:.0f} {mid:.0f} {y:.0f} {x:.0f} {y:.0f}"
        previous = (x, y)
    waves = "".join(
        f'<path d="{line}" transform="translate(0 {shift})" fill="none" stroke="#d77fd0" stroke-width="{w}" opacity="{o}"/>'
        for shift, w, o in ((16, 1.5, .25), (8, 2, .45), (0, 3, 1))
    )
    labels = "".join(
        f'<circle cx="{x:.0f}" cy="{y:.0f}" r="6" fill="#ffd9e6"/>'
        f'<text x="{x:.0f}" y="{y - 14:.0f}" text-anchor="middle" font-family="Segoe UI,Arial" font-size="15" fill="#f3e8da">'
        f'{s["label"]} {math.floor(s["value"] * 100)}%</text>'
        for (x, y), s in zip(points, signals)
    )
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}">'
           f'<rect width="{width}" height="{height}" rx="14" fill="#231a1d"/>{waves}{labels}</svg>')
    return _uri(svg)
