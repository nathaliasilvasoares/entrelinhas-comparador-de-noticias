import feedparser

CANDIDATOS = {
    "Tecnoblog": "https://tecnoblog.net/feed/",
    "Olhar Digital": "https://olhardigital.com.br/feed/",
    "Canaltech": "https://canaltech.com.br/rss/",
    "TecMundo": "https://rss.tecmundo.com.br/feed",
    "Agencia Brasil": "https://agenciabrasil.ebc.com.br/rss/ultimasnoticias/feed.xml",
    "DW Portugues": "https://rss.dw.com/xml/rss-br-all",
    "Euronews Portugues": "https://pt.euronews.com/rss",
    "RFI Portugues": "https://www.rfi.fr/br/rss",
    "Folha": "https://feeds.folha.uol.com.br/emcimadahora/rss091.xml",
    "UOL": "https://rss.uol.com.br/feed/noticias.xml",
    "Exame": "https://exame.com/feed/",
    "InfoMoney": "https://www.infomoney.com.br/feed/",
    "Metropoles": "https://www.metropoles.com/feed",
    "Jornal da USP": "https://jornal.usp.br/feed/",
}

for nome, url in CANDIDATOS.items():
    try:
        feed = feedparser.parse(url, agent="Mozilla/5.0")
        qtd = len(feed.entries)
        status = getattr(feed, "status", "?")
        marca = "OK    " if qtd else "FALHOU"
        print(marca, nome, "| status", status, "|", qtd, "noticias")
    except Exception as erro:
        print("FALHOU", nome, erro)