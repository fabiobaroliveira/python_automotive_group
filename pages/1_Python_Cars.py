import altair as alt
import pandas as pd
import streamlit as st

from utils import carregar_csv, filtrar, moeda, numero

st.set_page_config(page_title="Python Cars 🐍", layout="wide")
st.title("🚗 Python Cars: vendas de seminovos")

df = carregar_csv("vendas_loja_seminovos.csv", sep=";", decimal=",", parse_dates=["Data_venda"]).copy()
df["Marca"] = df["Marca"].replace({"Volskwagen": "Volkswagen"})
# A coluna Lucro mistura ponto e vírgula no arquivo, então é recalculada
df["Lucro"] = df["Valor_venda"] - df["Custo_aquisicao"] - df["Custo_reparos"]

st.sidebar.header("Filtros")
df = filtrar(df, {"Marca": "Marca", "Modelo": "Modelo", "Estado": "Estado", "Origem_lead": "Origem do lead"})

# Venda cancelada não gera receita: fica fora dos KPIs e vira indicador próprio
vendas = df[df["Status_pagamento"] != "Cancelado"]
if vendas.empty:
    st.warning("Nenhuma venda para os filtros escolhidos.")
    st.stop()

receita = vendas["Valor_venda"].sum()
lucro = vendas["Lucro"].sum()
atraso = (vendas["Status_pagamento"] == "Em Atraso").mean()
cancelamento = (df["Status_pagamento"] == "Cancelado").mean()

linha1 = st.columns(3)
linha1[0].metric("Veículos vendidos", numero(len(vendas)))
linha1[1].metric("Receita", moeda(receita))
linha1[2].metric("Margem bruta", f"{numero(lucro / receita * 100, 1)}%", help="(venda - aquisição - reparos) / venda")
linha2 = st.columns(3)
linha2[0].metric("Dias em estoque (mediana)", numero(vendas["Dias_estoque"].median()))
linha2[1].metric("Pagamentos em atraso", f"{numero(atraso * 100, 1)}%")
linha2[2].metric("Vendas canceladas", f"{numero(cancelamento * 100, 1)}%")


def barras(dados, categoria, valor, titulo):
    """Gráfico de barras horizontais, ordenado do maior para o menor."""
    st.subheader(titulo)
    st.altair_chart(
        alt.Chart(dados).mark_bar(color="#494C3A").encode(
            x=alt.X(f"{valor}:Q", title=None),
            y=alt.Y(f"{categoria}:N", sort="-x", title=None),
            tooltip=[categoria, alt.Tooltip(f"{valor}:Q", format=",.0f")],
        ),
        width="stretch",
    )


aba_marca, aba_estoque, aba_canal = st.tabs(["Marcas e modelos", "Estoque", "Canais"])

with aba_marca:
    por_marca = vendas.groupby("Marca", as_index=False).agg(Lucro=("Lucro", "sum"))
    barras(por_marca, "Marca", "Lucro", "Lucro bruto por marca (R$)")
    por_modelo = vendas.groupby("Modelo", as_index=False).agg(Unidades=("ID", "count")).nlargest(10, "Unidades")
    barras(por_modelo, "Modelo", "Unidades", "10 modelos mais vendidos")

with aba_estoque:
    faixas = ["0-90", "91-180", "181-365", "365+"]
    limites = [0, 90, 180, 365, float("inf")]
    idade = vendas.assign(Faixa=lambda d: pd.cut(d["Dias_estoque"], limites, labels=faixas).astype(str))
    margem = idade.groupby("Faixa")[["Lucro", "Valor_venda"]].sum()
    margem["Margem (%)"] = (margem["Lucro"] / margem["Valor_venda"] * 100).round(1)
    margem["Veículos"] = idade["Faixa"].value_counts()
    st.subheader("Tempo em estoque até a venda (dias)")
    st.dataframe(margem.reindex(faixas)[["Veículos", "Margem (%)"]].dropna(), width="stretch")

with aba_canal:
    canal = vendas.groupby("Origem_lead", as_index=False).agg(
        Vendas=("ID", "count"), Lucro_medio=("Lucro", "mean"), NPS_medio=("NPS_cliente", "mean")
    )
    barras(canal, "Origem_lead", "Lucro_medio", "Lucro médio por venda e canal (R$)")
    st.dataframe(canal.sort_values("Vendas", ascending=False).round(1), hide_index=True, width="stretch")

st.markdown("---")
st.caption("Python Cars 🐍 | Dados fictícios gerados para fins didáticos")
