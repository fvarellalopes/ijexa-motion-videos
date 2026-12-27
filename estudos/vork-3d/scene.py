import math
from pathlib import Path

from vork import write_scene


ROOT = Path(__file__).resolve().parent
FONT_BOLD = "assets/DejaVuSans-Bold.ttf"
W, H = 540, 960


def material(color, roughness=0.3, metalness=0.0, coat=0.0):
    return {
        "inputs": {
            "base_color": color,
            "base_metalness": metalness,
            "specular_roughness": roughness,
            "coat_weight": coat,
            "coat_roughness": 0.18,
        }
    }


def quat_y(angle):
    return [0, math.sin(angle / 2), 0, math.cos(angle / 2)]


def track(path, keys, interpolation="LINEAR"):
    return {"path": path, "keys": keys, "interpolation": interpolation}


def mesh(name, geometry, material_name, translation=(0, 0, 0), rotation=None, visible_shadow=None):
    node = {
        "name": name,
        "type": "mesh",
        "geometry": geometry,
        "materials": [material_name],
        "translation": list(translation),
    }
    if rotation is not None:
        node["rotation"] = rotation
    if visible_shadow is not None:
        node["visible_shadow"] = visible_shadow
    return node


def scene():
    materials = {
        "backdrop": material([0.035, 0.008, 0.02], roughness=0.58),
        "floor": material([0.018, 0.012, 0.02], roughness=0.68),
        "gold": material([0.72, 0.34, 0.045], roughness=0.2, metalness=0.9, coat=0.25),
        "gold-soft": material([0.54, 0.19, 0.025], roughness=0.28, metalness=0.78, coat=0.2),
        "red": material([0.58, 0.012, 0.02], roughness=0.22, metalness=0.18, coat=0.35),
        "wine": material([0.18, 0.006, 0.035], roughness=0.3, metalness=0.25, coat=0.2),
        "cream": material([0.76, 0.48, 0.23], roughness=0.24, metalness=0.05, coat=0.3),
        "black": material([0.01, 0.008, 0.01], roughness=0.36, metalness=0.2, coat=0.18),
    }

    nodes = [
        mesh(
            "backdrop",
            {"std": "rounded_box", "size": [6.8, 8.8, 0.18], "radius": 0.22, "segments": 8},
            "backdrop",
            translation=(0, 0.25, -1.55),
            visible_shadow=False,
        ),
        mesh(
            "floor",
            {"std": "grid", "size": [14, 14], "segments": [2, 2]},
            "floor",
            translation=(0, -3.95, 0),
        ),
        mesh(
            "brand",
            {
                "std": "text",
                "body": "CONTAS DE IJEXÁ",
                "font": FONT_BOLD,
                "size": 0.22,
                "extrude": 0.025,
                "bevel_depth": 0.012,
                "bevel_resolution": 3,
                "align_x": "center",
                "align_y": "center",
            },
            "gold",
            translation=(0, 3.48, -0.05),
        ),
        mesh(
            "cta-top",
            {
                "std": "text",
                "body": "PERSONALIZE SUA GUIA",
                "font": FONT_BOLD,
                "size": 0.3,
                "extrude": 0.03,
                "bevel_depth": 0.01,
                "bevel_resolution": 3,
                "align_x": "center",
                "align_y": "center",
            },
            "cream",
            translation=(0, -3.25, 0.02),
            visible_shadow=False,
        ),
        mesh(
            "pendant-disc",
            {"std": "cylinder", "radius": 0.42, "height": 0.11, "segments": 48},
            "gold",
            translation=(0, -1.55, 0.28),
            rotation={"euler": [math.pi / 2, 0, 0]},
        ),
        mesh(
            "pendant-inset",
            {"std": "cylinder", "radius": 0.29, "height": 0.13, "segments": 48},
            "red",
            translation=(0, -1.55, 0.35),
            rotation={"euler": [math.pi / 2, 0, 0]},
        ),
        mesh(
            "pendant-ring",
            {"std": "torus", "radius": 0.5, "tube": 0.04, "segments": 40, "rings": 12},
            "gold-soft",
            translation=(0, -1.55, 0.39),
            rotation={"euler": [math.pi / 2, 0, 0]},
        ),
    ]

    guide_children = [
        mesh(
            "outer-string",
            {"std": "torus", "radius": 2.08, "tube": 0.035, "segments": 72, "rings": 16},
            "gold-soft",
            translation=(0, 0.18, 0),
            rotation={"euler": [math.pi / 2, 0, 0]},
        ),
        mesh(
            "inner-string",
            {"std": "torus", "radius": 1.63, "tube": 0.025, "segments": 64, "rings": 12},
            "wine",
            translation=(0, 0.18, 0.12),
            rotation={"euler": [math.pi / 2, 0, 0]},
        ),
    ]

    outer_colors = ["red", "cream", "gold", "wine"]
    for i in range(20):
        theta = 2 * math.pi * i / 20
        x = 2.08 * math.cos(theta)
        y = 0.18 + 2.08 * math.sin(theta)
        z = 0.19 + 0.08 * math.cos(theta * 2)
        guide_children.append(
            mesh(
                f"outer-bead-{i:02d}",
                {"std": "sphere", "radius": 0.16, "segments": 20, "rings": 12},
                outer_colors[i % len(outer_colors)],
                translation=(x, y, z),
            )
        )

    inner_colors = ["cream", "red", "wine", "gold-soft"]
    for i in range(16):
        theta = 2 * math.pi * i / 16 + math.pi / 16
        x = 1.63 * math.cos(theta)
        y = 0.18 + 1.63 * math.sin(theta)
        z = 0.35 + 0.05 * math.sin(theta * 3)
        guide_children.append(
            mesh(
                f"inner-bead-{i:02d}",
                {"std": "sphere", "radius": 0.125, "segments": 18, "rings": 10},
                inner_colors[i % len(inner_colors)],
                translation=(x, y, z),
            )
        )

    # A small three-bead accent makes the pendant read as an assembled choice,
    # without claiming to reproduce a specific catalogue item.
    for i, (x, color) in enumerate([(-0.32, "red"), (0, "cream"), (0.32, "gold")]):
        guide_children.append(
            mesh(
                f"pendant-bead-{i}",
                {"std": "sphere", "radius": 0.14, "segments": 20, "rings": 12},
                color,
                translation=(x, -1.04, 0.32),
            )
        )

    nodes.append({"name": "guide", "type": "node", "children": guide_children})
    nodes.append(
        {
            "name": "camera",
            "type": "camera",
            "target": [0, 0.15, 0],
            "translation": [0.45, 0.4, 13.0],
            "material": {
                "program": "std/camera",
                "inputs": {
                    "lens": 48,
                    "sensor_width": 36,
                    "sensor_height": 24,
                    "use_dof": True,
                    "focus_distance": 13,
                    "aperture_fstop": 5.6,
                },
            },
        }
    )
    nodes.extend(
        [
            {
                "name": "key",
                "type": "light",
                "shape": "rectangle",
                "energy": 1150,
                "size": 4.5,
                "color": [1.0, 0.78, 0.52],
                "translation": [-3.6, 5.0, 5.2],
                "target": [0, 0.4, 0],
            },
            {
                "name": "fill",
                "type": "light",
                "shape": "rectangle",
                "energy": 850,
                "size": 3.0,
                "color": [0.65, 0.32, 0.46],
                "translation": [3.4, 1.8, 3.2],
                "target": [0, 0.2, 0],
            },
            {
                "name": "rim",
                "type": "light",
                "shape": "rectangle",
                "energy": 950,
                "size": 2.2,
                "color": [0.75, 0.45, 0.18],
                "translation": [0, 1.0, -2.5],
                "target": [0, 0.6, 0],
            },
        ]
    )

    animation_tracks = [
        track(
            ["nodes", "camera", "translation"],
            [[0, [0.45, 0.4, 13.0]], [2.0, [2.25, 0.85, 11.5]], [4.0, [-1.55, 0.2, 10.4]]],
        ),
        track(
            ["nodes", "guide", "rotation"],
            [[0, quat_y(-0.08)], [2.0, quat_y(0.08)], [4.0, quat_y(-0.12)]],
        ),
    ]

    return {
        "$schema": "https://raw.githubusercontent.com/voyager-so/vork/v0.6.3/packages/ts/scene.schema.json",
        "version": 2,
        "materials": materials,
        "nodes": nodes,
        "render": {
            "resolution": [W, H],
            "fps": 12,
            "duration": 4,
            "camera": "camera",
            "background": [0.008, 0.003, 0.008],
            "motion_blur": {"shutter": 0.35},
        },
        "animation": [{"tracks": animation_tracks}],
    }


if __name__ == "__main__":
    write_scene(scene(), ROOT / "scene.json", ROOT)
