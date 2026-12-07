import html

import streamlit as st

from dados import combina, termos_em_alta, todas_noticias
from estilo import CORES, cabecalho, cartao, mostrar_portal
from noticias import ASSUNTOS, PORTAIS

TODOS = list(PORTAIS)
consulta = (st.session_state.get("consulta") or "").strip()

cabecalho("Pesquisa", "Explore o que os portais estão publicando agora.")


def definir(valor):
    st.session_state["consulta"] = valor


def botoes(titulo, opcoes, prefixo, por_linha=6):
    st.markdown(f'<div class="secao">{html.escape(titulo)}</div>', unsafe_allow_html=True)
    for i in range(0, len(opcoes), por_linha):
        for coluna, opcao in zip(st.columns(por_linha), opcoes[i : i + por_linha]):
            coluna.button(
                opcao,
                key=f"{prefixo}{opcao}",
                on_click=definir,
                args=(opcao,),
                use_container_width=True,
            )


with st.spinner("Carregando portais..."):
    noticias = todas_noticias()
    termos = [t.capitalize() for t in termos_em_alta()]

if termos:
    botoes("Em alta nas manchetes", termos, "alta_")
botoes("Assuntos", [a.capitalize() for a in ASSUNTOS], "ass_", 5)

st.divider()

if consulta:
    st.markdown(
        f'<div class="secao">Resultados para: {html.escape(consulta)}</div>',
        unsafe_allow_html=True,
    )
    st.button("Limpar pesquisa", on_click=definir, args=("",))

    achadas = {
        nome: [n for n in itens if combina(n, consulta)] for nome, itens in noticias.items()
    }
    achadas = {nome: lista for nome, lista in achadas.items() if lista}

    if not achadas:
        st.info("Nada encontrado nas notícias recentes. Tente uma das sugestões acima.")
    else:
        total = sum(len(lista) for lista in achadas.values())
        chips = f'<span class="chip" style="--cor:#1F3A5F"><b>{total}</b> resultados</span>'
        for nome, lista in achadas.items():
            chips += f'<span class="chip" style="--cor:#3F7FC4">{html.escape(nome)} · <b>{len(lista)}</b></span>'
        st.markdown(f'<div class="chips">{chips}</div>', unsafe_allow_html=True)

        nomes = list(achadas)
        for i in range(0, len(nomes), 3):
            for coluna, nome in zip(st.columns(3), nomes[i : i + 3]):
                with coluna:
                    cor = CORES[TODOS.index(nome) % len(CORES)]
                    mostrar_portal(nome, achadas[nome], cor, 4)
else:
    st.markdown('<div class="secao">Últimas notícias</div>', unsafe_allow_html=True)
    recentes = sorted(
        [(nome, n) for nome, itens in noticias.items() for n in itens],
        key=lambda par: par[1]["data"],
        reverse=True,
    )[:9]
    for i in range(0, len(recentes), 3):
        for coluna, (nome, n) in zip(st.columns(3), recentes[i : i + 3]):
            with coluna:
                st.caption(nome)
                cor = CORES[TODOS.index(nome) % len(CORES)]
                st.markdown(cartao(n, cor), unsafe_allow_html=True)