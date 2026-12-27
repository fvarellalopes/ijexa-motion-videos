import json
from pathlib import Path

from vork import write_scene


ROOT = Path(__file__).resolve().parent
FONT_BOLD = "assets/DejaVuSans-Bold.ttf"
FONT_REGULAR = "assets/DejaVuSans.ttf"
W, H = 540, 960


def circle_path(radius: float) -> str:
    return (
        f"M 0 {-radius} a {radius} {radius} 0 1 0 0 {2 * radius}"
        f" a {radius} {radius} 0 1 0 0 {-2 * radius} Z"
    )


def track(path, keys, interpolation="LINEAR"):
    return {"path": path, "keys": keys, "interpolation": interpolation}


def scene():
    nodes = [
        {
            "name": "background",
            "type": "path",
            "d": f"M0 0H{W}V{H}H0Z",
            "fill": "radial-gradient(circle at 50% 34%, #6a284e 0%, #261321 42%, #100a12 100%)",
        },
        {
            "name": "top-kicker",
            "type": "text",
            "font": FONT_BOLD,
            "font-size": 22,
            "letter-spacing": 4,
            "content": "CONTAS DE IJEXÁ",
            "fill": "#F2C978",
            "text-align": "center",
            "width": 500,
            "translation": [20, 38, 0],
        },
        {
            "name": "headline",
            "type": "text",
            "font": FONT_BOLD,
            "font-size": 42,
            "line-height": 1.05,
            "content": "SUA MARIA\nPRECISA DE UMA GUIA?",
            "white-space": "pre-line",
            "fill": "#FFF4DC",
            "text-align": "center",
            "width": 500,
            "translation": [20, 82, 0],
        },
        {
            "name": "photo-shadow",
            "type": "path",
            "d": "M70 234H470V734H70Z",
            "fill": "#000000",
            "opacity": 0.38,
            "filter": "blur(18px)",
            "translation": [0, 12, 0],
        },
        {
            "name": "photo-frame",
            "type": "path",
            "d": "M56 216H484V748H56Z",
            "fill": "#E9BB6B",
        },
        {
            "name": "photo",
            "type": "path",
            "d": "M70 230H470V734H70Z",
            "fill": {"image": "maria", "fit": "cover"},
        },
        {
            "name": "customize-caption",
            "type": "text",
            "font": FONT_REGULAR,
            "font-size": 25,
            "content": "cores  •  miçangas  •  pingentes",
            "fill": "#FFF4DC",
            "text-align": "center",
            "width": 500,
            "translation": [20, 804, 0],
        },
        {
            "name": "cta",
            "type": "text",
            "font": FONT_BOLD,
            "font-size": 30,
            "content": "PERSONALIZE SUA GUIA",
            "fill": "#F2C978",
            "text-align": "center",
            "width": 500,
            "translation": [20, 860, 0],
        },
        {
            "name": "url",
            "type": "text",
            "font": FONT_REGULAR,
            "font-size": 18,
            "content": "personalizar.contasdeijexa.com.br",
            "fill": "#FFF4DC",
            "text-align": "center",
            "width": 500,
            "translation": [20, 910, 0],
        },
    ]

    bead_specs = [
        ("bead-red-1", 32, 268, "#B52B3A", 0.15),
        ("bead-gold-1", 32, 330, "#F2C978", 0.28),
        ("bead-cream-1", 32, 392, "#FFF0D0", 0.41),
        ("bead-wine-1", 32, 454, "#6B1E3A", 0.54),
        ("bead-red-2", 508, 268, "#B52B3A", 0.22),
        ("bead-gold-2", 508, 330, "#F2C978", 0.35),
        ("bead-cream-2", 508, 392, "#FFF0D0", 0.48),
        ("bead-wine-2", 508, 454, "#6B1E3A", 0.61),
    ]
    for name, x, y, color, start in bead_specs:
        nodes.append(
            {
                "name": name,
                "type": "path",
                "d": circle_path(19),
                "fill": color,
                "stroke": "#FFF4DC",
                "stroke-width": 2,
                "translation": [x, y + 24, 0],
            }
        )

    nodes.extend(
        [
            {
                "name": "pendant",
                "type": "path",
                "d": "M270 548 L306 584 L270 620 L234 584 Z",
                "fill": "#F2C978",
                "stroke": "#FFF4DC",
                "stroke-width": 3,
                "opacity": 0,
            },
            {
                "name": "pendant-core",
                "type": "path",
                "d": "M270 566 L288 584 L270 602 L252 584 Z",
                "fill": "#6B1E3A",
                "opacity": 0,
            },
        ]
    )

    tracks = [
        track(["nodes", "top-kicker", "opacity"], [[0, 0], [0.35, 1]]),
        track(["nodes", "headline", "opacity"], [[0, 0], [0.55, 1]]),
        track(["nodes", "headline", "translation"], [[0, [20, 102, 0]], [0.55, [20, 82, 0]]]),
        track(["nodes", "photo-shadow", "opacity"], [[0, 0], [0.7, 0.38]]),
        track(["nodes", "photo-frame", "opacity"], [[0, 0], [0.75, 1]]),
        track(["nodes", "photo", "opacity"], [[0, 0], [0.8, 1]]),
        track(["nodes", "customize-caption", "opacity"], [[2.2, 0], [2.75, 1]]),
        track(["nodes", "cta", "opacity"], [[3.35, 0], [3.9, 1]]),
        track(["nodes", "url", "opacity"], [[3.7, 0], [4.25, 1]]),
        track(["nodes", "pendant", "opacity"], [[2.35, 0], [2.8, 1]]),
        track(["nodes", "pendant-core", "opacity"], [[2.35, 0], [2.8, 1]]),
    ]
    for name, _, _, _, start in bead_specs:
        x = next(spec[1] for spec in bead_specs if spec[0] == name)
        y = next(spec[2] for spec in bead_specs if spec[0] == name)
        tracks.append(track(["nodes", name, "opacity"], [[start, 0], [start + 0.24, 1]]))
        tracks.append(track(["nodes", name, "translation"], [[start, [x, y + 24, 0]], [start + 0.24, [x, y, 0]]]))

    return {
        "$schema": "https://raw.githubusercontent.com/voyager-so/vork/v0.6.3/packages/ts/scene.schema.json",
        "version": 2,
        "composition": {"space": "2d", "viewBox": [0, 0, W, H]},
        "images": {"maria": {"file": "assets/maria-padilha-cabare-manequim.png"}},
        "render": {"resolution": [W, H], "fps": 12, "duration": 5.2, "background": "#100a12"},
        "nodes": nodes,
        "animation": [{"tracks": tracks}],
    }


if __name__ == "__main__":
    write_scene(scene(), ROOT / "scene.json", ROOT)
