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
            "coat_roughness": 0.16,
        }
    }


def quat_y(angle):
    return [0, math.sin(angle / 2), 0, math.cos(angle / 2)]


def track(path, keys, interpolation="LINEAR"):
    return {"path": path, "keys": keys, "interpolation": interpolation}


def mesh(name, geometry, material_name, translation=(0, 0, 0), rotation=None, scale=None, visible_shadow=None):
    node = {
        "name": name,
        "type": "mesh",
        "geometry": geometry,
        "materials": [material_name],
        "translation": list(translation),
    }
    if rotation is not None:
        node["rotation"] = rotation
    if scale is not None:
        node["scale"] = list(scale)
    if visible_shadow is not None:
        node["visible_shadow"] = visible_shadow
    return node


def circle_profile(radius, segments=10):
    return [
        [radius * math.cos(2 * math.pi * i / segments), radius * math.sin(2 * math.pi * i / segments)]
        for i in range(segments)
    ]


def drape_path(width, top, drop, z_offset, depth_wave, count=25):
    points = []
    for i in range(count):
        theta = math.pi * i / (count - 1)
        x = width * math.cos(theta)
        y = top - drop * math.sin(theta)
        z = z_offset + depth_wave * math.sin(theta * 2.0)
        points.append([x, y, z])
    return points


def pendant_profile(scale=1.0):
    # A softly tapered, revolved medal rather than a flat disc.
    return [[0, 0.78 * scale], [0.24 * scale, 0.73 * scale],
            [0.45 * scale, 0.38 * scale], [0.48 * scale, 0],
            [0.34 * scale, -0.40 * scale], [0, -0.58 * scale]]


def scene():
    materials = {
        "backdrop": material([0.032, 0.008, 0.026], roughness=0.58),
        "backdrop-edge": material([0.075, 0.012, 0.050], roughness=0.44),
        "wine": material([0.34, 0.012, 0.065], roughness=0.25, metalness=0.1, coat=0.28),
        "red": material([0.78, 0.018, 0.025], roughness=0.2, metalness=0.08, coat=0.32),
        "pink": material([0.88, 0.16, 0.28], roughness=0.24, metalness=0.06, coat=0.3),
        "cream": material([0.94, 0.60, 0.36], roughness=0.24, metalness=0.05, coat=0.24),
        "gold": material([0.82, 0.42, 0.07], roughness=0.18, metalness=0.92, coat=0.2),
        "gold-soft": material([0.58, 0.20, 0.025], roughness=0.26, metalness=0.82, coat=0.18),
        "text": material([1.0, 0.68, 0.38], roughness=0.26, metalness=0.25, coat=0.32),
        "text-soft": material([0.98, 0.77, 0.55], roughness=0.34, metalness=0.12, coat=0.2),
    }

    nodes = [
        mesh("backdrop", {"std": "rounded_box", "size": [7.8, 10.2, 0.24], "radius": 0.28, "segments": 10},
             "backdrop", translation=(0, 0.0, -1.85)),
        mesh("backdrop-edge", {"std": "rounded_box", "size": [7.35, 9.72, 0.08], "radius": 0.23, "segments": 10},
             "backdrop-edge", translation=(0, 0.0, -1.70), visible_shadow=False),
        mesh("brand", {"std": "text", "body": "CONTAS DE IJEXÁ", "font": FONT_BOLD,
                       "size": 0.22, "extrude": 0.025, "bevel_depth": 0.012,
                       "bevel_resolution": 3, "align_x": "center", "align_y": "center"},
             "text", translation=(0, 3.75, -0.02), visible_shadow=False),
        mesh("headline", {"std": "text", "body": "PERSONALIZE SUA GUIA", "font": FONT_BOLD,
                          "size": 0.27, "extrude": 0.028, "bevel_depth": 0.012,
                          "bevel_resolution": 3, "align_x": "center", "align_y": "center"},
             "text-soft", translation=(0, 3.28, -0.015), visible_shadow=False),
        mesh("footer", {"std": "text", "body": "CORES  •  CONTAS  •  PINGENTES", "font": FONT_BOLD,
                        "size": 0.16, "extrude": 0.018, "bevel_depth": 0.008,
                        "bevel_resolution": 2, "align_x": "center", "align_y": "center"},
             "text-soft", translation=(0, -3.82, -0.02), visible_shadow=False),
    ]

    # Three open, hanging strands: the depth offsets and curved sweep make the guide read as a real object.
    strands = [
        ("outer", 2.28, 1.85, 3.55, 0.05, 0.16, "gold-soft", 22),
        ("middle", 1.95, 1.62, 3.18, 0.28, 0.13, "wine", 20),
        ("inner", 1.62, 1.40, 2.82, 0.47, 0.10, "gold-soft", 18),
    ]
    bead_materials = ["wine", "red", "pink", "cream", "gold"]
    guide_children = []
    for si, (label, width, top, drop, z, tube, string_mat, bead_count) in enumerate(strands):
        path = drape_path(width, top, drop, z, 0.16 + si * 0.03, count=30)
        guide_children.append(mesh(
            f"{label}-string",
            {"std": "sweep", "profile": circle_profile(tube, 10), "path": path, "caps": True},
            string_mat,
            visible_shadow=False,
        ))
        for i in range(bead_count):
            theta = math.pi * i / (bead_count - 1)
            px = width * math.cos(theta)
            py = top - drop * math.sin(theta)
            pz = z + (0.16 + si * 0.03) * math.sin(theta * 2.0)
            radius = (0.145 if i % 4 else 0.19) - si * 0.012
            mat_name = bead_materials[(i + si * 2) % len(bead_materials)]
            guide_children.append(mesh(
                f"{label}-bead-{i:02d}",
                {"std": "sphere", "radius": radius, "segments": 24, "rings": 16},
                mat_name,
                translation=(px, py, pz + 0.03 * math.cos(theta * 3.0)),
                visible_shadow=False,
            ))

    # A pendant with an actual 3D tapered profile and a separate inset, suspended from the centre.
    guide_children.extend([
        mesh("pendant-outer", {"std": "revolve", "profile": pendant_profile(1.0), "segments": 48},
             "gold", translation=(0, -2.58, 0.68), visible_shadow=False),
        mesh("pendant-inset", {"std": "revolve", "profile": pendant_profile(0.73), "segments": 40},
             "red", translation=(0, -2.58, 0.88), visible_shadow=False),
        mesh("pendant-loop", {"std": "torus", "radius": 0.22, "tube": 0.042, "segments": 32, "rings": 12},
             "gold", translation=(0, -1.86, 0.68), rotation={"euler": [math.pi / 2, 0, 0]}, visible_shadow=False),
        mesh("pendant-dot", {"std": "sphere", "radius": 0.08, "segments": 20, "rings": 12},
             "cream", translation=(0, -2.48, 1.12), visible_shadow=False),
    ])
    nodes.append({"name": "guide", "type": "node", "children": guide_children})

    nodes.extend([
        {"name": "camera", "type": "camera", "target": [0, -0.15, 0.2],
         "translation": [0.0, 0.20, 14.6],
         "material": {"program": "std/camera", "inputs": {
             "lens": 43, "sensor_width": 36, "sensor_height": 24,
             "use_dof": False,
         }}},
        {"name": "key", "type": "light", "shape": "rectangle", "energy": 900, "size": 4.8,
         "color": [1.0, 0.76, 0.52], "translation": [-4.3, 4.8, 7.0], "target": [0, -0.3, 0.4]},
        {"name": "fill", "type": "light", "shape": "rectangle", "energy": 460, "size": 3.5,
         "color": [0.58, 0.24, 0.42], "translation": [4.2, 1.5, 5.0], "target": [0, -0.6, 0.4]},
        {"name": "rim", "type": "light", "shape": "rectangle", "energy": 650, "size": 2.8,
         "color": [1.0, 0.34, 0.16], "translation": [-0.4, 3.2, -0.5], "target": [0, -0.5, 0.3]},
    ])

    animation_tracks = [
        track(["nodes", "camera", "translation"], [
            [0.0, [0.0, 0.20, 14.6]],
            [1.8, [2.50, 0.55, 12.90]],
            [3.7, [-2.20, 0.45, 13.20]],
            [5.2, [-0.45, 0.24, 14.25]],
        ]),
        track(["nodes", "guide", "rotation"], [
            [0.0, quat_y(-0.10)], [2.6, quat_y(0.10)], [5.2, quat_y(-0.06)],
        ]),
        track(["nodes", "guide", "translation"], [
            [0.0, [0.0, 0.0, 0.0]], [2.6, [0.0, 0.04, 0.02]], [5.2, [0.0, 0.0, 0.0]],
        ]),
    ]

    return {
        "$schema": "https://raw.githubusercontent.com/voyager-so/vork/v0.6.3/packages/ts/scene.schema.json",
        "version": 2,
        "materials": materials,
        "nodes": nodes,
        "render": {
            "resolution": [W, H],
            "fps": 12,
            "duration": 5.2,
            "camera": "camera",
            "background": [0.012, 0.003, 0.012],
            "motion_blur": {"shutter": 0.2},
        },
        "composition": {"space": "3d", "view": {"program": "std/agx", "inputs": {"look": "medium_high_contrast", "exposure": 0.2}}},
        "animation": [{"tracks": animation_tracks}],
    }


if __name__ == "__main__":
    write_scene(scene(), ROOT / "scene.json", ROOT)
