import html
import re
from datetime import datetime, timedelta, timezone

import streamlit as st

NOME = "Entrelinhas"
FRASE = "A mesma notícia, vários olhares."
CORES = ["#3F7FC4", "#2C5F9E", "#5B8FD0", "#1F4E8C"]
FUSO = timezone(timedelta(hours=-3))

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,700&display=swap');
footer { visibility: hidden; }
.block-container { padding-top: 1.5rem; max-width: 1200px; }
.hero { border-bottom: 1px solid #C9DFF6; padding-bottom: 0.8rem; margin-bottom: 1.2rem; }
.hero .kicker { font-size: 0.72rem; letter-spacing: 0.18em; text-transform: uppercase; color: #3F7FC4; font-weight: 700; }
.hero h1 { margin: 0.2rem 0 0.2rem 0; padding: 0; font-family: 'Fraunces', Georgia, serif; font-size: 2rem; color: #1F3A5F; }
.hero p { margin: 0; font-size: 0.95rem; color: #5B6E8C; }
.chips { display: flex; flex-wrap: wrap; gap: 0.5rem; margin: 0.3rem 0 1rem 0; }
.chip { background: #E8F2FD; border: 1px solid #C9DFF6; border-radius: 999px; padding: 0.2rem 0.8rem; font-size: 0.8rem; color: #1F3A5F; }
.chip b { color: var(--cor); }
.portal-titulo { padding: 0.35rem 0.8rem; border-radius: 6px; color: white; font-weight: 600; font-size: 0.9rem; margin-bottom: 0.6rem; }
.noticia { background: white; border: 1px solid #D7E6F7; border-radius: 8px; padding: 0.7rem 0.8rem; margin-bottom: 0.6rem; border-left: 4px solid var(--cor); box-shadow: 0 1px 3px rgba(31,58,95,0.06); transition: transform 0.15s, box-shadow 0.15s; }
.noticia:hover { transform: translateY(-2px); box-shadow: 0 6px 14px rgba(31,58,95,0.14); }
.noticia .thumb { height: 120px; background: #E8F2FD; border-radius: 6px; overflow: hidden; margin-bottom: 0.5rem; }
.noticia .thumb img { width: 100%; height: 100%; object-fit: cover; display: block; }
.noticia .meta { font-size: 0.72rem; color: #7A8BA6; margin-bottom: 0.2rem; }
.noticia h4 { margin: 0 0 0.25rem 0; font-size: 0.88rem; line-height: 1.3; color: #1F2A44; }
.noticia p { margin: 0 0 0.4rem 0; font-size: 0.78rem; color: #5B6E8C; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
.noticia a { font-size: 0.78rem; font-weight: 600; text-decoration: none; color: var(--cor); }
.passo { background: #E8F2FD; border: 1px solid #C9DFF6; border-radius: 10px; padding: 1rem 1.1rem; min-height: 125px; }
.passo .num { font-size: 1.6rem; font-weight: 700; color: #3F7FC4; line-height: 1; }
.passo h4 { margin: 0.4rem 0 0.3rem 0; font-size: 1rem; color: #1F3A5F; }
.passo p { margin: 0; font-size: 0.85rem; color: #5B6E8C; }
.secao { margin: 1.6rem 0 0.6rem 0; font-size: 1.1rem; font-weight: 700; color: #1F3A5F; }
.rodape { margin-top: 3rem; padding-top: 0.8rem; border-top: 1px solid #C9DFF6; font-size: 0.78rem; color: #7A8BA6; line-height: 1.5; }
</style>
"""


def aplicar_estilo():
    st.markdown(CSS, unsafe_allow_html=True)


def cabecalho(titulo, frase=FRASE):
    st.markdown(
        f'<div class="hero"><div class="kicker">{html.escape(NOME)}</div>'
        f"<h1>{html.escape(titulo)}</h1><p>{html.escape(frase)}</p></div>",
        unsafe_allow_html=True,
    )


def rodape():
    st.markdown(
        f'<div class="rodape"><b>{html.escape(NOME)}</b> · Projeto de portfólio de Nathalia Soares. '
        "As notícias pertencem aos portais de origem, e cada cartão leva ao texto original. "
        "Comparações geradas por IA podem conter erros: confira sempre na fonte.</div>",
        unsafe_allow_html=True,
    )


def limpar(texto):
    return re.sub(r"<[^>]+>", "", texto).strip()


def formatar_data(timestamp):
    if not timestamp:
        return ""
    return datetime.fromtimestamp(timestamp, FUSO).strftime("%d/%m %H:%M")


def cartao(noticia, cor):
    trecho = limpar(noticia.get("summary", ""))
    imagem = noticia.get("imagem", "")
    foto = ""
    if imagem:
        foto = (
            f'<div class="thumb"><img src="{html.escape(imagem)}" alt="" '
            'loading="lazy" referrerpolicy="no-referrer"></div>'
        )
    data = formatar_data(noticia.get("data", 0))
    meta = f'<div class="meta">{data}</div>' if data else ""
    return (
        f'<div class="noticia" style="--cor:{cor}">'
        f"{foto}{meta}"
        f'<h4>{html.escape(noticia["title"])}</h4>'
        f"<p>{html.escape(trecho)}</p>"
        f'<a href="{html.escape(noticia["link"])}" target="_blank">Ler no portal</a>'
        "</div>"
    )


def mostrar_portal(portal, noticias, cor, quantidade):
    st.markdown(
        f'<div class="portal-titulo" style="background:{cor}">{html.escape(portal)}</div>',
        unsafe_allow_html=True,
    )
    if not noticias:
        st.caption("Nenhuma notícia encontrada.")
    for noticia in noticias[:quantidade]:
        st.markdown(cartao(noticia, cor), unsafe_allow_html=True)