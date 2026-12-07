import streamlit as st

from dados import hora_atualizacao, termos_em_alta, todas_noticias
from estilo import NOME, aplicar_estilo, rodape
from noticias import ASSUNTOS

st.set_page_config(page_title=NOME, layout="wide")
aplicar_estilo()
st.logo("paginas/logo.svg", size="large")

inicio = st.Page("paginas/inicio.py", title="Início", default=True)
buscar = st.Page("paginas/buscar.py", title="Buscar notícias")
comparar = st.Page("paginas/comparar.py", title="Comparar com IA")
historico = st.Page("paginas/historico.py", title="Histórico")

menu = st.navigation([inicio, buscar, comparar, historico])


def ao_pesquisar():
    st.session_state["consulta_pendente"] = st.session_state.get("busca_lateral") or ""
    st.session_state["ir_buscar"] = True


def atualizar():
    st.cache_data.clear()


with st.spinner("Carregando portais..."):
    todas = todas_noticias()
    hora = hora_atualizacao()
    sugestoes = [t.capitalize() for t in termos_em_alta()]
    sugestoes += [a.capitalize() for a in ASSUNTOS if a.capitalize() not in sugestoes]

with st.sidebar.popover("Como usar", icon=":material/help:", use_container_width=True):
    st.markdown(
        "**Início**  \nVeja as notícias de todos os portais misturadas e filtre por assunto.\n\n"
        "**Buscar notícias**  \nPesquise por palavra, escolha assunto, portais e período. "
        "Passe o mouse nos pontos de interrogação para entender cada filtro.\n\n"
        "**Comparar com IA**  \nO site encontra o mesmo fato em portais diferentes. "
        "Clique em Comparar com IA para ver o que todos trazem e o que muda no enfoque.\n\n"
        "**Pesquisa rápida**  \nA caixa da lateral leva você direto aos resultados do tema digitado."
    )

st.sidebar.selectbox(
    ":material/search: Pesquisar",
    options=sugestoes,
    index=None,
    placeholder="Digite ou escolha uma sugestão",
    accept_new_options=True,
    key="busca_lateral",
    on_change=ao_pesquisar,
)

total = sum(len(v) for v in todas.values())
ativos = sum(1 for v in todas.values() if v)
fora = [nome for nome, v in todas.items() if not v]

st.sidebar.divider()
st.sidebar.markdown(
    '<div class="chips">'
    f'<span class="chip" style="--cor:#3F7FC4"><b>{ativos}</b> portais</span>'
    f'<span class="chip" style="--cor:#3F7FC4"><b>{total}</b> notícias</span>'
    "</div>"
    f'<div style="font-size:0.78rem;color:#7A8BA6;margin-bottom:0.6rem">Atualizado às {hora}</div>',
    unsafe_allow_html=True,
)
if fora:
    st.sidebar.caption("Sem resposta agora: " + ", ".join(fora))
st.sidebar.button(
    "Atualizar notícias",
    icon=":material/refresh:",
    on_click=atualizar,
    use_container_width=True,
)

if st.session_state.pop("ir_buscar", False):
    st.switch_page(buscar)

menu.run()
rodape()