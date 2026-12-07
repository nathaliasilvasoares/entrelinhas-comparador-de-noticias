import re
import time

from google import genai

from noticias import buscar_noticias, escolher_assunto

MODELOS = ["gemini-3.1-flash-lite", "gemini-3.5-flash"]
ESPERAS = [0, 10, 30]  # segundos de espera antes de cada rodada
client = genai.Client()  # lê a chave da variável GEMINI_API_KEY


def limpar(html):
    return re.sub(r"<[^>]+>", "", html).strip()


def montar_material(resultado, limite=3):
    partes = []
    for portal, noticias in resultado.items():
        if not noticias:
            continue
        partes.append(f"## {portal}")
        for noticia in noticias[:limite]:
            trecho = limpar(noticia.get("summary", ""))
            partes.append(f"- Título: {noticia.title}\n  Trecho: {trecho}")
    return "\n".join(partes)


def erro_temporario(erro):
    texto = str(erro)
    return any(c in texto for c in ["503", "429", "404", "UNAVAILABLE", "NOT_FOUND"])


def comparar(assunto, material):
    pedido = f"""Você é um analista de mídia. Abaixo estão notícias sobre o assunto "{assunto}", vindas de portais diferentes.
Compare como cada portal cobre o tema, usando SOMENTE o que está escrito abaixo. Não invente fatos.

Responda em português, com estas seções:
1. O que os portais têm em comum
2. O que só alguns portais trazem (diga qual portal)
3. Diferenças de enfoque ou de tom

Se não houver dados suficientes para alguma seção, diga isso.

{material}"""

    ultimo_erro = None
    for espera in ESPERAS:
        if espera:
            print(f"Esperando {espera} segundos para tentar de novo...")
            time.sleep(espera)
        for modelo in MODELOS:
            try:
                print(f"Tentando o modelo {modelo}...")
                resposta = client.models.generate_content(model=modelo, contents=pedido)
                return resposta.text
            except Exception as erro:
                print(f"  não deu: {str(erro)[:90]}")
                if not erro_temporario(erro):
                    raise
                ultimo_erro = erro
    raise ultimo_erro


if __name__ == "__main__":
    assunto = escolher_assunto()
    resultado = buscar_noticias(assunto)
    material = montar_material(resultado)
    if not material:
        print("Nenhuma notícia encontrada sobre esse assunto agora. Tente outro!")
    else:
        print("\nComparando as notícias com a IA...\n")
        try:
            print(comparar(assunto, material))
        except Exception as erro:
            print("\nErro final ao falar com o Gemini:")
            print(erro)