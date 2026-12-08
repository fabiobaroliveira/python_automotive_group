"""Geração dos dados fictícios do app.

Tudo nasce aqui, com semente fixa: a mesma execução produz os mesmos números.
As relações entre as variáveis (ex.: estoque parado reduz margem) são regras
programadas, não descobertas.
"""
import numpy as np
import pandas as pd

SEMENTE = 42
ESTADOS = ["SP", "MG", "PR", "RJ", "RS"]
PESO_ESTADOS = [0.40, 0.20, 0.15, 0.15, 0.10]

# marca, modelo, preço de referência
CATALOGO = [
    ("Fiat", "Argo", 68_000), ("Fiat", "Toro", 125_000),
    ("Volkswagen", "Polo", 82_000), ("Volkswagen", "T-Cross", 115_000),
    ("Chevrolet", "Onix", 75_000), ("Chevrolet", "Tracker", 112_000),
    ("Hyundai", "HB20", 74_000), ("Toyota", "Corolla", 128_000),
    ("Jeep", "Compass", 140_000), ("Peugeot", "208", 72_000),
]


def _datas(rng, n, inicio="2025-01-01", fim="2025-12-31"):
    dias = (pd.Timestamp(fim) - pd.Timestamp(inicio)).days
    return pd.Timestamp(inicio) + pd.to_timedelta(rng.integers(0, dias + 1, n), unit="D")


def seminovos(n=6000):
    rng = np.random.default_rng(SEMENTE)
    carro = rng.integers(0, len(CATALOGO), n)
    marca, modelo, referencia = (np.array(c)[carro] for c in zip(*CATALOGO))
    referencia = referencia * rng.uniform(0.85, 1.15, n)
    dias = np.clip(rng.gamma(2.2, 28, n).round(), 3, 240).astype(int)
    aquisicao = referencia * rng.uniform(0.80, 0.86, n)
    reparos = rng.gamma(2.0, 1100, n)
    # Depois de 60 dias parado, o preço de venda perde 0,05% por dia
    venda = referencia * rng.uniform(0.97, 1.04, n) * (1 - 0.0005 * np.maximum(dias - 60, 0))
    df = pd.DataFrame({
        "data": _datas(rng, n),
        "marca": marca,
        "modelo": modelo,
        "estado": rng.choice(ESTADOS, n, p=PESO_ESTADOS),
        "canal": rng.choice(["Site", "Redes sociais", "Indicação", "Portal de anúncios", "Loja física"],
                            n, p=[0.22, 0.18, 0.15, 0.30, 0.15]),
        "dias_estoque": dias,
        "valor_venda": venda.round(2),
        "custo_aquisicao": aquisicao.round(2),
        "custo_reparos": reparos.round(2),
        "status": rng.choice(["Pago", "Em atraso", "Cancelado"], n, p=[0.90, 0.07, 0.03]),
    })
    df["lucro"] = df["valor_venda"] - df["custo_aquisicao"] - df["custo_reparos"]
    return df


def acessorios(n=10_000):
    rng = np.random.default_rng(SEMENTE + 1)
    # produto, preço de tabela, custo como fração do preço, participação nas vendas
    produtos = [
        ("Central multimídia", 1400, 0.68, 0.08), ("Câmera de ré", 320, 0.52, 0.12),
        ("Sensor de estacionamento", 260, 0.48, 0.12), ("Película", 380, 0.35, 0.18),
        ("Tapete", 180, 0.45, 0.22), ("Engate", 650, 0.60, 0.08),
        ("Alto-falante", 290, 0.55, 0.12), ("Rack de teto", 720, 0.62, 0.08),
    ]
    nomes, precos, custos, pesos = (np.array(c) for c in zip(*produtos))
    item = rng.choice(len(produtos), n, p=pesos)
    canal = rng.choice(["Loja", "Oficina", "E-commerce"], n, p=[0.45, 0.30, 0.25])
    desconto = np.where(canal == "E-commerce", rng.uniform(0.08, 0.18, n), rng.uniform(0.0, 0.07, n))
    quantidade = rng.choice([1, 2, 3], n, p=[0.80, 0.15, 0.05])
    df = pd.DataFrame({
        "data": _datas(rng, n),
        "produto": nomes[item],
        "canal": canal,
        "estado": rng.choice(ESTADOS, n, p=PESO_ESTADOS),
        "quantidade": quantidade,
        "receita": (precos[item] * (1 - desconto) * quantidade).round(2),
        "custo": (precos[item] * custos[item] * quantidade).round(2),
    })
    df["lucro"] = df["receita"] - df["custo"]
    return df


SERVICOS = {  # valor médio e probabilidade
    "Troca de óleo": (320, 0.30), "Revisão periódica": (850, 0.28), "Alinhamento e balanceamento": (220, 0.18),
    "Freios": (620, 0.14), "Suspensão": (1200, 0.10),
}
HORARIOS = [f"{h:02d}:00" for h in range(8, 18)]
NOMES = ["Ana", "Bruno", "Carla", "Diego", "Elisa", "Fábio", "Gabriela", "Hugo", "Isabela", "João"]
SOBRENOMES = ["Almeida", "Barbosa", "Costa", "Dias", "Ferreira", "Gomes", "Lima", "Nunes", "Rocha", "Souza"]


def oficina(hoje, dias=365):
    """Um ano de agenda até hoje. Dias passados têm desfecho; hoje está em aberto."""
    rng = np.random.default_rng(SEMENTE + 2)
    hoje = pd.Timestamp(hoje).normalize()
    nomes_servico = list(SERVICOS)
    prob = [p for _, p in SERVICOS.values()]
    linhas = []
    for data in pd.date_range(hoje - pd.Timedelta(days=dias), hoje):
        if data.dayofweek == 6 and data != hoje:  # fechada aos domingos
            continue
        ocupados = rng.choice(len(HORARIOS), rng.integers(4, 10), replace=False)
        for h in sorted(ocupados):
            servico = rng.choice(nomes_servico, p=prob)
            status = "Confirmado" if data == hoje else rng.choice(
                ["Concluído", "Não compareceu", "Cancelado"], p=[0.85, 0.09, 0.06])
            linhas.append({
                "data": data,
                "horario": HORARIOS[h],
                "cliente": f"{rng.choice(NOMES)} {rng.choice(SOBRENOMES)}",
                "veiculo": CATALOGO[rng.integers(len(CATALOGO))][1],
                "servico": str(servico),
                "valor": round(SERVICOS[servico][0] * rng.uniform(0.8, 1.25), 2),
                "status": str(status),
            })
    return pd.DataFrame(linhas)


CATEGORIAS = {"Econômico": 120, "Intermediário": 190, "SUV": 310}  # diária média
INICIO_LOCACAO, FIM_LOCACAO = pd.Timestamp("2025-01-01"), pd.Timestamp("2025-12-31")


def locadora(n_veiculos=150):
    """Simula veículo a veículo, em sequência, então não há locações sobrepostas."""
    rng = np.random.default_rng(SEMENTE + 3)
    frota = pd.DataFrame({
        "id_veiculo": np.arange(1, n_veiculos + 1),
        "categoria": rng.choice(list(CATEGORIAS), n_veiculos, p=[0.50, 0.30, 0.20]),
        "loja": rng.choice(["São Paulo", "Rio de Janeiro", "Belo Horizonte", "Curitiba"],
                           n_veiculos, p=[0.40, 0.25, 0.20, 0.15]),
    })
    intervalo_medio = {"Econômico": 2.5, "Intermediário": 4.0, "SUV": 6.0}
    locacoes = []
    for v in frota.itertuples():
        data = INICIO_LOCACAO + pd.Timedelta(days=int(rng.integers(0, 6)))
        while data <= FIM_LOCACAO:
            dias = min(int(rng.integers(1, 15)), (FIM_LOCACAO - data).days + 1)
            alta = 1.15 if data.month in (1, 7, 12) else 1.0
            diaria = CATEGORIAS[v.categoria] * alta * rng.uniform(0.9, 1.1)
            locacoes.append((v.id_veiculo, v.categoria, v.loja, data, dias, round(diaria * dias, 2)))
            espera = rng.poisson(intervalo_medio[v.categoria] * (0.6 if alta > 1 else 1.0))
            data += pd.Timedelta(days=dias + int(espera))
    colunas = ["id_veiculo", "categoria", "loja", "data", "dias", "receita"]
    return frota, pd.DataFrame(locacoes, columns=colunas)
