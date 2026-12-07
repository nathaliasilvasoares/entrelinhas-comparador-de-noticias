import re

import feedparser

PORTAIS = {
    "g1": "https://g1.globo.com/rss/g1/",
    "Estadão": "https://www.estadao.com.br/arc/outboundfeeds/feeds/rss/sections/brasil/",
    "CNN Brasil": "https://www.cnnbrasil.com.br/feed/",
    "Poder360": "https://www.poder360.com.br/feed",
    "Intercept Brasil": "https://www.intercept.com.br/feed/",
    "BBC Brasil": "https://feeds.bbci.co.uk/portuguese/rss.xml",
    "CNN Portugal": "https://cnnportugal.iol.pt/rss.xml",
        "Tecnoblog": "https://tecnoblog.net/feed/",
    "Olhar Digital": "https://olhardigital.com.br/feed/",
    "Canaltech": "https://canaltech.com.br/rss/",
    "TecMundo": "https://rss.tecmundo.com.br/feed",
    "Agência Brasil": "https://agenciabrasil.ebc.com.br/rss/ultimasnoticias/feed.xml",
    "DW Português": "https://rss.dw.com/xml/rss-br-all",
    "Euronews Português": "https://pt.euronews.com/rss",
    "RFI Português": "https://www.rfi.fr/br/rss",
    "Folha": "https://feeds.folha.uol.com.br/emcimadahora/rss091.xml",
    "Exame": "https://exame.com/feed/",
    "InfoMoney": "https://www.infomoney.com.br/feed/",
    "Jornal da USP": "https://jornal.usp.br/feed/",
}

ASSUNTOS = {
    "polícia": ["polícia", "policial", "preso", "prisão", "operação", "crime", "homicídio", "assalto"],
    "economia": ["economia", "inflação", "dólar", "juros", "pib", "selic", "mercado", "imposto"],
    "saúde": ["saúde", "hospital", "vacina", "doença", "sus", "médico", "dengue", "câncer"],
    "eleição": ["eleição", "eleições", "eleitoral", "candidato", "voto", "tse", "campanha"],
    "tecnologia": ["tecnologia", "aplicativo", "celular", "internet", "software", "digital", "cibernético"],
    "clima": ["clima", "chuva", "temperatura", "calor", "frio", "tempestade", "seca", "enchente", "ciclone"],
    "educação": ["educação", "escola", "universidade", "enem", "professor", "alunos", "estudantes", "ensino"],
    "pets": ["pet", "pets", "cachorro", "gato", "cão", "veterinário"],
    "inteligência artificial": ["inteligência artificial", "ia", "chatgpt", "gemini", "openai", "algoritmo"],
    "ciência": ["ciência", "cientista", "pesquisa", "estudo", "descoberta", "nasa", "astronomia"],
}


def tem_palavra(texto, palavras):
    for palavra in palavras:
        if re.search(r"\b" + re.escape(palavra) + r"\b", texto):
            return True
    return False


def buscar_noticias(assunto):
    palavras = ASSUNTOS[assunto]
    resultado = {}
    for nome, url in PORTAIS.items():
        feed = feedparser.parse(url)
        achadas = []
        for noticia in feed.entries:
            texto = (noticia.title + " " + noticia.get("summary", "")).lower()
            if tem_palavra(texto, palavras):
                achadas.append(noticia)
        resultado[nome] = achadas
    return resultado


def escolher_assunto():
    nomes = list(ASSUNTOS)
    print("Assuntos disponíveis:")
    for i, nome in enumerate(nomes, 1):
        print(f"{i}. {nome}")
    while True:
        escolha = input("Digite o número do assunto: ").strip()
        if escolha.isdigit() and 1 <= int(escolha) <= len(nomes):
            return nomes[int(escolha) - 1]
        print("Número inválido, tente de novo.")


if __name__ == "__main__":
    assunto = escolher_assunto()
    resultado = buscar_noticias(assunto)
    for nome, noticias in resultado.items():
        print(f"\n{nome}: {len(noticias)} notícias sobre '{assunto}'")
        for noticia in noticias[:3]:
            print("-", noticia.title)