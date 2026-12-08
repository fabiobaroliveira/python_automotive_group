from datetime import date

import pandas as pd
import streamlit as st

import dados
from utils import barras, cabecalho, metricas, moeda, numero, pct, recomendacao, rodape

st.set_page_config(page_title="Oficina | Python AG", layout="wide")
cabecalho("🧑‍🔧 Oficina", "quanto se perde com faltas e horários vazios?")

hoje = pd.Timestamp(date.today())
df = st.cache_data(dados.oficina)(hoje)
st.session_state.setdefault("novos", [])
novos = pd.DataFrame(st.session_state["novos"], columns=df.columns)
agenda = df[df["data"] == hoje]
if len(novos):
    agenda = pd.concat([agenda, novos[novos["data"] == hoje]], ignore_index=True)

aba_agenda, aba_perdas = st.tabs(["📅 Agenda de hoje", "📉 Perdas no último ano"])

with aba_agenda:
    livres = [h for h in dados.HORARIOS if h not in set(agenda["horario"])]
    metricas([
        ("Agendamentos", numero(len(agenda)), None),
        ("Horários livres", numero(len(livres)), f"De {len(dados.HORARIOS)} horários por dia"),
        ("Receita prevista", moeda(agenda["valor"].sum()), None),
    ])
    st.dataframe(agenda.sort_values("horario")[["horario", "cliente", "veiculo", "servico", "valor"]],
                 hide_index=True, width="stretch")

    if livres:
        with st.form("novo_agendamento", clear_on_submit=True):
            st.subheader("Novo agendamento")
            cliente = st.text_input("Cliente")
            veiculo = st.selectbox("Veículo", [c[1] for c in dados.CATALOGO])
            servico = st.selectbox("Serviço", list(dados.SERVICOS))
            horario = st.selectbox("Horário", livres)
            if st.form_submit_button("Confirmar"):
                if cliente.strip():
                    st.session_state["novos"].append({
                        "data": hoje, "horario": horario, "cliente": cliente.strip(), "veiculo": veiculo,
                        "servico": servico, "valor": float(dados.SERVICOS[servico][0]), "status": "Confirmado",
                    })
                    st.rerun()
                else:
                    st.error("Informe o nome do cliente.")

with aba_perdas:
    passado = df[df["data"] < hoje]
    realizado = passado[passado["status"] == "Concluído"]
    perdido = passado[passado["status"] != "Concluído"]
    capacidade = passado["data"].nunique() * len(dados.HORARIOS)
    metricas([
        ("Receita realizada", moeda(realizado["valor"].sum()), "Somente serviços concluídos"),
        ("Perdida com faltas e cancelamentos", moeda(perdido["valor"].sum()), None),
        ("Taxa de não comparecimento", pct((passado["status"] == "Não compareceu").mean()), None),
        ("Ocupação da agenda", pct(len(realizado) / capacidade), "Serviços concluídos / horários disponíveis"),
        ("Horários sem agendamento", numero(capacidade - len(passado)), None),
        ("Ticket médio", moeda(realizado["valor"].mean()), None),
    ])
    barras(realizado.groupby("servico", as_index=False)["valor"].sum(), "servico", "valor",
           "Receita realizada por serviço (R$)")
    recomendacao(
        f"As faltas e cancelamentos somam {moeda(perdido['valor'].sum())} no ano. "
        "Ação: confirmar o agendamento na véspera e manter uma lista de espera para o horário liberado. "
        "Medir a taxa de falta antes e depois, com um grupo de controle."
    )

rodape([
    "Um atendimento por horário, 10 horários por dia, oficina fechada aos domingos.",
    "As taxas de falta e cancelamento são parâmetros do gerador.",
    "A receita perdida supõe que o horário não foi reaproveitado.",
    "Agendamentos novos valem apenas para a sessão aberta.",
])
