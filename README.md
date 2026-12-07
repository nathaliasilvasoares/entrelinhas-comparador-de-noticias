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

## Como funciona

1. **Coleta**: o site lê os feeds RSS públicos dos 19 portais (`noticias.py` e `dados.py`). As notícias ficam em cache por 10 minutos para o site carregar rápido.
2. **Agrupamento**: para encontrar o mesmo fato em portais diferentes, o `agrupar.py` tira os acentos dos títulos e ignora palavras curtas e muito comuns ("para", "sobre", "após"...). Duas notícias são consideradas do mesmo fato quando os títulos têm **pelo menos 2 palavras importantes em comum** e essas palavras somam **pelo menos 25% do total** das duas (índice de Jaccard). Cada grupo tem no máximo uma notícia por portal.
3. **Comparação**: o título e o resumo de cada notícia do grupo vão para o Gemini com instruções para usar somente o que está escrito e não inventar fatos. Se o modelo estiver sobrecarregado, o `ia.py` tenta de novo com espera e usa um modelo reserva.
4. **Histórico**: o resultado é salvo no SQLite (`banco.py`) e aparece na página Histórico.

## Tecnologias

Python, Streamlit, feedparser, Google Gemini (google-genai), SQLite, FastAPI, Uvicorn e Docker.

## Como rodar no seu computador

### 1. Crie e ative um ambiente virtual

Windows (PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

Linux e macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Instale as dependências

```bash
pip install -r requirements.txt
```

### 3. Configure a chave do Gemini

Crie uma chave gratuita no [Google AI Studio](https://aistudio.google.com/apikey). A chave nunca deve ser escrita no código nem enviada ao GitHub. Escolha **uma** das opções:

**Opção A: arquivo de segredos do Streamlit** (funciona em qualquer sistema). Crie o arquivo `.streamlit/secrets.toml`, que já está no `.gitignore`:

```toml
GEMINI_API_KEY = "sua-chave-aqui"
```

**Opção B: variável de ambiente.** No Windows:

```powershell
setx GEMINI_API_KEY "sua-chave-aqui"
```

Feche e abra o terminal depois desse comando.

No Linux e macOS (vale para o terminal atual; para ficar permanente, adicione a linha ao `~/.bashrc` ou ao `~/.zshrc`):

```bash
export GEMINI_API_KEY="sua-chave-aqui"
```

> A API (`api.py`) e o script de terminal (`comparador.py`) leem só a variável de ambiente, então para eles use a opção B.

### 4. Rode o site

```bash
streamlit run app.py
```

O site abre em `http://localhost:8501`.

### 5. Rode a API (opcional, em outro terminal)

```bash
uvicorn api:app --reload --port 8000
```

A documentação interativa fica em `http://127.0.0.1:8000/docs`.

## Publicar no Streamlit Community Cloud

1. Em [share.streamlit.io](https://share.streamlit.io), crie um app apontando para este repositório, com `app.py` como arquivo principal.
2. Em **Settings → Secrets**, cole:

```toml
GEMINI_API_KEY = "sua-chave-aqui"
```

## Docker

O projeto inclui `Dockerfile` e `docker-compose.yml` para subir o site (porta 8501) e a API (porta 8000) juntos, com o histórico guardado em um volume compartilhado.

Antes, defina a variável `GEMINI_API_KEY` no terminal (veja o passo 3, opção B) ou crie um arquivo `.env` na raiz do projeto com `GEMINI_API_KEY=sua-chave-aqui` (ele já está no `.gitignore`). Depois:

```bash
docker compose up --build
```

## Estrutura do projeto

| Arquivo | O que faz |
| --- | --- |
| `app.py` | Ponto de entrada do site: menu, barra lateral e pesquisa rápida |
| `paginas/` | Páginas do site (início, buscar, comparar, histórico) e o logo |
| `estilo.py` | Cores, CSS, cartões de notícia e rodapé |
| `noticias.py` | Lista de portais (feeds RSS) e palavras de cada assunto |
| `dados.py` | Leitura dos feeds com cache, imagens, termos em alta e filtros |
| `agrupar.py` | Agrupamento de notícias do mesmo fato |
| `ia.py` | Chamada ao Gemini com novas tentativas e modelo reserva |
| `banco.py` | Histórico em SQLite |
| `api.py` | API REST com FastAPI |
| `comparador.py` | Versão de terminal: escolhe um assunto e compara pelo terminal |
| `testar_feeds.py` | Script de apoio para testar se os feeds RSS estão respondendo |
| `Dockerfile`, `docker-compose.yml` | Execução com Docker |

## Observações

- A IA lê apenas o título e o resumo de cada notícia, não o texto completo, e pode errar. Confira sempre nos portais originais.
- O agrupamento compara palavras dos títulos, não o sentido. Às vezes junta notícias diferentes que usam as mesmas palavras, ou deixa de juntar o mesmo fato quando os títulos são escritos de outro jeito.
- No site publicado, o histórico é **compartilhado entre todos os visitantes** (qualquer pessoa pode ver e apagar itens) e é **apagado quando o servidor reinicia**, porque o Streamlit Cloud não guarda arquivos de forma permanente.
- Alguns portais podem ficar fora do ar ou mudar o endereço do feed. O site mostra na barra lateral quais não responderam.
- Projeto de estudo. O conteúdo das notícias pertence aos respectivos portais e é lido pelos feeds RSS públicos.

## Autora

Nathalia Silva. LinkedIn: [linkedin.com/in/nathaliasilvasoares](https://www.linkedin.com/in/nathaliasilvasoares)
