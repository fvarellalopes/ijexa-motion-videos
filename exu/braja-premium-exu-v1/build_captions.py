"""Gera legendas.js (palavra a palavra), SRT e VTT a partir de assets/audio/tempos.json."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
words = json.loads((ROOT / "assets/audio/tempos.json").read_text())

# Quebras semânticas naturais alinhadas às frases da locução (índices inclusivos)
# 00-03: Um brajá de Exu
# 04-10: em que cada detalhe merece ser admirado
# 11-17: Feito à mão pela Contas de Ijexá
# 18-21: traz sete fios trançados
# 22-26: em preto, vermelho e dourado
# 27-32: No corpo, chicote de cristais facetados
# 33-36: caveiras de howlita natural
# 37-40: e firmas de Murano
# 41-45: Na queda, seis búzios africanos
# 46-50: pingentes de caixão e punhal
# 51-57: e o tridente dourado de cinco centímetros
# 58-65: Cento e vinte centímetros de acabamento artesanal premium
# 66-70: Conheça o Brajá Premium Exu
# 71-73: no TikTok Shop
# 74-75: Laroyê Exu!
QUEBRAS = [3, 7, 10, 17, 21, 26, 32, 36, 40, 45, 50, 57, 61, 65, 70, 73, 75]

# Pontuação limpa para exibição nas legendas
PONTUACAO = {
    10: "admirado.",
    17: "Ijexá,",
    23: "preto,",
    26: "dourado.",
    28: "corpo,",
    32: "facetados,",
    40: "Murano.",
    42: "queda,",
    45: "africanos,",
    50: "punhal,",
    57: "centímetros.",
    65: "premium.",
    73: "Shop.",
    75: "Exu!",
}

grupos, atual = [], []
for i, w in enumerate(words):
    item = dict(w)
    if i in PONTUACAO:
        item["text"] = PONTUACAO[i]
    atual.append(item)
    if i in QUEBRAS or i == len(words) - 1:
        grupos.append(atual)
        atual = []

blocos = [
    {
        "a": round(g[0]["start"], 3),
        "b": round(g[-1]["end"] + 0.14, 3),
        "palavras": [
            {"t": w["text"], "a": round(w["start"], 3), "b": round(w["end"], 3)} for w in g
        ],
    }
    for g in grupos
]

for i in range(len(blocos) - 1):
    if blocos[i]["b"] > blocos[i + 1]["a"]:
        blocos[i]["b"] = blocos[i + 1]["a"]

(ROOT / "legendas.js").write_text(
    "window.__legendas = " + json.dumps(blocos, ensure_ascii=False, indent=1) + ";\n"
)


def fmt_srt(sec: float) -> str:
    ms = int(round(sec * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def fmt_vtt(sec: float) -> str:
    return fmt_srt(sec).replace(",", ".")


srt_lines, vtt_lines = [], ["WEBVTT", ""]
for idx, b in enumerate(blocos, 1):
    txt = " ".join(p["t"] for p in b["palavras"])
    srt_lines.append(f"{idx}\n{fmt_srt(b['a'])} --> {fmt_srt(b['b'])}\n{txt}\n")
    vtt_lines.append(f"{idx}\n{fmt_vtt(b['a'])} --> {fmt_vtt(b['b'])}\n{txt}\n")

(ROOT / "Braja-Premium-Exu.srt").write_text("\n".join(srt_lines), encoding="utf-8")
(ROOT / "Braja-Premium-Exu.vtt").write_text("\n".join(vtt_lines), encoding="utf-8")

for b in blocos:
    texto = " ".join(p["t"] for p in b["palavras"])
    print(f'{b["a"]:6.2f}-{b["b"]:6.2f} [{len(texto):2d}] {texto}')
