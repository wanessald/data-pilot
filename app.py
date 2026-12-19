import plotly.graph_objects as go
import streamlit as st

from src.agent import responder_pergunta
from src.metrics import (
    carregar_dados,
    clientes_unicos,
    receita_media_por_cliente,
    receita_por_mes,
    receita_total,
    taxa_cancelamento,
    ticket_medio,
    top_cidades,
    total_pedidos,
)

st.set_page_config(page_title="Data Pilot", layout="wide")

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
}

.stApp {
    background-color: #09090B;
    color: #F5F5F7;
}

section[data-testid="stSidebar"] {
    background-color: #0D0D10;
    border-right: 1px solid rgba(255, 255, 255, 0.07);
}

.dp-header-title {
    font-size: 2rem;
    font-weight: 600;
    letter-spacing: -0.03em;
    background: linear-gradient(90deg, #FFFFFF 0%, #8E8E93 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 0.2rem;
}

.dp-header-subtitle {
    font-size: 0.95rem;
    color: #8E8E93;
    margin-bottom: 1.5rem;
}

.dp-card {
    background: linear-gradient(180deg, #141418 0%, #0E0E11 100%);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 16px;
    padding: 1.25rem 1.4rem;
    margin-bottom: 1rem;
    transition: border-color 0.2s ease;
}

.dp-card:hover {
    border-color: rgba(255, 255, 255, 0.18);
}

.dp-card-label {
    font-size: 0.8rem;
    font-weight: 500;
    color: #8E8E93;
    letter-spacing: 0.02em;
    text-transform: uppercase;
    margin-bottom: 0.5rem;
}

.dp-card-value {
    font-size: 1.65rem;
    font-weight: 600;
    color: #F5F5F7;
    letter-spacing: -0.02em;
}

.dp-section-title {
    font-size: 1.05rem;
    font-weight: 500;
    color: #E4E4E7;
    margin: 0.5rem 0 0.75rem 0;
    letter-spacing: -0.01em;
}

div[data-testid="stVerticalBlockBorderWrapper"] {
    background: linear-gradient(180deg, #131317 0%, #0D0D10 100%);
    border: 1px solid rgba(255, 255, 255, 0.08) !important;
    border-radius: 16px !important;
    padding: 1rem 1.25rem !important;
}
</style>
"""

st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


@st.cache_data
def obter_dados():
    return carregar_dados()


def formatar_moeda(valor: float) -> str:
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def render_card(label: str, value: str) -> None:
    st.markdown(
        f"""
        <div class="dp-card">
            <div class="dp-card-label">{label}</div>
            <div class="dp-card-value">{value}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


df = obter_dados()

st.sidebar.markdown(
    '<div style="font-size:1.15rem;font-weight:600;letter-spacing:-0.02em;color:#F5F5F7;margin-bottom:1rem;">Data Pilot</div>',
    unsafe_allow_html=True,
)
pagina = st.sidebar.radio("Navegação", ["Painel de Vendas", "Chat com os Dados"], label_visibility="collapsed")

if pagina == "Painel de Vendas":
    st.markdown('<div class="dp-header-title">Painel de Vendas</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="dp-header-subtitle">Métricas consolidadas de pedidos concluídos em tempo real.</div>',
        unsafe_allow_html=True,
    )

    filtro_col, _ = st.columns([1, 3])
    with filtro_col:
        categorias = ["Todas"] + sorted(df["categoria"].unique().tolist())
        categoria_selecionada = st.selectbox("Categoria", categorias)

    if categoria_selecionada == "Todas":
        df_filtrado = df
    else:
        df_filtrado = df.loc[df["categoria"] == categoria_selecionada]

    col1, col2, col3 = st.columns(3)
    with col1:
        render_card("Receita Total", formatar_moeda(receita_total(df_filtrado)))
    with col2:
        render_card("Pedidos Concluídos", f"{total_pedidos(df_filtrado):,}".replace(",", "."))
    with col3:
        render_card("Ticket Médio", formatar_moeda(ticket_medio(df_filtrado)))

    col4, col5, col6 = st.columns(3)
    with col4:
        render_card("Clientes Únicos", f"{clientes_unicos(df_filtrado):,}".replace(",", "."))
    with col5:
        render_card("Receita Média / Cliente", formatar_moeda(receita_media_por_cliente(df_filtrado)))
    with col6:
        render_card("Taxa de Cancelamento", f"{taxa_cancelamento(df_filtrado):.2f}%".replace(".", ","))

    chart_col1, chart_col2 = st.columns([1.4, 1], gap="medium")

    with chart_col1:
        with st.container(border=True):
            st.markdown('<div class="dp-section-title">Receita por Mês</div>', unsafe_allow_html=True)
            dados_mensais = receita_por_mes(df_filtrado)
            fig_mes = go.Figure()
            fig_mes.add_trace(
                go.Scatter(
                    x=dados_mensais["mes"],
                    y=dados_mensais["receita"],
                    mode="lines+markers",
                    line=dict(color="#E4E4E7", width=2, shape="spline"),
                    marker=dict(size=6, color="#F5F5F7", line=dict(width=1.5, color="#09090B")),
                    fill="tozeroy",
                    fillcolor="rgba(228, 228, 231, 0.06)",
                    hovertemplate="<b>%{x}</b><br>R$ %{y:,.2f}<extra></extra>",
                )
            )
            fig_mes.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                margin=dict(l=10, r=10, t=10, b=10),
                height=320,
                xaxis=dict(
                    showgrid=False,
                    zeroline=False,
                    color="#71717A",
                    tickfont=dict(size=11),
                ),
                yaxis=dict(
                    showgrid=True,
                    gridcolor="rgba(255, 255, 255, 0.06)",
                    zeroline=False,
                    color="#71717A",
                    tickfont=dict(size=11),
                    tickprefix="R$ ",
                ),
                hoverlabel=dict(
                    bgcolor="#18181B",
                    bordercolor="rgba(255, 255, 255, 0.14)",
                    font=dict(color="#F5F5F7", family="Inter"),
                ),
            )
            st.plotly_chart(fig_mes, use_container_width=True, config={"displayModeBar": False})

    with chart_col2:
        with st.container(border=True):
            st.markdown('<div class="dp-section-title">Top 5 Cidades</div>', unsafe_allow_html=True)
            dados_cidades = top_cidades(df_filtrado, n=5).sort_values("receita", ascending=True)
            fig_cidades = go.Figure()
            fig_cidades.add_trace(
                go.Bar(
                    x=dados_cidades["receita"],
                    y=dados_cidades["cidade"],
                    orientation="h",
                    marker=dict(
                        color="rgba(228, 228, 231, 0.85)",
                        line=dict(width=0),
                        cornerradius=6,
                    ),
                    hovertemplate="<b>%{y}</b><br>R$ %{x:,.2f}<extra></extra>",
                )
            )
            fig_cidades.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                margin=dict(l=10, r=10, t=10, b=10),
                height=320,
                xaxis=dict(
                    showgrid=True,
                    gridcolor="rgba(255, 255, 255, 0.06)",
                    zeroline=False,
                    color="#71717A",
                    tickfont=dict(size=11),
                    tickprefix="R$ ",
                ),
                yaxis=dict(
                    showgrid=False,
                    zeroline=False,
                    color="#D4D4D8",
                    tickfont=dict(size=12),
                ),
                hoverlabel=dict(
                    bgcolor="#18181B",
                    bordercolor="rgba(255, 255, 255, 0.14)",
                    font=dict(color="#F5F5F7", family="Inter"),
                ),
            )
            st.plotly_chart(fig_cidades, use_container_width=True, config={"displayModeBar": False})

else:
    st.markdown('<div class="dp-header-title">Chat com os Dados</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="dp-header-subtitle">Consulte as métricas de vendas em linguagem natural. O Python calcula, a IA explica.</div>',
        unsafe_allow_html=True,
    )

    if "mensagens" not in st.session_state:
        st.session_state.mensagens = []

    for msg in st.session_state.mensagens:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if msg.get("ferramentas"):
                st.caption(f"Ferramentas chamadas: `{'`, `'.join(msg['ferramentas'])}`")

    pergunta = st.chat_input("Ex: Qual foi a receita total e o ticket médio?")
    if pergunta:
        st.session_state.mensagens.append({"role": "user", "content": pergunta})
        with st.chat_message("user"):
            st.markdown(pergunta)

        historico_api = [
            {"role": m["role"], "content": m["content"]}
            for m in st.session_state.mensagens[:-1]
        ]

        with st.chat_message("assistant"):
            with st.spinner("Consultando os dados..."):
                resposta, ferramentas = responder_pergunta(pergunta, df, historico_api)
            st.markdown(resposta)
            if ferramentas:
                st.caption(f"Ferramentas chamadas: `{'`, `'.join(ferramentas)}`")

        st.session_state.mensagens.append(
            {"role": "assistant", "content": resposta, "ferramentas": ferramentas}
        )
