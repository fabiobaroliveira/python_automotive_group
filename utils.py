"""Funções compartilhadas entre as páginas do app."""
from pathlib import Path

import pandas as pd
import streamlit as st

PASTA_DADOS = Path(__file__).parent / "pages"


@st.cache_data
def carregar_csv(nome, **opcoes):
    """Lê um CSV do próprio repositório (não depende de baixar do GitHub)."""
    return pd.read_csv(PASTA_DADOS / nome, **opcoes)


def filtrar(df, filtros):
    """Cria um multiselect por coluna na barra lateral. Vazio significa 'todos'."""
    for coluna, rotulo in filtros.items():
        escolha = st.sidebar.multiselect(rotulo, sorted(df[coluna].unique()))
        if escolha:
            df = df[df[coluna].isin(escolha)]
    return df


def numero(valor, casas=0):
    """Formata no padrão brasileiro: 1.234,56"""
    return f"{valor:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def moeda(valor):
    """Formata em reais, abreviando milhões."""
    if abs(valor) >= 1_000_000:
        return f"R$ {numero(valor / 1_000_000, 1)} mi"
    return f"R$ {numero(valor)}"
