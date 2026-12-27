"""Agrupa o alinhamento palavra a palavra em blocos de legenda naturais."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
words = json.loads((ROOT / "assets/audio/tempos.json").read_text())

# Quebras semânticas, definidas ouvindo as pausas da locução.
QUEBRAS = [4, 7, 10, 16, 19, 23, 27, 31, 37, 42, 45, 48, 52, 56, 60, 67]

grupos, atual = [], []
for i, w in enumerate(words):
    atual.append(w)
    if i in QUEBRAS or i == len(words) - 1:
        grupos.append(atual)
        atual = []

# Junta restos curtos demais para ficar sozinhos na tela.
final = []
for g in grupos:
    dur = g[-1]["end"] - g[0]["start"]
    if final and (dur < 0.55 or len(" ".join(x["text"] for x in g)) < 7):
        final[-1].extend(g)
    else:
        final.append(g)

blocos = [
    {
        "a": round(g[0]["start"], 3),
        "b": round(g[-1]["end"] + 0.12, 3),
        "palavras": [
            {"t": w["text"], "a": round(w["start"], 3), "b": round(w["end"], 3)} for w in g
        ],
    }
    for g in final
]

for i in range(len(blocos) - 1):
    if blocos[i]["b"] > blocos[i + 1]["a"]:
        blocos[i]["b"] = blocos[i + 1]["a"]

(ROOT / "legendas.js").write_text(
    "window.__legendas = " + json.dumps(blocos, ensure_ascii=False, indent=1) + ";\n"
)

for b in blocos:
    texto = " ".join(p["t"] for p in b["palavras"])
    print(f'{b["a"]:6.2f}-{b["b"]:6.2f} [{len(texto):2d}] {texto}')
