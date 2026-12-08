import streamlit as st

import dados
from utils import COR, MESES, barras, cabecalho, filtrar, metricas, moeda, numero, pct, recomendacao, rodape

st.set_page_config(page_title="Locadora | Python AG", layout="wide")
cabecalho("🔑 Locadora", "qual categoria usa melhor a frota?")

frota, locacoes = st.cache_data(dados.locadora)()
frota = filtrar(frota, {"loja": "Loja", "categoria": "Categoria"})
loc = locacoes[locacoes["id_veiculo"].isin(frota["id_veiculo"])]

dias_periodo = (dados.FIM_LOCACAO - dados.INICIO_LOCACAO).days + 1
disponiveis = len(frota) * dias_periodo
receita, diarias = loc["receita"].sum(), loc["dias"].sum()
metricas([
    ("Receita", moeda(receita), None),
    ("Ocupação da frota", pct(diarias / disponiveis), "Diárias alugadas / diárias disponíveis"),
    ("Diária média", moeda(receita / diarias), "Receita / diárias alugadas"),
    ("Receita por veículo-dia", moeda(receita / disponiveis), "Receita / diárias disponíveis"),
    ("Veículos", numero(len(frota)), None),
    ("Locações", numero(len(loc)), None),
])

cat = loc.groupby("categoria")[["receita", "dias"]].sum()
cat["disponiveis"] = frota["categoria"].value_counts() * dias_periodo
cat["ocupacao"] = cat["dias"] / cat["disponiveis"] * 100
cat["receita_veiculo_dia"] = cat["receita"] / cat["disponiveis"]
cat = cat.reset_index()
barras(cat, "categoria", "ocupacao", "Ocupação (%) por categoria")
barras(cat, "categoria", "receita_veiculo_dia", "Receita por veículo-dia (R$) por categoria")

st.subheader("Diárias alugadas por mês de retirada")
mensal = loc.groupby(loc["data"].dt.month)["dias"].sum().reindex(range(1, 13), fill_value=0)
mensal.index = MESES
st.bar_chart(mensal.reset_index(), x="index", y="dias", x_label="", y_label="", sort=False, color=COR)

if len(cat) > 1:
    usa_mais = cat.loc[cat["ocupacao"].idxmax()]
    rende_mais = cat.loc[cat["receita_veiculo_dia"].idxmax()]
    recomendacao(
        f"**{usa_mais['categoria']}** tem a maior ocupação ({pct(usa_mais['ocupacao'] / 100)}), e "
        f"**{rende_mais['categoria']}** gera mais receita por veículo-dia "
        f"({moeda(rende_mais['receita_veiculo_dia'])}). "
        "Ação: antes de mudar a frota, comparar o retorno sobre o valor de compra de cada categoria."
    )
else:
    st.info("Selecione mais de uma categoria para comparar.")

rodape([
    "Período de 2025. A demanda maior em janeiro, julho e dezembro é uma regra do gerador.",
    "Não há custo de aquisição, manutenção ou depreciação, então receita não é lucro.",
    "A locação conta no mês da retirada.",
])
