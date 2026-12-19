# Data Pilot

Painel interativo de análise de vendas em Python construído com Streamlit e Plotly, integrado a um chat com IA via OpenRouter utilizando Tool Calling.

A arquitetura segue o princípio de separação entre cálculo e linguagem: o Python executa todas as métricas sobre os dados reais e o modelo de linguagem apenas seleciona a ferramenta adequada e apresenta a resposta em português.

## Estrutura do Projeto

```text
data-pilot/
├── .streamlit/
│   └── config.toml            # Configuração do tema dark minimalista
├── data/
│   └── sales.csv              # Dataset bruto (com sujeiras intencionais)
├── data_processed/
│   └── sales_clean.csv        # Dataset limpo (separador ';' e decimal ',')
├── scripts/
│   └── gerar_dataset.py       # Gerador da base sintética de vendas
├── src/
│   ├── preprocess.py          # Limpeza e transformação de dados com Pandas
│   ├── metrics.py             # Funções de cálculo das métricas de negócio
│   └── agent.py               # Agente de chat via OpenRouter com Tool Calling
├── app.py                     # Aplicação Streamlit (Painel e Chat)
├── .env.example               # Modelo de variáveis de ambiente
├── .gitignore                 # Arquivos ignorados pelo Git
├── requirements.txt           # Dependências do projeto
└── README.md
```

## Origem dos Dados

A base é gerada sinteticamente por `scripts/gerar_dataset.py`, simulando 10.000 pedidos de uma loja de moda ao longo de 2025 (6 categorias, 5 canais de venda, 800 clientes e 58 cidades brasileiras). O arquivo bruto inclui inconsistências intencionais (preços nulos, datas inválidas, espaços extras em categorias e registros duplicados), tratadas pelo pipeline em `src/preprocess.py`.

## Instalação e Execução

1. Clone o repositório e acesse a pasta do projeto:
   ```bash
   git clone <url-do-repositorio>
   cd data-pilot
   ```

2. Crie e ative o ambiente virtual:
   ```bash
   python -m venv .venv
   # Windows (PowerShell)
   .\.venv\Scripts\Activate.ps1
   # Linux/macOS
   source .venv/bin/activate
   ```

3. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```

4. Configure o arquivo `.env`:
   - Copie `.env.example` para `.env`.
   - Gere uma chave gratuita em [openrouter.ai](https://openrouter.ai/) e preencha o arquivo:
     ```env
     OPENROUTER_API_KEY=sk-or-v1-sua-chave-aqui
     OPENROUTER_MODEL=openrouter/free
     ```

5. (Opcional) Execute o pré-processamento para gerar novamente o CSV limpo:
   ```bash
   python src/preprocess.py
   ```

6. Inicie a aplicação:
   ```bash
   streamlit run app.py
   ```

## Ferramentas do Agente

As funções de `src/metrics.py` expostas ao modelo de linguagem em `src/agent.py`:

| Ferramenta | Descrição | Parâmetros |
| :--- | :--- | :--- |
| `receita_total` | Receita total de pedidos concluídos | — |
| `total_pedidos` | Quantidade de pedidos concluídos distintos | — |
| `produtos_vendidos` | Total de unidades vendidas em pedidos concluídos | — |
| `ticket_medio` | Valor médio por pedido concluído | — |
| `clientes_unicos` | Quantidade de clientes distintos com pedidos concluídos | — |
| `taxa_cancelamento` | Percentual de pedidos cancelados sobre o total | — |
| `receita_por_mes` | Receita mensal de pedidos concluídos | — |
| `receita_media_por_cliente` | Receita média gerada por cliente único | — |
| `top_cidades` | Ranking das cidades com maior receita | `n` (opcional, padrão `5`) |
| `receita_por_periodo` | Receita e pedidos concluídos em um intervalo de datas | `data_inicio`, `data_fim` (`YYYY-MM-DD`) |

## Melhorias Implementadas

- **Nova métrica:** `receita_media_por_cliente`, exibida no painel e disponível como ferramenta no chat.
- **Novo gráfico:** ranking das 5 cidades com maior receita em barras horizontais, também consultável pelo chat via `top_cidades`.
- **Ferramenta com parâmetros:** `receita_por_periodo`, permitindo consultas por intervalo de datas em linguagem natural.
