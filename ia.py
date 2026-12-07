import os
import time

import streamlit as st
from google import genai

MODELOS = ["gemini-3.1-flash-lite", "gemini-3.5-flash"]
ESPERAS = [0, 8, 20]


def _chave():
    # no servidor, a chave vem do cofre (secrets); no seu computador, da variável do Windows
    try:
        return st.secrets["GEMINI_API_KEY"]
    except Exception:
        return os.environ.get("GEMINI_API_KEY")


client = genai.Client(api_key=_chave())


def _temporario(erro):
    texto = str(erro)
    return any(c in texto for c in ["503", "429", "404", "UNAVAILABLE", "NOT_FOUND"])


@st.cache_data(ttl=3600, show_spinner=False)
def gerar_texto(pedido):
    ultimo = None
    for espera in ESPERAS:
        if espera:
            time.sleep(espera)
        for modelo in MODELOS:
            try:
                return client.models.generate_content(model=modelo, contents=pedido).text
            except Exception as erro:
                if not _temporario(erro):
                    raise
                ultimo = erro
    raise ultimo