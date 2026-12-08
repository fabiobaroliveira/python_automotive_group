"""Verifica as regras que os dashboards assumem sobre os dados."""
import pandas as pd

import dados


def test_geracao_reproduzivel():
    pd.testing.assert_frame_equal(dados.seminovos(), dados.seminovos())


def test_lucro_confere():
    df = dados.seminovos()
    calculado = df["valor_venda"] - df["custo_aquisicao"] - df["custo_reparos"]
    pd.testing.assert_series_equal(df["lucro"], calculado, check_names=False)


def test_oficina_sem_horario_duplicado():
    assert not dados.oficina("2026-01-15").duplicated(["data", "horario"]).any()


def test_locacoes_sem_sobreposicao():
    _, loc = dados.locadora()
    loc = loc.sort_values(["id_veiculo", "data"])
    fim = loc["data"] + pd.to_timedelta(loc["dias"], unit="D")
    anterior = fim.groupby(loc["id_veiculo"]).shift()
    assert not (loc["data"] < anterior).any()
    assert (fim <= dados.FIM_LOCACAO + pd.Timedelta(days=1)).all()
