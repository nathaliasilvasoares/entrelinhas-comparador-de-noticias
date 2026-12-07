import html

import streamlit as st

from dados import combina, todas_noticias
from estilo import CORES, cabecalho, cartao, formatar_data, limpar
from noticias import ASSUNTOS, PORTAIS

TODOS = list(PORTAIS)
PASSO = 12

cabecalho("Leia nas entrelinhas", "A mesma notícia, contada de jeitos diferentes. Veja o que cada portal destaca.")

with st.spinner("Carregando notícias..."):
    todas = todas_noticias()

categorias = ["Todas"] + [a.capitalize() for a in ASSUNTOS]
categoria = (
    st.pills("Categoria", categorias, default="Todas", label_visibility="collapsed") or "Todas"
)

if st.session_state.get("inicio_cat") != categoria:
    st.session_state["inicio_cat"] = categoria
    st.session_state["inicio_qtd"] = PASSO


def mais():
    st.session_state["inicio_qtd"] += PASSO


pares = [(nome, n) for nome, itens in todas.items() for n in itens]
if categoria != "Todas":
    pares = [(nome, n) for nome, n in pares if combina(n, categoria)]
pares.sort(key=lambda par: par[1]["data"], reverse=True)

if not pares:
    st.info("Nenhuma notícia nessa categoria agora. Tente outra.")
else:
    destaque = next(((nome, n) for nome, n in pares if n["imagem"]), None)
    if destaque:
        nome, n = destaque
        cor = CORES[TODOS.index(nome) % len(CORES)]
        trecho = limpar(n["summary"])
        if len(trecho) > 220:
            trecho = trecho[:220].rsplit(" ", 1)[0] + "..."
        st.markdown(
            '<div style="display:flex;gap:1.2rem;background:#E8F2FD;border:1px solid #C9DFF6;'
            'border-radius:12px;overflow:hidden;margin:0.5rem 0 1.4rem 0">'
            f'<img src="{html.escape(n["imagem"])}" alt="" referrerpolicy="no-referrer" '
            'style="width:45%;height:280px;object-fit:cover">'
            '<div style="padding:1.2rem 1.2rem 1.2rem 0;align-self:center">'
            f'<div style="font-size:0.75rem;letter-spacing:0.12em;text-transform:uppercase;'
            f'color:{cor};font-weight:700">Destaque · {html.escape(nome)} · {formatar_data(n["data"])}</div>'
            '<h2 style="font-family:Fraunces,Georgia,serif;color:#1F3A5F;margin:0.4rem 0;'
            f'padding:0;font-size:1.6rem;line-height:1.2">{html.escape(n["title"])}</h2>'
            f'<p style="color:#5B6E8C;font-size:0.95rem">{html.escape(trecho)}</p>'
            f'<a href="{html.escape(n["link"])}" target="_blank" '
            f'style="font-weight:600;color:{cor};text-decoration:none">Ler no portal</a>'
            "</div></div>",
            unsafe_allow_html=True,
        )
        pares = [par for par in pares if par[1]["link"] != n["link"]]

    quantidade = st.session_state["inicio_qtd"]
    mostrar = pares[:quantidade]

    for i in range(0, len(mostrar), 3):
        for coluna, (nome, n) in zip(st.columns(3), mostrar[i : i + 3]):
            with coluna:
                st.caption(nome)
                cor = CORES[TODOS.index(nome) % len(CORES)]
                st.markdown(cartao(n, cor), unsafe_allow_html=True)

    st.caption(f"Mostrando {len(mostrar)} de {len(pares)} notícias")
    if len(pares) > quantidade:
        st.button("Ver mais", on_click=mais)

st.markdown('<div class="secao">Como funciona</div>', unsafe_allow_html=True)
PASSOS = [
    ("1", "Escolha", "Um assunto e os portais que você quer comparar."),
    ("2", "Leia", "As notícias de cada portal, lado a lado."),
    ("3", "Compare", "A IA aponta o que é comum e o que é exclusivo."),
]
for coluna, (num, titulo, texto) in zip(st.columns(3), PASSOS):
    coluna.markdown(
        f'<div class="passo"><div class="num">{num}</div><h4>{titulo}</h4><p>{texto}</p></div>',
        unsafe_allow_html=True,
    )

st.write("")
if st.button("Ir para a busca com filtros", type="primary"):
    st.switch_page("paginas/buscar.py")