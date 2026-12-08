import pandas as pd
import streamlit as st

import dados
from utils import barras, cabecalho, filtrar, metricas, moeda, numero, pct, recomendacao, rodape

st.set_page_config(page_title="Seminovos | Python AG", layout="wide")
cabecalho("🚗 Seminovos", "quanto o estoque parado custa em margem?")

df = filtrar(st.cache_data(dados.seminovos)(),
             {"marca": "Marca", "modelo": "Modelo", "estado": "Estado", "canal": "Canal"})
vendas = df[df["status"] != "Cancelado"].copy()
if vendas.empty:
    st.warning("Só há vendas canceladas nesse recorte.")
    st.stop()

receita, lucro = vendas["valor_venda"].sum(), vendas["lucro"].sum()
metricas([
    ("Veículos vendidos", numero(len(vendas)), "Exclui vendas canceladas"),
    ("Receita", moeda(receita), None),
    ("Margem bruta", pct(lucro / receita), "(venda - aquisição - reparos) / venda"),
    ("Dias em estoque (mediana)", numero(vendas["dias_estoque"].median()), None),
    ("Pagamentos em atraso", pct((vendas["status"] == "Em atraso").mean()), None),
    ("Vendas canceladas", pct((df["status"] == "Cancelado").mean()), None),
])

FAIXAS = ["0-60 dias", "61-90 dias", "91-120 dias", "120+ dias"]
vendas["faixa"] = pd.cut(vendas["dias_estoque"], [0, 60, 90, 120, float("inf")], labels=FAIXAS).astype(str)
faixa = vendas.groupby("faixa")[["lucro", "valor_venda"]].sum().reindex(FAIXAS).dropna()
faixa["margem"] = faixa["lucro"] / faixa["valor_venda"] * 100
barras(faixa.reset_index(), "faixa", "margem", "Margem bruta (%) por tempo em estoque", ordem=FAIXAS)

por_marca = vendas.groupby("marca", as_index=False)["lucro"].sum()
barras(por_marca, "marca", "lucro", "Lucro bruto por marca (R$)")

novos = vendas[vendas["dias_estoque"] <= 60]
parados = vendas[vendas["dias_estoque"] > 90]
if len(novos) and len(parados):
    margem_nova = novos["lucro"].sum() / novos["valor_venda"].sum()
    perda = margem_nova * parados["valor_venda"].sum() - parados["lucro"].sum()
    recomendacao(
        f"{pct(len(parados) / len(vendas))} das vendas saíram com mais de 90 dias de estoque. "
        f"Com a margem dos carros vendidos em até 60 dias ({pct(margem_nova)}), "
        f"elas teriam gerado cerca de {moeda(perda)} a mais. "
        "Ação: revisar preço aos 60 dias, antes de a margem cair."
    )
else:
    st.info("O recorte não tem volume nas duas faixas de estoque para comparar.")

rodape([
    "A queda de preço após 60 dias (0,05% ao dia) é uma regra do gerador, não um achado.",
    "O valor perdido é um teto: não considera custo de repor estoque nem mix diferente entre faixas.",
    "Não inclui custo financeiro do capital parado, impostos ou comissão.",
])
