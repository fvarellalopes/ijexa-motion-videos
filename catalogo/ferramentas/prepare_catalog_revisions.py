#!/usr/bin/env python3
"""Build source-checked opening lines for the 162 Contas de Ijexá catalog reels."""
from __future__ import annotations

import csv
import json
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
CATALOG = REPO / "projetos-editaveis" / "catalogo-videos"
PROJECTS = CATALOG / "produtos"
BASE = CATALOG / "roteiros-base.json"
REVIEW = CATALOG / "revisao-de-roteiros.csv"
OUTPUT = CATALOG / "aberturas.json"
PREVIOUSLY_COMPLETED = {
    "guia-premium-maria-navalha",
    "guia-luxo-3-fios-pombagira-cigana-sete-saias",
}

PHOTO_HOOKS = [
    "Um olhar de perto revela {fact}.",
    "A composição reúne {fact}.",
    "Os detalhes deste modelo incluem {fact}.",
    "Repare em {fact} nesta peça.",
    "Entre os elementos da composição estão {fact}.",
    "O conjunto traz {fact}.",
    "Um detalhe que chama atenção: {fact}.",
    "Neste modelo, a composição traz {fact}.",
    "Vamos ao primeiro detalhe: {fact}.",
    "De perto, dá para observar {fact}.",
    "Cada detalhe conta: {fact}.",
    "O que define a composição? {fact}.",
    "A peça combina {fact}.",
    "Uma composição com {fact}, vista de perto.",
    "O primeiro destaque fica com {fact}.",
    "O olhar passeia por {fact}.",
    "Um close ajuda a observar {fact}.",
    "O vídeo abre com {fact} em destaque.",
    "Dá para ver {fact} na composição.",
    "O primeiro plano mostra {fact}.",
    "A proposta reúne {fact}.",
    "Este modelo traz {fact}.",
    "São esses os detalhes em foco: {fact}.",
    "Na composição, o destaque está em {fact}.",
    "Em foco: {fact}.",
    "Vamos percorrer a composição começando por {fact}.",
    "A primeira imagem destaca {fact}.",
    "Um primeiro plano para observar {fact}.",
    "A combinação de {fact} aparece logo de cara.",
    "Olhe com calma: {fact}.",
    "A passagem começa mostrando {fact}.",
    "O detalhe em destaque é {fact}.",
    "Uma aproximação revela {fact}.",
    "A peça aparece por inteiro; os closes destacam {fact}.",
    "O vídeo começa mostrando {fact}.",
    "Neste primeiro plano, aparecem {fact}.",
    "Uma leitura atenta começa por {fact}.",
    "A câmera passa por {fact}.",
    "O começo coloca {fact} em foco.",
    "A câmera se aproxima para mostrar {fact}.",
    "De uma vista mais aberta ao detalhe: {fact}.",
    "A composição aparece aos poucos, com {fact} em evidência.",
    "A primeira parada é para observar {fact}.",
    "O conjunto vem primeiro; depois, {fact} em close.",
    "O destaque visual fica por conta de {fact}.",
    "A imagem abre caminho para ver {fact} de perto.",
    "O primeiro movimento conduz a {fact}.",
    "Para começar, um close em {fact}.",
    "A sequência visual apresenta {fact}.",
    "O primeiro olhar encontra {fact}.",
]

TEXT_HOOKS = [
    "{title}: {fact}, conforme a descrição da página.",
    "A descrição de {title} informa {fact}.",
    "Para {title}, a ficha confirma {fact}.",
    "O que está registrado para {title}: {fact}.",
    "Esta apresentação em texto traz {title} com {fact}.",
    "A página descreve {title} com {fact}.",
    "Na página, {title} é descrita com {fact}.",
    "A composição descrita para {title} inclui {fact}.",
    "A ficha registra {fact} para {title}.",
    "Em palavras, {title}: {fact}.",
    "Os dados da descrição: {title} e {fact}.",
    "O cartão apresenta {title}, descrita com {fact}.",
    "A página traz {title} e especifica {fact}.",
    "Sobre {title}, a descrição destaca {fact}.",
    "Comecemos pelos dados de {title}: {fact}.",
    "O que a ficha informa sobre {title}? {fact}.",
    "Na descrição de {title}, os primeiros detalhes são {fact}.",
]

TEXT_ONLY_OPENINGS = {
    "braja-de-ewa-3-fios": "Brajá de Ewá em três fios: miçangas de 4 mm e cristais de 8 mm.",
    "braja-de-iemanja-com-3-fios": "Iemanjá: três fios, miçangas de 4 mm e cristais de 8 mm.",
    "braja-de-logunede-3-fios": "Três fios para Logunedé, com miçangas de 4 mm e cristais de 8 mm.",
    "braja-de-malandro-3-fios": "Malandro em três fios, com miçangas de 4 mm e cristais de 8 mm.",
    "braja-de-nana-com-3-fios": "Três fios, miçangas de 4 mm e cristais de 8 mm no Brajá de Nanã.",
    "braja-de-obaluaie-omulu-com-3-fios": "Obaluaiê (Omulu) em três fios: miçangas de 4 mm e cristais de 8 mm.",
    "braja-de-ossaim-3-fios": "O Brajá de Ossaim leva três fios, miçangas de 4 mm e cristais de 8 mm.",
    "braja-de-oxala-com-3-fios": "Oxalá em três fios, com miçangas de 4 mm e cristais de 8 mm.",
    "braja-de-oxossi-com-3-fios": "Três fios de Oxóssi, com miçangas de 4 mm e cristais de 8 mm.",
    "braja-de-oxumare-3-fios": "No Brajá de Oxumarê, são três fios com miçangas de 4 mm e cristais de 8 mm.",
    "guia-de-protecao-de-ewa-destaque": "A Guia de Proteção de Ewá Destaque traz miçangas de 4 mm, cristais de 8 mm e pingente.",
    "guia-de-protecao-de-ewa-essencial": "Ewá Essencial: miçangas de 4 mm; este modelo não tem pingente.",
    "guia-de-protecao-de-logunede-essencial": "Logunedé Essencial: miçangas de 4 mm, sem pingente.",
    "guia-de-protecao-de-nana-essencial": "Nanã Essencial: miçangas de 4 mm, sem pingente.",
    "guia-de-protecao-de-oba-em-micangas-de-vidro-4-mm": "Para Obá, miçangas de 4 mm e cristais de 8 mm acompanham o pingente.",
    "guia-de-protecao-de-oba-essencial": "Obá Essencial: miçangas de 4 mm, sem pingente.",
    "guia-de-protecao-de-ossaim-essencial": "O modelo Essencial de Ossaim tem miçangas de 4 mm e não leva pingente.",
}


def normalize(text: str) -> str:
    return "".join(ch.casefold() for ch in text if ch.isalnum())


def source_facts(product: dict) -> str:
    title = product["title"].strip()
    text = product.get("description_clean", "").strip()

    # Remove a page heading when it is repeated ahead of the product details.
    first_sentence = re.split(r"[.!?]", text, maxsplit=1)[0].strip()
    if normalize(first_sentence) == normalize(title):
        text = text[len(first_sentence):].lstrip(" .:—–")
    elif normalize(text[: len(title)]) == normalize(title):
        text = text[len(title):].lstrip(" .:—–")
    else:
        # Descriptions sometimes spell out the product family before its detail.
        text = re.sub(r"^(?:Brajá|Guia|Jóia|Joia|Patuá|Terço)\s+artesanal\s+(?:de\s+)?", "", text, flags=re.I)

    text = re.split(
        r"\b(?:Peça artesanal|Peça feita à mão|Feito à mão|Sob encomenda|Enviada sem consagração|"
        r"Personalização conforme|Para uso ritual)\b",
        text,
        maxsplit=1,
        flags=re.I,
    )[0]
    text = re.sub(r"\b\d+(?:,\d+)?\s*m\s+aberta\s*/\s*\d+\s*cm\s+fechada\b.*", "", text, flags=re.I)
    text = re.sub(r"\b\d+\s*cm\s+aberta\b.*", "", text, flags=re.I)

    chunks = [
        part.strip(" ,.;·—–-:")
        for part in re.split(r"[·;]|,(?!\d)|(?<=[.!?])\s+", text)
        if part.strip(" ,.;·—–-:")
    ]
    cleaned = []
    for chunk in chunks:
        chunk = re.sub(r"^(?:com|em|de|do|da|dos|das)\s+", "", chunk, flags=re.I)
        chunk = re.sub(r"^(?:Brajá|Guia|Jóia|Joia|Patuá|Terço)\s+artesanal\s+(?:de\s+)?", "", chunk, flags=re.I)
        if re.fullmatch(r"\d+(?:,\d+)?\s*(?:m|cm)\b.*", chunk, flags=re.I):
            continue
        if chunk and chunk.casefold() not in {"feito à mão", "sob encomenda", "sem consagração"}:
            cleaned.append(chunk)

    if not cleaned:
        title_fact = re.search(r"\b(?:com|em)\s+(.+)$", title, flags=re.I)
        if title_fact:
            return title_fact.group(1).strip()
        title_fact = re.search(r"\b\d+\s*fios?\b.*", title, flags=re.I)
        if title_fact:
            return title_fact.group(0).strip()
        return title

    chosen = cleaned[:3]
    # Keep complete specifications such as “miçangas 4 mm e cristais 8 mm”.
    chosen = [re.sub(r"\s+(?:e|com|de|do|da)$", "", item, flags=re.I).strip() for item in chosen]
    if len(chosen) == 1:
        result = chosen[0]
    elif len(chosen) == 2:
        result = f"{chosen[0]} e {chosen[1]}"
    else:
        result = f"{', '.join(chosen[:-1])} e {chosen[-1]}"
    return re.sub(r"\s+", " ", result).strip(" ,.;")


def concise_fact(product: dict) -> str:
    fact = source_facts(product)
    clauses = [part.strip() for part in re.split(r"[,;]|\s+[—–]\s+", fact) if part.strip()]
    selected = []
    for clause in clauses:
        words = clause.split()
        if selected and sum(len(part.split()) for part in selected) + len(words) > 10:
            break
        if len(words) > 10:
            words = words[:10]
            while words and words[-1].casefold() in {"e", "com", "de", "do", "da", "dos", "das", "em", "no", "na", "para", "inspirado", "inspirada", "inspirados", "inspiradas"}:
                words.pop()
            selected.append(" ".join(words))
            break
        selected.append(clause)
        if sum(len(part.split()) for part in selected) >= 7:
            break
    return ", ".join(selected) or fact


def build_opening(product: dict, photo_available: bool, rank: int) -> str:
    fact = source_facts(product)
    if photo_available:
        hook_fact = concise_fact(product)
        first = re.match(r"[A-Za-zÀ-ÖØ-öø-ÿ]+", hook_fact)
        proper_names = {"ewá", "oxum", "oxóssi", "oxalá", "iemanjá", "logunedé", "nanã", "obá", "ossaim", "omulu", "obaluaê", "iânsã", "pombagira", "exu", "xangô", "ogum", "cabocla", "caboclo", "cigana", "maria", "oxumarê"}
        if first and first.group(0).casefold() not in proper_names:
            hook_fact = hook_fact[:first.end()].lower() + hook_fact[first.end():]
        return PHOTO_HOOKS[rank % len(PHOTO_HOOKS)].format(fact=hook_fact)
    if product["slug"] in TEXT_ONLY_OPENINGS:
        return TEXT_ONLY_OPENINGS[product["slug"]]
    return TEXT_HOOKS[rank % len(TEXT_HOOKS)].format(title=product["title"], fact=fact)


def main() -> None:
    products = json.loads(BASE.read_text(encoding="utf-8"))
    review_rows = {
        row["slug"]: row
        for row in csv.DictReader(REVIEW.open(encoding="utf-8-sig"))
    }
    project_slugs = sorted(
        path.name
        for path in PROJECTS.iterdir()
        if path.is_dir() and path.name not in PREVIOUSLY_COMPLETED
    )
    catalog_products = {item["slug"]: item for item in products if item["slug"] in project_slugs}

    missing = sorted(set(project_slugs) - set(catalog_products))
    if missing:
        raise SystemExit(f"Sem ficha registrada: {', '.join(missing)}")

    openings = {}
    exceptions = []
    for rank, slug in enumerate(project_slugs):
        product = catalog_products[slug]
        row = review_rows.get(slug)
        if not row or row.get("source_page_read") != "ok" or row.get("product_page") != product.get("url"):
            raise SystemExit(f"Ficha/fonte sem confirmação no inventário de revisão: {slug}")
        photo_available = row.get("photo_available", "").casefold() == "true"
        if photo_available != bool(product.get("images")):
            raise SystemExit(f"Divergência de foto entre ficha e revisão: {slug}")
        overlap = float(row.get("detail_block_page_overlap") or 0)
        if overlap < 1.0:
            exceptions.append({"slug": slug, "overlap": overlap, "product_page": row["product_page"], "axe_reference": row.get("axe_reference", "")})
        openings[slug] = {
            "title": product["title"],
            "opening": "[calorosa] " + build_opening(product, photo_available, rank),
            "product_page": product["url"],
            "photo_available": photo_available,
            "source_facts": source_facts(product),
            "axe_reference": row.get("axe_reference", ""),
        }

    OUTPUT.write_text(json.dumps(openings, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Aberturas geradas: {len(openings)}; com fotos: {sum(x['photo_available'] for x in openings.values())}; só cartão: {sum(not x['photo_available'] for x in openings.values())}")
    print(f"Sobreposição abaixo de 100%: {len(exceptions)}; as fichas ainda registram leitura pública ok.")
    for slug in list(openings)[:12]:
        print(f"{slug}: {openings[slug]['opening']}")


if __name__ == "__main__":
    main()
