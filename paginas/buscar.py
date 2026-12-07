import html
import time

import streamlit as st

from dados import combina, termos_em_alta, todas_noticias
from estilo import CORES, cabecalho, cartao, limpar
from noticias import ASSUNTOS, PORTAIS

TODOS = list(PORTAIS)
NOMES_ASSUNTOS = [a.capitalize() for a in ASSUNTOS]
TODOS_ASSUNTOS = "Todos os assuntos"
LIMITE_LISTA = 60
PERIODOS = {
    "Todo o período": 0,
    "Últimas 6 horas": 6,
    "Últimas 24 horas": 24,
    "Últimos 3 dias": 72,
}

# mantém os valores dos filtros guardados ao trocar de página
if "consulta_pendente" in st.session_state:
    st.session_state["consulta"] = st.session_state.pop("consulta_pendente")
st.session_state["consulta"] = st.session_state.get("consulta", "")
st.session_state["assunto_sel"] = st.session_state.get("assunto_sel", TODOS_ASSUNTOS)

cabecalho(
    "Buscar notícias",
    "Pesquise um tema, filtre por assunto, portal e período e leia tudo em um só lugar.",
)


def definir(chave, valor):
    st.session_state[chave] = valor


def botoes(titulo, opcoes, chave, prefixo, por_linha):
    st.markdown(f'<div class="secao">{html.escape(titulo)}</div>', unsafe_allow_html=True)
    for i in range(0, len(opcoes), por_linha):
        for coluna, opcao in zip(st.columns(por_linha), opcoes[i : i + por_linha]):
            coluna.button(
                opcao,
                key=f"{prefixo}{opcao}",
                on_click=definir,
                args=(chave, opcao),
                use_container_width=True,
            )


with st.spinner("Carregando portais..."):
    todas = todas_noticias()
    termos = [t.capitalize() for t in termos_em_alta()]

with st.expander("Sugestões rápidas: assuntos e termos em alta", expanded=True):
    botoes("Assuntos", NOMES_ASSUNTOS, "assunto_sel", "ass_", 5)
    if termos:
        botoes("Em alta nas manchetes", termos, "consulta", "alta_", 6)

with st.container(border=True):
    c1, c2 = st.columns([1, 2])
    assunto = c1.selectbox(
        "Assunto",
        [TODOS_ASSUNTOS] + NOMES_ASSUNTOS,
        key="assunto_sel",
        help="Mostra só notícias do tema escolhido. O site reconhece o tema por palavras no título e no resumo.",
    )
    portais = c2.multiselect(
        "Portais",
        TODOS,
        placeholder="Todos os portais",
        help="Escolha os portais que quer ler. Deixe vazio para ver todos.",
    )
    c3, c4, c5, c6 = st.columns([2, 1.3, 1.3, 1.4])
    palavra = c3.text_input(
        "Palavra-chave",
        key="consulta",
        placeholder="ex.: dólar, chuva, Lula",
        help="Procura a palavra no título e no resumo. A pesquisa da lateral esquerda usa este mesmo campo.",
    )
    periodo = c4.selectbox(
        "Período",
        list(PERIODOS),
        help="Mostra só o que foi publicado dentro do período escolhido.",
    )
    ordem = c5.selectbox(
        "Ordenar por",
        ["Mais recentes", "Ordem do portal"],
        help="Mais recentes coloca as novas primeiro. Ordem do portal mantém a ordem original do site.",
    )
    com_imagem = c6.toggle("Só com imagem", help="Esconde as notícias que não têm foto.")

modo = st.radio(
    "Como ver",
    ["Lista", "Lado a lado", "Em abas"],
    horizontal=True,
    help="Lista: tudo misturado. Lado a lado: uma coluna por portal (até 4). Em abas: uma aba por portal.",
)

selecionados = portais or TODOS
if modo == "Lado a lado" and len(selecionados) > 4:
    st.caption("No modo lado a lado mostramos até 4 portais. Escolha quais na caixa Portais, ou use Lista.")
    selecionados = selecionados[:4]

agora = time.time()
limite = PERIODOS[periodo] * 3600


def passa(n):
    if assunto != TODOS_ASSUNTOS and not combina(n, assunto):
        return False
    if palavra.strip() and not combina(n, palavra.strip()):
        return False
    if limite and (not n["data"] or agora - n["data"] > limite):
        return False
    if com_imagem and not n["imagem"]:
        return False
    return True


resultado = {p: [n for n in todas.get(p, []) if passa(n)] for p in selecionados}
if ordem == "Mais recentes":
    resultado = {
        p: sorted(lista, key=lambda n: n["data"] or 0, reverse=True)
        for p, lista in resultado.items()
    }

cores = {p: CORES[TODOS.index(p) % len(CORES)] for p in selecionados}
total = sum(len(lista) for lista in resultado.values())

chips = f'<span class="chip" style="--cor:#1F3A5F"><b>{total}</b> notícias</span>'
for p, lista in resultado.items():
    if lista:
        chips += f'<span class="chip" style="--cor:{cores[p]}">{html.escape(p)} · <b>{len(lista)}</b></span>'
st.markdown(f'<div class="chips">{chips}</div>', unsafe_allow_html=True)

if total == 0:
    st.info("Nenhuma notícia com esses filtros. Tente ampliar o período ou tirar a palavra-chave.")
    st.stop()


def grade(pares):
    for i in range(0, len(pares), 3):
        for coluna, (nome, n) in zip(st.columns(3), pares[i : i + 3]):
            with coluna:
                st.caption(nome)
                st.markdown(cartao(n, cores[nome]), unsafe_allow_html=True)


if modo == "Lado a lado":
    for coluna, (p, lista) in zip(st.columns(len(resultado)), resultado.items()):
        with coluna:
            st.markdown(
                f'<div class="portal-titulo" style="background:{cores[p]}">{html.escape(p)}</div>',
                unsafe_allow_html=True,
            )
            with st.container(height=720, border=False):
                if not lista:
                    st.caption("Nenhuma notícia com esses filtros.")
                for n in lista:
                    st.markdown(cartao(n, cores[p]), unsafe_allow_html=True)
elif modo == "Em abas":
    com_noticias = {p: lista for p, lista in resultado.items() if lista}
    for aba, (p, lista) in zip(st.tabs(list(com_noticias)), com_noticias.items()):
        with aba:
            grade([(p, n) for n in lista])
else:
    pares = [(p, n) for p, lista in resultado.items() for n in lista]
    if ordem == "Mais recentes":
        pares.sort(key=lambda par: par[1]["data"] or 0, reverse=True)
    if len(pares) > LIMITE_LISTA:
        st.caption(f"Mostrando {LIMITE_LISTA} de {len(pares)} notícias. Use os filtros para refinar.")
    grade(pares[:LIMITE_LISTA])