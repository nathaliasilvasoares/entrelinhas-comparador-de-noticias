import html
from fastapi import FastAPI, HTTPException, Query

from agrupar import agrupar
from banco import listar
from dados import combina, todas_noticias
from estilo import limpar
from noticias import ASSUNTOS, PORTAIS

app = FastAPI(
    title="Entrelinhas API",
    description="Notícias de vários portais, fatos cobertos por mais de um portal e histórico de comparações com IA.",
    version="1.0",
)


def _item(portal, n):
    return {
        "portal": portal,
        "titulo": html.unescape(n["title"]),
        "link": n.get("link"),
        "resumo": html.unescape(limpar(n.get("summary") or ""))[:300],
        "imagem": html.unescape(n.get("imagem") or "") or None,
        "data": n.get("data"),
    }


@app.get("/")
def inicio():
    return {"projeto": "Entrelinhas", "documentacao": "/docs"}


@app.get("/portais")
def portais():
    todas = todas_noticias()
    return [{"portal": nome, "noticias": len(todas.get(nome, []))} for nome in PORTAIS]


@app.get("/assuntos")
def assuntos():
    return list(ASSUNTOS)


@app.get("/noticias")
def noticias(
    portal: str | None = Query(None, description="Nome do portal, ex.: g1"),
    assunto: str | None = Query(None, description="Assunto, ex.: economia"),
    busca: str | None = Query(None, description="Palavra no título ou no resumo"),
    limite: int = Query(20, ge=1, le=100),
):
    if portal and portal not in PORTAIS:
        raise HTTPException(status_code=404, detail="Portal não encontrado")

    todas = todas_noticias()
    nomes = [portal] if portal else list(PORTAIS)
    itens = []
    for nome in nomes:
        for n in todas.get(nome, []):
            if assunto and not combina(n, assunto):
                continue
            if busca and not combina(n, busca):
                continue
            itens.append(_item(nome, n))

    itens.sort(key=lambda i: i["data"] or 0, reverse=True)
    return itens[:limite]


@app.get("/fatos")
def fatos(limite: int = Query(10, ge=1, le=50)):
    grupos = agrupar(todas_noticias())[:limite]
    return [
        {
            "portais": list(g.keys()),
            "noticias": [_item(nome, n) for nome, n in g.items()],
        }
        for g in grupos
    ]


@app.get("/historico")
def historico():
    return listar()