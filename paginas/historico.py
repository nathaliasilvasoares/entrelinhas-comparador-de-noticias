import streamlit as st

from banco import apagar, listar
from estilo import cabecalho

cabecalho(
    "Histórico",
    "Todas as comparações feitas com a IA ficam guardadas aqui.",
)

itens = listar()

if not itens:
    st.info("Ainda não há comparações salvas. Faça uma na página Comparar com IA.")
    st.stop()

busca = st.text_input(
    "Filtrar histórico",
    placeholder="ex.: nome de um portal ou uma palavra do título",
    help="Procura nos portais, nos títulos das notícias e no texto da comparação.",
)

if busca.strip():
    termo = busca.strip().lower()

    def contem(item):
        titulos = " ".join(n["titulo"] for n in item["noticias"])
        return termo in (item["portais"] + " " + titulos + " " + item["resultado"]).lower()

    itens = [i for i in itens if contem(i)]

st.caption(f"{len(itens)} comparações salvas.")

for item in itens:
    primeiro = item["noticias"][0]["titulo"] if item["noticias"] else "Comparação"
    with st.container(border=True):
        st.markdown(f"**{primeiro}**")
        st.caption(f"{item['criado_em']}  |  {item['portais']}")
        with st.expander("Ver comparação"):
            for n in item["noticias"]:
                if n["link"]:
                    st.markdown(f"- **{n['portal']}**: [{n['titulo']}]({n['link']})")
                else:
                    st.markdown(f"- **{n['portal']}**: {n['titulo']}")
            st.markdown(item["resultado"])
        st.button(
            "Apagar",
            key=f"apagar_{item['id']}",
            on_click=apagar,
            args=(item["id"],),
        )