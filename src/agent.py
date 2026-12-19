import json
import os
import pandas as pd
from dotenv import load_dotenv
from openai import OpenAI

from src.metrics import (
    clientes_unicos,
    produtos_vendidos,
    receita_media_por_cliente,
    receita_por_mes,
    receita_por_periodo,
    receita_total,
    taxa_cancelamento,
    ticket_medio,
    top_cidades,
    total_pedidos,
)

load_dotenv()

SYSTEM_PROMPT = (
    "Você é o Data Pilot, um assistente de análise de vendas em português. "
    "SEMPRE use as ferramentas disponíveis para consultar os números reais dos dados. "
    "Nunca invente ou estime valores. Responda de forma clara, objetiva e amigável, "
    "formatando valores monetários em reais (R$)."
)

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "receita_total",
            "description": "Retorna a receita total (faturamento) de todos os pedidos concluídos em reais.",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "total_pedidos",
            "description": "Retorna a quantidade total de pedidos concluídos distintos.",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "produtos_vendidos",
            "description": "Retorna a quantidade total de unidades/itens vendidos em pedidos concluídos.",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "ticket_medio",
            "description": "Retorna o ticket médio (valor médio gasto por pedido concluído) em reais.",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "clientes_unicos",
            "description": "Retorna a quantidade de clientes únicos (distintos) que tiveram pedidos concluídos.",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "taxa_cancelamento",
            "description": "Retorna o percentual (%) de pedidos cancelados sobre o total de pedidos.",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "receita_por_mes",
            "description": "Retorna a tabela de receita total por mês (formato YYYY-MM) dos pedidos concluídos.",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "receita_media_por_cliente",
            "description": "Retorna a receita média gerada por cada cliente único em pedidos concluídos, em reais.",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "top_cidades",
            "description": "Retorna o ranking das cidades que mais geraram receita em pedidos concluídos.",
            "parameters": {
                "type": "object",
                "properties": {
                    "n": {
                        "type": "integer",
                        "description": "Quantidade de cidades no ranking (padrão: 5).",
                    }
                },
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "receita_por_periodo",
            "description": "Calcula a receita total e a quantidade de pedidos concluídos entre duas datas específicas.",
            "parameters": {
                "type": "object",
                "properties": {
                    "data_inicio": {
                        "type": "string",
                        "description": "Data inicial no formato YYYY-MM-DD (ex: 2025-01-01).",
                    },
                    "data_fim": {
                        "type": "string",
                        "description": "Data final no formato YYYY-MM-DD (ex: 2025-03-31).",
                    },
                },
                "required": ["data_inicio", "data_fim"],
            },
        },
    },
]


def executar_ferramenta(nome: str, dados: pd.DataFrame, argumentos: dict | None = None) -> str:
    """Executa a função de métrica escolhida pelo modelo e devolve o resultado em JSON."""
    args = argumentos or {}

    if nome == "receita_total":
        resultado = {"receita_total": round(receita_total(dados), 2)}
    elif nome == "total_pedidos":
        resultado = {"total_pedidos": total_pedidos(dados)}
    elif nome == "produtos_vendidos":
        resultado = {"produtos_vendidos": produtos_vendidos(dados)}
    elif nome == "ticket_medio":
        resultado = {"ticket_medio": round(ticket_medio(dados), 2)}
    elif nome == "clientes_unicos":
        resultado = {"clientes_unicos": clientes_unicos(dados)}
    elif nome == "taxa_cancelamento":
        resultado = {"taxa_cancelamento_percentual": round(taxa_cancelamento(dados), 2)}
    elif nome == "receita_por_mes":
        df_mes = receita_por_mes(dados)
        df_mes["receita"] = df_mes["receita"].round(2)
        resultado = {"receita_por_mes": df_mes.to_dict(orient="records")}
    elif nome == "receita_media_por_cliente":
        resultado = {"receita_media_por_cliente": round(receita_media_por_cliente(dados), 2)}
    elif nome == "top_cidades":
        n = int(args.get("n", 5))
        df_cidades = top_cidades(dados, n=n)
        df_cidades["receita"] = df_cidades["receita"].round(2)
        resultado = {"top_cidades": df_cidades.to_dict(orient="records")}
    elif nome == "receita_por_periodo":
        resultado = receita_por_periodo(
            dados,
            data_inicio=args["data_inicio"],
            data_fim=args["data_fim"],
        )
    else:
        resultado = {"erro": f"Ferramenta desconhecida: {nome}"}

    return json.dumps(resultado, ensure_ascii=False)


def responder_pergunta(
    pergunta: str,
    dados: pd.DataFrame,
    historico: list[dict] | None = None,
) -> tuple[str, list[str]]:
    """Envia a pergunta ao OpenRouter, executa ferramentas se necessário e retorna a resposta."""
    api_key = os.getenv("OPENROUTER_API_KEY")
    model = os.getenv("OPENROUTER_MODEL", "openrouter/free")

    if not api_key or api_key == "coloque_sua_chave_aqui":
        return (
            "Chave da API não configurada. Copie `.env.example` para `.env` e adicione sua `OPENROUTER_API_KEY`.",
            [],
        )

    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=api_key,
    )

    mensagens = [{"role": "system", "content": SYSTEM_PROMPT}]
    if historico:
        mensagens.extend(historico)
    mensagens.append({"role": "user", "content": pergunta})

    try:
        resposta = client.chat.completions.create(
            model=model,
            messages=mensagens,
            tools=TOOLS,
            tool_choice="auto",
        )
    except Exception as e:
        return (
            f"Erro ao consultar o OpenRouter (modelos gratuitos podem falhar às vezes, tente novamente): {e}",
            [],
        )

    mensagem_modelo = resposta.choices[0].message
    ferramentas_usadas: list[str] = []

    if mensagem_modelo.tool_calls:
        mensagens.append(mensagem_modelo)

        for tool_call in mensagem_modelo.tool_calls:
            nome_funcao = tool_call.function.name
            argumentos = json.loads(tool_call.function.arguments or "{}")
            ferramentas_usadas.append(nome_funcao)
            resultado_json = executar_ferramenta(nome_funcao, dados, argumentos)

            mensagens.append(
                {
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": resultado_json,
                }
            )

        try:
            resposta_final = client.chat.completions.create(
                model=model,
                messages=mensagens,
            )
            texto_final = resposta_final.choices[0].message.content or "Não consegui gerar uma resposta."
        except Exception as e:
            return (
                f"Erro ao gerar a resposta final no OpenRouter: {e}",
                ferramentas_usadas,
            )

        return texto_final, ferramentas_usadas

    return (
        mensagem_modelo.content or "Não consegui gerar uma resposta.",
        ferramentas_usadas,
    )
