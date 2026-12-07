import re
import unicodedata

PARADAS = {
    "para", "como", "com", "mais", "menos", "sobre", "apos", "entre", "contra",
    "pelo", "pela", "pelos", "pelas", "dos", "das", "nos", "nas", "uma", "uns",
    "umas", "que", "por", "sem", "ate", "ser", "foi", "sao", "tem", "tera",
    "diz", "dizem", "apos", "quando", "onde", "esta", "estao", "isso", "essa",
    "esse", "este", "ainda", "pode", "podem", "veja", "saiba", "entenda",
    "novo", "nova", "novos", "novas", "ano", "anos", "dia", "dias", "ao", "aos",
}


def _sem_acento(texto):
    base = unicodedata.normalize("NFD", texto.lower())
    return "".join(c for c in base if unicodedata.category(c) != "Mn")


def palavras(titulo):
    achadas = re.findall(r"[a-z0-9]+", _sem_acento(titulo))
    return {p for p in achadas if len(p) >= 4 and p not in PARADAS}


def _parecidas(a, b):
    comuns = len(a & b)
    if comuns < 2:
        return False
    return comuns / len(a | b) >= 0.25


def agrupar(todas):
    """Recebe {portal: [noticias]} e devolve grupos de noticias parecidas
    de portais diferentes: [{portal: noticia, ...}, ...]"""
    itens = []
    for portal, lista in todas.items():
        for n in lista:
            itens.append((portal, n, palavras(n["title"])))

    grupos = []
    for portal, noticia, pal in itens:
        colocado = False
        for g in grupos:
            if portal in g["portais"]:
                continue
            if any(_parecidas(pal, outra) for outra in g["palavras"]):
                g["portais"][portal] = noticia
                g["palavras"].append(pal)
                colocado = True
                break
        if not colocado:
            grupos.append({"portais": {portal: noticia}, "palavras": [pal]})

    resultado = [g["portais"] for g in grupos if len(g["portais"]) >= 2]
    resultado.sort(key=len, reverse=True)
    return resultado