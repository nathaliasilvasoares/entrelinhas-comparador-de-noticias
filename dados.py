import calendar
import re
from collections import Counter

import feedparser
import streamlit as st

from noticias import ASSUNTOS, PORTAIS, tem_palavra

PARADAS = set(
    """para como mais mas após apos sobre entre sendo foram será serao seus suas
    pelo pela pelos pelas esse essa esses essas este esta estes estas isso isto
    ainda também tambem quando onde sem até ate depois antes contra desde ficam
    fica deve devem pode podem vai vão tem têm tinha havia nova novo novos novas
    anos dias diz dizem fazer faz muito muitos qual quais seja eles elas nosso
    nossa cada outro outra outros outras todo toda todos todas aqui lá mesmo""".split()
)


def _imagem(n):
    for chave in ("media_content", "media_thumbnail"):
        for m in n.get(chave, []) or []:
            url = m.get("url", "")
            if url.startswith("http"):
                return url
    for link in n.get("links", []) or []:
        if str(link.get("type", "")).startswith("image") and link.get("href", "").startswith("http"):
            return link["href"]
    texto = n.get("summary", "") + " ".join(
        c.get("value", "") for c in (n.get("content", []) or [])
    )
    achou = re.search(r'<img[^>]+src="(http[^"]+)"', texto)
    return achou.group(1) if achou else ""


@st.cache_data(ttl=600, show_spinner=False)
def carregar_feed(url):
    try:
        feed = feedparser.parse(url)
    except Exception:
        return []
    itens = []
    for n in feed.entries:
        if not n.get("title") or not n.get("link"):
            continue
        data = n.get("published_parsed") or n.get("updated_parsed")
        itens.append(
            {
                "title": n.get("title", ""),
                "link": n.get("link", ""),
                "summary": n.get("summary", ""),
                "imagem": _imagem(n),
                "data": calendar.timegm(data) if data else 0,
            }
        )
    return itens


def todas_noticias():
    return {nome: carregar_feed(url) for nome, url in PORTAIS.items()}


@st.cache_data(ttl=600, show_spinner=False)
def termos_em_alta(quantidade=12):
    contagem = Counter()
    for itens in todas_noticias().values():
        for item in itens:
            palavras = set(re.findall(r"[a-zà-ú0-9]{4,}", item["title"].lower()))
            contagem.update(p for p in palavras if p not in PARADAS and not p.isdigit())
    return [p for p, c in contagem.most_common(quantidade) if c >= 2]


def combina(item, consulta):
    texto = (item["title"] + " " + re.sub(r"<[^>]+>", "", item["summary"])).lower()
    chave = consulta.lower().strip()
    if chave in ASSUNTOS:
        return tem_palavra(texto, ASSUNTOS[chave])
    return chave in texto



@st.cache_data(ttl=600, show_spinner=False)
def hora_atualizacao():
    from datetime import datetime, timedelta, timezone

    return datetime.now(timezone(timedelta(hours=-3))).strftime("%H:%M")