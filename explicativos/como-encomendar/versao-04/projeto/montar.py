"""Compila a sequência visual e exporta as legendas da locução."""
from html import escape
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent

def ler(nome):
    return json.loads((ROOT / nome).read_text())

def foto(arquivo, legenda, macro=False):
    return (arquivo, legenda, macro)

IEMANJA = foto("iemanja.webp", "Guia Luxo Iemanjá · Rosa Branca")
OXOSSI = foto("oxossi.webp", "Guia Luxo Oxóssi")
BRAJA = foto("braja-imperial.jpg", "Brajá Premium de Oxum · Imperial")
OXUM = foto("oxum.webp", "Guia Luxo Oxum")
MACROS = [
    foto("iemanja-macro.webp", "Detalhe da Guia Luxo Iemanjá", True),
    foto("navalha-macro.webp", "Detalhe da Guia Premium Maria Navalha", True),
]

CENAS = [
    ("abertura editorial", "Sua peça<br><em>sob<br>medida</em>", None, [IEMANJA], ""),
    ("escolha editorial", "Escolha<br><em>o modelo</em>", 1, [OXOSSI, BRAJA], ""),
    ("detalhes macro-cena", "Combine os <em>detalhes</em>", 2, MACROS, ""),
    ("pedido macro-cena", "Faça o <em>pedido</em>", 3, [foto("oxum-macro.webp", "Detalhe da Guia Luxo Oxum", True)],
     '<div class="trilha-visual"><p class="escolha-opcao">Site</p><p class="entre">ou</p><p class="escolha-opcao">WhatsApp</p></div>'),
    ("pagamento macro-cena", "Pix ou <em>cartão</em>", 4, [foto("oxum-macro.webp", "Detalhe da Guia Luxo Oxum", True)],
     '<div class="trilha-visual"><p class="escolha-opcao">Pix</p><p class="entre">ou</p><p class="escolha-opcao">Cartão</p></div>'),
    ("envio editorial", "Acompanhe<br><em>o envio</em>", 5, [BRAJA],
     '<div class="trilha-visual rota"><p><strong>Feito à mão</strong>Francisco Beltrão, PR</p><p><strong>Envio</strong>Código de rastreio</p></div>'),
    ("encerramento", "Encomende<br><em>pelo WhatsApp</em>", None, [],
     '<div class="marca"><img src="assets/logo.png" alt="Contas de Ijexá"></div>'
     '<p class="numero">(46) 92000-2084</p>'
     '<span class="canto" aria-hidden="true" data-layout-ignore></span>'
     '<span class="canto oposto" aria-hidden="true" data-layout-ignore></span>'
     '<span class="divisor" aria-hidden="true" data-layout-ignore></span>'),
]

def tempo(s):
    return f"{s:.3f}".rstrip("0").rstrip(".")

def faixa(inicio, fim, track):
    return f'data-start="{tempo(inicio)}" data-duration="{tempo(fim-inicio)}" data-track-index="{track}"'

def montar_cena(scene, spec, tempos, index):
    estilo, titulo, etapa, fotos, extras = spec
    inicio, fim = scene["inicio"], scene["fim"]
    trocas = [c["inicio"] for c in tempos if inicio < c["inicio"] < fim]
    troca = trocas[1 if index == 2 else 2] if len(fotos) == 2 else None
    attrs = faixa(inicio, fim, 0)
    switch = f' data-troca="{tempo(troca)}"' if troca else ""
    marcas = f'<p class="etapa">{etapa} de 5</p>' if etapa else ""
    palco = ""
    if fotos:
        imagens, rotulos = [], []
        for i, (arquivo, legenda, macro) in enumerate(fotos):
            flag = ' troca-entrada' if i else ' troca-saida'
            imagens.append(f'<figure class="{("macro" if macro else "inteira") + flag}"><img src="assets/{arquivo}" alt="{escape(legenda)}"></figure>')
            rotulos.append(f'<p class="legenda-foto{flag}">{escape(legenda)}</p>')
        palco = '<div class="palco-foto">' + "\n      ".join(imagens) + '</div>\n    ' + "\n    ".join(rotulos)
    rig = ('<i class="regua" aria-hidden="true" data-layout-ignore></i>'
           '<i class="selo" aria-hidden="true" data-layout-ignore></i>') if etapa or index == 1 else ""
    return f'''
  <section id="cena-{index}" class="clip cena {estilo}" {attrs} data-track-kind="graphics"{switch}>
    <header class="cabecalho">{marcas}<h1>{titulo}</h1></header>
    {palco}
    {extras}
    {rig}
  </section>'''

def hora_srt(segundos):
    minutos, milis = divmod(round(segundos*1000), 60000)
    segundos, milis = divmod(milis, 1000)
    horas, minutos = divmod(minutos, 60)
    return f"{horas:02}:{minutos:02}:{segundos:02},{milis:03}"

def main():
    roteiro, cue = ler("cenas-tempos.json"), ler("legendas-tempos.json")
    duracao = roteiro[-1]["fim"]
    cenas = "\n".join(montar_cena(scene, spec, cue, i) for i, (scene, spec) in enumerate(zip(roteiro, CENAS, strict=True),1))
    transicoes = [roteiro[i]["inicio"] for i in (1,2,3,5,6)]
    cortes = "\n".join(
        f'  <div id="virada-{i}" class="clip virada" {faixa(c-.23,c+.23,1)} data-layout-ignore aria-hidden="true"><div class="lamina"></div></div>'
        for i,c in enumerate(transicoes,1)
    )
    captions = "\n".join(
        f'  <div id="legenda-{i}" class="clip legenda" {faixa(c["inicio"],c["fim"],2)} data-track-kind="captions"><p>{"<br>".join(map(escape,c["linhas"]))}</p></div>'
        for i,c in enumerate(cue,1)
    )
    detalhes, galeria = roteiro[2], roteiro[1]
    troca = [c["inicio"] for c in cue if galeria["inicio"] < c["inicio"] < galeria["fim"]][1]
    macro = [c["inicio"] for c in cue if detalhes["inicio"] < c["inicio"] < detalhes["fim"]][2]
    fx = [("virada-papel" if i % 2 == 0 else "virada-macia", c-.21, .42, .78)
          for i,c in enumerate(transicoes)]
    fx += [("virada-macia", troca-.18, .42, .66), ("toque-vidro", macro-.10, .51, .58),
           ("toque-vidro", roteiro[-1]["inicio"]+.15, .51, .78)]
    sons = "\n".join(
        f'  <audio id="efeito-{i}" class="clip" src="assets/{nome}.wav" {faixa(t,t+d,5+i)} data-track-kind="audio" data-volume="{v}"></audio>'
        for i,(nome,t,d,v) in enumerate(fx)
    )
    (ROOT / "index.html").write_text(f'''<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<title>Como encomendar | Contas de Ijexá</title>
<link rel="stylesheet" href="estilo.css">
<script src="assets/gsap.min.js"></script>
</head>
<body>
<main id="palco" data-composition-id="como-encomendar" data-width="1080" data-height="1920" data-start="0" data-duration="{tempo(duracao)}" data-fps="30">
{cenas}
{cortes}
{captions}
  <audio id="locucao" class="clip" src="assets/narracao.wav" {faixa(0,duracao,3)} data-track-kind="audio" data-volume="1"></audio>
  <audio id="musica" class="clip" src="assets/trilha.wav" {faixa(0,duracao,4)} data-track-kind="audio" data-volume="0.24"></audio>
{sons}
</main>
<script src="movimento.js"></script>
</body>
</html>
''')
    blocos = []
    for i, c in enumerate(cue, 1):
        blocos.append(f'{i}\n{hora_srt(c["inicio"])} --> {hora_srt(c["fim"])}\n' + "\n".join(c["linhas"]))
    (ROOT / "como-encomendar.srt").write_text("\n\n".join(blocos)+"\n", encoding="utf-8")

if __name__ == "__main__":
    main()
