"""Funções de interface compartilhadas entre as páginas."""
import altair as alt
import streamlit as st

COR = "#494C3A"
MESES = ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun", "Jul", "Ago", "Set", "Out", "Nov", "Dez"]


def cabecalho(titulo, pergunta):
    st.title(titulo)
    st.markdown(f"**Pergunta de negócio:** {pergunta}")


def filtrar(df, filtros):
    """Um multiselect por coluna na barra lateral. Vazio significa 'todos'."""
    st.sidebar.header("Filtros")
    for coluna, rotulo in filtros.items():
        escolha = st.sidebar.multiselect(rotulo, sorted(df[coluna].unique()), placeholder="Todos")
        if escolha:
            df = df[df[coluna].isin(escolha)]
    if df.empty:
        st.warning("Nenhum registro para os filtros escolhidos.")
        st.stop()
    return df


def numero(valor, casas=0):
    """Padrão brasileiro: 1.234,56"""
    return f"{valor:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def moeda(valor):
    if abs(valor) >= 1_000_000:
        return f"R$ {numero(valor / 1_000_000, 1)} mi"
    return f"R$ {numero(valor)}"


def pct(fracao):
    return f"{numero(fracao * 100, 1)}%"


def metricas(itens, por_linha=3):
    """Recebe uma lista de (rótulo, valor, explicação)."""
    for i in range(0, len(itens), por_linha):
        for coluna, (rotulo, valor, ajuda) in zip(st.columns(por_linha), itens[i:i + por_linha]):
            coluna.metric(rotulo, valor, help=ajuda)


def barras(dados, categoria, valor, titulo, ordem="-x"):
    st.subheader(titulo)
    st.altair_chart(
        alt.Chart(dados).mark_bar(color=COR).encode(
            x=alt.X(f"{valor}:Q", title=None),
            y=alt.Y(f"{categoria}:N", sort=ordem, title=None),
            tooltip=[categoria, alt.Tooltip(f"{valor}:Q", format=",.1f")],
        ),
        width="stretch",
    )


def recomendacao(texto):
    st.subheader("Recomendação")
    # "$" é escapado para o Streamlit não interpretar como fórmula
    st.info(texto.replace("$", "\\$"))


def rodape(premissas):
    with st.expander("Premissas e limitações"):
        st.markdown("\n".join(f"- {p}" for p in premissas))
    st.caption("Python Automotive Group 🐍 | Dados fictícios gerados no próprio código")
