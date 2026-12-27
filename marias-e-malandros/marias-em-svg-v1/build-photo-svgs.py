#!/usr/bin/env python3
import base64
import json
from pathlib import Path

ROOT = Path(__file__).parent
SOURCE_DIR = ROOT / "input" / "originals"
OUT_DIR = ROOT / "photo-svg"
OUT_DIR.mkdir(parents=True, exist_ok=True)

items = [
    ("maria-navalha-01", "Maria Navalha — foto frontal no manequim", "guia-premium-maria-navalha-01.webp"),
    ("maria-navalha-06", "Maria Navalha — detalhe frontal no manequim", "guia-premium-maria-navalha-06.webp"),
    ("maria-mulambo-01", "Maria Mulambo — foto frontal no manequim", "guia-luxo-maria-mulambo-01.webp"),
    ("maria-mulambo-02", "Maria Mulambo — foto lateral no manequim", "guia-luxo-maria-mulambo-02.webp"),
]

manifest = []
for slug, label, source_name in items:
    source = SOURCE_DIR / source_name
    data = base64.b64encode(source.read_bytes()).decode("ascii")
    svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink"
     width="1030" height="1287" viewBox="0 0 1030 1287" preserveAspectRatio="xMidYMid meet">
  <title>{label}</title>
  <desc>SVG portátil com a foto real preservada; nenhum detalhe foi inventado ou redesenhado.</desc>
  <metadata>
    {{"asset":"{slug}","source":"{source_name}","kind":"image-backed-svg","vector_paths":false}}
  </metadata>
  <g id="{slug}" data-asset="{slug}" data-kind="image-backed-svg">
    <image id="photo-reference" x="0" y="0" width="1030" height="1287"
           preserveAspectRatio="none" href="data:image/webp;base64,{data}" xlink:href="data:image/webp;base64,{data}"/>
  </g>
</svg>
'''
    out = OUT_DIR / f"{slug}.svg"
    out.write_text(svg, encoding="utf-8")
    manifest.append({"file": str(out.relative_to(ROOT)), "label": label, "source": source_name, "kind": "image-backed-svg", "vector_paths": False})

(OUT_DIR / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps(manifest, ensure_ascii=False))
