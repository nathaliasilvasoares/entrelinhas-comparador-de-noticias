# Entrelinhas

**Site no ar:** [https://entrelinhas-comparador-de-noticias-g7nzezgybnydz7hbpg3puc.streamlit.app/comparar](https://entrelinhas-comparador-de-noticias-g7nzezgybnydz7hbpg3puc.streamlit.app/comparar)

Comparador de notícias com IA. O Entrelinhas lê as notícias de 19 portais brasileiros e internacionais, encontra o mesmo fato noticiado em portais diferentes e usa o Google Gemini para mostrar o que todos trazem, o que só um portal traz e como o tom muda de um para o outro.

## Prévia

![Página inicial](imagens/inicio.png)

![Comparação automática: o mesmo fato em portais diferentes](imagens/comparar.png)

![Resultado da comparação feita pela IA](imagens/comparar-resultado.png)

![Histórico de comparações](imagens/historico.png)

## Funcionalidades

- **Início**: notícias de todos os portais misturadas, com filtro por assunto.
- **Buscar notícias**: filtros por assunto, portal, período e palavra-chave, com visualização em lista, lado a lado ou em abas.
- **Comparar com IA**: o site agrupa automaticamente as notícias parecidas de portais diferentes, e a IA compara em seções (resumo, o que todos trazem, informações adicionais e diferenças de enfoque e tom). Também há o modo manual.
- **Histórico**: cada comparação feita é guardada em um banco de dados SQLite e pode ser consultada ou apagada.
- **API REST** (FastAPI) com endpoints de portais, assuntos, notícias, fatos e histórico.

## Tecnologias

Python, Streamlit, feedparser, Google Gemini (google-genai), SQLite, FastAPI, Uvicorn e Docker.

## Como rodar no seu computador

1. Crie e ative um ambiente virtual:

```
python -m venv .venv
.venv\Scripts\Activate.ps1
```

2. Instale as dependências:

```
pip install -r requirements.txt
```

3. Crie uma chave gratuita no Google AI Studio e guarde na variável de ambiente `GEMINI_API_KEY` (a chave nunca deve ser escrita no código). No Windows:

```
setx GEMINI_API_KEY "sua-chave-aqui"
```

Feche e abra o terminal depois desse comando.

4. Rode o site:

```
streamlit run app.py
```

5. Para rodar a API (em outro terminal):

```
uvicorn api:app --reload --port 8000
```

A documentação interativa fica em `http://127.0.0.1:8000/docs`.

## Docker

O projeto inclui `Dockerfile` e `docker-compose.yml` para subir o site (porta 8501) e a API (porta 8000) juntos:

```
docker compose up --build
```

## Estrutura do projeto

- `app.py`: ponto de entrada do site, menu e barra lateral
- `paginas/`: páginas do site (início, buscar, comparar, histórico)
- `noticias.py`: portais (feeds RSS) e assuntos
- `dados.py`: leitura dos feeds e filtros
- `agrupar.py`: agrupamento de notícias do mesmo fato
- `ia.py`: chamada ao Gemini com tentativas e modelo reserva
- `banco.py`: histórico em SQLite
- `api.py`: API FastAPI

## Observações

- A IA lê apenas o título e o resumo de cada notícia, não o texto completo, e pode errar. Confira sempre nos portais originais.
- Projeto de estudo. O conteúdo das notícias pertence aos respectivos portais e é lido pelos feeds RSS públicos.

## Autora

Nathalia Silva. LinkedIn: [linkedin.com/in/nathaliasilvasoares](https://www.linkedin.com/in/nathaliasilvasoares)