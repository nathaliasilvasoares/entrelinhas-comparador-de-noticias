import streamlit as st

from agrupar import agrupar
from banco import salvar
from dados import todas_noticias, combina
from estilo import cabecalho, cartao, CORES
from ia import gerar_texto
from noticias import PORTAIS, ASSUNTOS

cabecalho(
    "Comparar com IA",
    "O site encontra o mesmo fato em portais diferentes e a IA mostra o que muda entre eles.",
)

todas = todas_noticias()


def montar(escolhidas):
    partes = []
    for nome, n in escolhidas.items():
        resumo = n.get("summary") or "sem resumo"
        partes.append(f"## {nome}\nTítulo: {n['title']}\nResumo: {resumo}")
    return "\n\n".join(partes)


def pedido_ia(escolhidas):
    return (
        "Você é um analista de mídia. Abaixo estão notícias de portais diferentes.\n"
        "Primeiro diga se elas tratam do mesmo fato ou de fatos diferentes.\n"
        "Depois responda em português, com estas seções:\n"
        "### Resumo\n### O que todos trazem\n### Informações adicionais\n"
        "### Diferenças de enfoque e tom\n"
        "Use SOMENTE o texto fornecido, sem inventar nada.\n\n" + montar(escolhidas)
    )


def comparar_e_mostrar(escolhidas, chave_botao):
    chave = montar(escolhidas)
    if st.button("Comparar com IA", type="primary", key=chave_botao):
        with st.spinner("Comparando as notícias..."):
            try:
                resultado = gerar_texto(pedido_ia(escolhidas))
                if chave not in st.session_state.get("resultados", {}):
                    salvar(escolhidas, resultado)
                st.session_state.setdefault("resultados", {})[chave] = resultado
            except Exception:
                st.error("A IA está ocupada agora. Tente de novo em alguns instantes.")
    texto = st.session_state.get("resultados", {}).get(chave)
    if texto:
        with st.container(border=True):
            st.markdown(texto)
        st.caption("Resultado gerado por IA a partir de títulos e resumos. Confira nos portais originais.")


aba_auto, aba_manual = st.tabs(["Automático", "Escolher manualmente"])

with aba_auto:
    c1, c2 = st.columns([1, 2])
    assunto = c1.selectbox("Assunto", ["Todos"] + list(ASSUNTOS.keys()), key="auto_assunto")
    palavra = c2.text_input("Palavra-chave (opcional)", key="auto_palavra")

    def passa(grupo):
        noticias = list(grupo.values())
        if assunto != "Todos" and not any(combina(n, assunto) for n in noticias):
            return False
        if palavra.strip() and not any(combina(n, palavra.strip()) for n in noticias):
            return False
        return True

    grupos = [g for g in agrupar(todas) if passa(g)]

    if not grupos:
        st.info("Nenhum fato encontrado em mais de um portal com esses filtros. Tente outro assunto.")
    else:
        st.caption(f"{len(grupos)} fatos aparecem em mais de um portal. Mostrando os mais cobertos.")
        for i, grupo in enumerate(grupos[:8]):
            grupo = dict(list(grupo.items())[:4])
            primeiro = next(iter(grupo.values()))
            with st.container(border=True):
                st.markdown(f"**{primeiro['title']}**")
                st.caption("Coberto por: " + ", ".join(grupo.keys()))
                colunas = st.columns(len(grupo))
                for j, (nome, noticia) in enumerate(grupo.items()):
                    with colunas[j]:
                        st.markdown(f"**{nome}**")
                        st.markdown(cartao(noticia, CORES[j % len(CORES)]), unsafe_allow_html=True)
                comparar_e_mostrar(grupo, f"auto_{i}")

with aba_manual:
    TODOS = list(PORTAIS.keys())

    with st.container(border=True):
        m1, m2, m3 = st.columns([1, 2, 1])
        assunto_m = m1.selectbox("Assunto", ["Todos"] + list(ASSUNTOS.keys()), key="cmp_assunto")
        portais = m2.multiselect(
            "Portais para comparar (de 2 a 4)",
            TODOS,
            default=TODOS[:2],
            max_selections=4,
            key="cmp_portais",
        )
        palavra_m = m3.text_input("Palavra-chave (opcional)", key="cmp_palavra")

    def filtrar(itens):
        itens = sorted(itens, key=lambda n: n.get("data") or 0, reverse=True)
        if assunto_m != "Todos":
            itens = [n for n in itens if combina(n, assunto_m)]
        if palavra_m.strip():
            itens = [n for n in itens if combina(n, palavra_m.strip())]
        return itens

    if len(portais) < 2:
        st.info("Escolha pelo menos 2 portais para comparar.")
    else:
        escolhidas = {}
        colunas = st.columns(len(portais))
        for i, nome in enumerate(portais):
            with colunas[i]:
                st.markdown(f"**{nome}**")
                itens = filtrar(list(todas.get(nome, [])))
                if not itens:
                    st.caption("Nenhuma notícia encontrada com esses filtros.")
                    continue
                titulos = [n["title"] for n in itens]
                titulo = st.selectbox(
                    "Notícia", titulos, key=f"cmp_{nome}", label_visibility="collapsed"
                )
                noticia = itens[titulos.index(titulo)]
                escolhidas[nome] = noticia
                st.markdown(cartao(noticia, CORES[i % len(CORES)]), unsafe_allow_html=True)

        if len(escolhidas) < 2:
            st.warning("Preciso de notícias em pelo menos 2 portais. Tente outro assunto ou outros portais.")
        else:
            comparar_e_mostrar(escolhidas, "cmp_botao")