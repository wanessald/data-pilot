from pathlib import Path
import pandas as pd


DATA_PATH = Path(__file__).resolve().parent.parent / "data_processed" / "sales_clean.csv"


def carregar_dados(caminho: Path = DATA_PATH) -> pd.DataFrame:
    """Lê o dataset limpo com separador ';' e decimal ','."""
    return pd.read_csv(caminho, sep=";", decimal=",", parse_dates=["data"])


def pedidos_concluidos(dados: pd.DataFrame) -> pd.DataFrame:
    """Retorna apenas as linhas relacionadas a pedidos concluídos."""
    return dados.loc[dados["status"] == "concluído"].copy()


def receita_total(dados: pd.DataFrame) -> float:
    """Soma a receita dos pedidos concluídos."""
    return float(pedidos_concluidos(dados)["receita"].sum())


def total_pedidos(dados: pd.DataFrame) -> int:
    """Conta a quantidade de pedidos concluídos distintos."""
    return int(pedidos_concluidos(dados)["pedido_id"].nunique())


def produtos_vendidos(dados: pd.DataFrame) -> int:
    """Soma o total de unidades vendidas em pedidos concluídos."""
    return int(pedidos_concluidos(dados)["quantidade"].sum())


def ticket_medio(dados: pd.DataFrame) -> float:
    """Calcula o valor médio por pedido concluído."""
    pedidos = total_pedidos(dados)
    if pedidos == 0:
        return 0.0
    return receita_total(dados) / pedidos


def clientes_unicos(dados: pd.DataFrame) -> int:
    """Conta quantos clientes distintos realizaram pedidos concluídos."""
    return int(pedidos_concluidos(dados)["cliente_id"].nunique())


def taxa_cancelamento(dados: pd.DataFrame) -> float:
    """Calcula o percentual de pedidos cancelados sobre o total de pedidos."""
    total = int(dados["pedido_id"].nunique())
    if total == 0:
        return 0.0
    cancelados = int(dados.loc[dados["status"] == "cancelado", "pedido_id"].nunique())
    return (cancelados / total) * 100


def receita_por_mes(dados: pd.DataFrame) -> pd.DataFrame:
    """Retorna a receita mensal (pedidos concluídos) ordenada por mês."""
    concluidos = pedidos_concluidos(dados)
    return (
        concluidos.groupby("mes", as_index=False)["receita"]
        .sum()
        .sort_values("mes")
    )


def receita_media_por_cliente(dados: pd.DataFrame) -> float:
    """Calcula a receita média gerada por cliente único em pedidos concluídos."""
    clientes = clientes_unicos(dados)
    if clientes == 0:
        return 0.0
    return receita_total(dados) / clientes


def top_cidades(dados: pd.DataFrame, n: int = 5) -> pd.DataFrame:
    """Retorna as N cidades com maior receita em pedidos concluídos."""
    concluidos = pedidos_concluidos(dados)
    return (
        concluidos.groupby("cidade", as_index=False)["receita"]
        .sum()
        .sort_values("receita", ascending=False)
        .head(n)
    )


def receita_por_periodo(dados: pd.DataFrame, data_inicio: str, data_fim: str) -> dict:
    """Calcula receita e pedidos concluídos dentro de um intervalo de datas (YYYY-MM-DD)."""
    concluidos = pedidos_concluidos(dados)
    inicio = pd.to_datetime(data_inicio)
    fim = pd.to_datetime(data_fim)
    filtrado = concluidos.loc[(concluidos["data"] >= inicio) & (concluidos["data"] <= fim)]
    return {
        "data_inicio": data_inicio,
        "data_fim": data_fim,
        "receita_total": round(float(filtrado["receita"].sum()), 2),
        "total_pedidos": int(filtrado["pedido_id"].nunique()),
    }


if __name__ == "__main__":
    df = carregar_dados()
    print(f"Receita total: R$ {receita_total(df):,.2f}")
    print(f"Total de pedidos concluídos: {total_pedidos(df)}")
    print(f"Produtos vendidos: {produtos_vendidos(df)}")
    print(f"Ticket médio: R$ {ticket_medio(df):,.2f}")
    print(f"Clientes únicos: {clientes_unicos(df)}")
    print(f"Taxa de cancelamento: {taxa_cancelamento(df):.2f}%")
    print("\nReceita por mês (primeiros meses):")
    print(receita_por_mes(df).head())
