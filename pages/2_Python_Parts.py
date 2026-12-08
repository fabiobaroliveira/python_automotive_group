import streamlit as st

import dados
from utils import COR, MESES, barras, cabecalho, filtrar, metricas, moeda, numero, pct, recomendacao, rodape

st.set_page_config(page_title="Acessórios | Python AG", layout="wide")
cabecalho("📦 Acessórios", "quais produtos e canais geram lucro, não só receita?")

df = filtrar(st.cache_data(dados.acessorios)(), {"produto": "Produto", "canal": "Canal", "estado": "Estado"})

receita, lucro = df["receita"].sum(), df["lucro"].sum()
metricas([
    ("Receita", moeda(receita), None),
    ("Lucro bruto", moeda(lucro), None),
    ("Margem bruta", pct(lucro / receita), "Lucro bruto / receita"),
    ("Unidades", numero(df["quantidade"].sum()), None),
])


def resumo(coluna):
    r = df.groupby(coluna)[["receita", "lucro"]].sum()
    r["margem"] = r["lucro"] / r["receita"] * 100
    return r.reset_index()


produto, canal = resumo("produto"), resumo("canal")
barras(produto, "produto", "lucro", "Lucro bruto por produto (R$)")
barras(produto, "produto", "margem", "Margem (%) por produto")
barras(canal, "canal", "margem", "Margem (%) por canal")

st.subheader("Receita por mês (R$)")
mensal = df.groupby(df["data"].dt.month)["receita"].sum()
mensal.index = [MESES[m - 1] for m in mensal.index]
st.line_chart(mensal.reset_index(), x="index", y="receita", x_label="", y_label="", color=COR)

maior_receita = produto.loc[produto["receita"].idxmax()]
maior_margem = produto.loc[produto["margem"].idxmax()]
texto = (
    f"**{maior_receita['produto']}** lidera a receita, com margem de {pct(maior_receita['margem'] / 100)}. "
    f"**{maior_margem['produto']}** tem a maior margem ({pct(maior_margem['margem'] / 100)}). "
    "Ação: oferecer o item de maior margem junto na venda do item de maior receita."
)
if len(canal) > 1:
    pior = canal.loc[canal["margem"].idxmin()]
    texto += f" Revisar a política de desconto do canal **{pior['canal']}**, o de menor margem."
recomendacao(texto)

rodape([
    "O desconto maior no e-commerce e o custo de cada produto são regras do gerador.",
    "A margem não considera frete, instalação, impostos ou comissão.",
    "A venda combinada é uma hipótese e precisaria de teste antes de virar meta.",
])
